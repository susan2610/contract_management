import frappe


PORTAL_ROLE = "Counterparty Portal User"
PORTAL_ROLE_SYNC_FLAG = "syncing_counterparty_portal_role"


def is_website_user(user: str | None = None) -> bool:
    user = user or frappe.session.user
    if user == "Guest":
        return False

    return frappe.db.get_value("User", user, "user_type") == "Website User"


def get_counterparty_for_user(user: str | None = None) -> str | None:
    user = user or frappe.session.user
    if not user or user == "Guest":
        return None

    user_data = frappe.db.get_value(
        "User",
        user,
        ["email", "user_type", "enabled"],
        as_dict=True,
    )
    if (
        not user_data
        or not user_data.enabled
        or user_data.user_type != "Website User"
    ):
        return None

    counterparties = frappe.get_all(
        "Counterparty",
        filters={"email": user_data.email, "status": "Active"},
        fields=["name"],
        limit=2,
    )
    if len(counterparties) != 1:
        return None

    return counterparties[0].name


def get_contract_permission_query_conditions(user: str | None = None) -> str | None:
    user = user or frappe.session.user
    if not is_website_user(user):
        return None

    counterparty = get_counterparty_for_user(user)
    if not counterparty:
        return "1=0"

    return f"`tabContract`.`counterparty` = {frappe.db.escape(counterparty)}"


def has_contract_permission(
    doc,
    user: str | None = None,
    ptype: str | None = None,
    debug: bool = False,
) -> bool:
    user = user or frappe.session.user
    if not is_website_user(user):
        return True

    if ptype in {"read", "write"}:
        counterparty = get_counterparty_for_user(user)
        return bool(counterparty and doc.counterparty == counterparty)

    if ptype == "submit":
        counterparty = get_counterparty_for_user(user)
        return bool(
            counterparty
            and doc.counterparty == counterparty
            and frappe.flags.get("counterparty_portal_workflow_action")
        )

    return False


def sync_counterparty_portal_role(user, method: str | None = None) -> None:
    if frappe.flags.get(PORTAL_ROLE_SYNC_FLAG):
        return

    if not frappe.db.exists("Role", PORTAL_ROLE):
        return

    user_name = user.name
    should_have_role = get_counterparty_for_user(user_name) is not None
    user_doc = frappe.get_doc("User", user_name)
    has_role = any(row.role == PORTAL_ROLE for row in user_doc.roles)

    if should_have_role == has_role:
        return

    if should_have_role:
        roles_to_check = [row.role for row in user_doc.roles] + [PORTAL_ROLE]
        desk_access_roles = frappe.get_all(
            "Role",
            filters={"name": ("in", roles_to_check), "desk_access": 1},
            pluck="name",
        )
        if desk_access_roles:
            frappe.throw(
                f"Cannot assign {PORTAL_ROLE} to {user_name} while Desk-enabled "
                f"roles are assigned: {', '.join(desk_access_roles)}."
            )
        user_doc.append("roles", {"role": PORTAL_ROLE})
    else:
        user_doc.set(
            "roles",
            [row for row in user_doc.roles if row.role != PORTAL_ROLE],
        )

    frappe.flags[PORTAL_ROLE_SYNC_FLAG] = True
    try:
        user_doc.save(ignore_permissions=True)
    finally:
        frappe.flags[PORTAL_ROLE_SYNC_FLAG] = False


def sync_counterparty_portal_users(doc, method: str | None = None) -> None:
    emails = {doc.email} if doc.email else set()
    old_doc = doc.get_doc_before_save()
    if old_doc and old_doc.email:
        emails.add(old_doc.email)

    if not emails:
        return

    user_names = frappe.get_all(
        "User",
        filters={"email": ("in", list(emails)), "user_type": "Website User"},
        pluck="name",
    )
    for user_name in user_names:
        sync_counterparty_portal_role(frappe.get_doc("User", user_name))
