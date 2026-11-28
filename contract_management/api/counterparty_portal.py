
import frappe


@frappe.whitelist()
def get_my_contracts() -> list[dict]:
    """Return contracts linked to the logged-in counterparty."""

    if frappe.session.user == "Guest":
        frappe.throw("Please log in to view your contracts.")

    user = frappe.db.get_value(
        "User",
        frappe.session.user,
        ["email", "user_type", "enabled"],
        as_dict=True,
    )

    if not user or not user.enabled or user.user_type != "Website User":
        frappe.throw("You are not permitted to access the counterparty portal.")

    counterparty_name = frappe.db.get_value(
        "Counterparty",
        {"email": user.email, "status": "Active"},
        "name",
    )

    if not counterparty_name:
        frappe.throw("No active counterparty account is linked to your login.")

    return frappe.get_all(
        "Contract",
        filters={"counterparty": counterparty_name},
        fields=[
            "name",
            "contract_title",
            "contract_type",
            "contract_status",
            "start_date",
            "end_date",
        ],
        order_by="creation desc",
    )
