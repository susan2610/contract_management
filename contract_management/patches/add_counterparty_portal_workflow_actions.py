import frappe

from contract_management.counterparty_access import (
    PORTAL_ROLE,
    sync_counterparty_portal_role,
)


PORTAL_TRANSITIONS = {
    "Counterparty Approve": ("Accept", "Approved"),
    "Counterparty Reject": ("Reject", "Rejected"),
}
COUNTERPARTY_REVIEW_STATE = "Counterparty Review"


def execute() -> None:
    ensure_portal_role()

    workflow_names = frappe.get_all(
        "Workflow",
        filters={"document_type": "Contract", "is_active": 1},
        pluck="name",
    )
    if len(workflow_names) != 1:
        frappe.throw(
            "Expected one active Contract workflow before adding counterparty review actions."
        )

    workflow = frappe.get_doc("Workflow", workflow_names[0])
    if workflow.workflow_state_field != "contract_status":
        frappe.throw(
            "The active Contract workflow must use contract_status as its state field."
        )

    for portal_action, (manager_action, next_state) in PORTAL_TRANSITIONS.items():
        base_transitions = [
            transition
            for transition in workflow.transitions
            if transition.state == COUNTERPARTY_REVIEW_STATE
            and transition.action == manager_action
            and transition.next_state == next_state
        ]
        if len(base_transitions) != 1:
            frappe.throw(
                f"Expected exactly one {manager_action} transition from "
                f"{COUNTERPARTY_REVIEW_STATE} to {next_state}."
            )

        ensure_action_master(portal_action)
        ensure_portal_transition(workflow, portal_action, base_transitions[0], next_state)

    workflow.save()

    for user_name in frappe.get_all(
        "User",
        filters={"user_type": "Website User", "enabled": 1},
        pluck="name",
    ):
        sync_counterparty_portal_role(frappe.get_doc("User", user_name))


def ensure_portal_role() -> None:
    if not frappe.db.exists("Role", PORTAL_ROLE):
        frappe.get_doc(
            {
                "doctype": "Role",
                "role_name": PORTAL_ROLE,
                "desk_access": 0,
                "is_custom": 1,
            }
        ).insert()
        return

    role = frappe.get_doc("Role", PORTAL_ROLE)
    if role.desk_access:
        role.desk_access = 0
        role.save()


def ensure_action_master(action: str) -> None:
    if frappe.db.exists("Workflow Action Master", action):
        return

    frappe.get_doc(
        {
            "doctype": "Workflow Action Master",
            "workflow_action_name": action,
        }
    ).insert()


def ensure_portal_transition(workflow, action: str, base_transition, next_state: str) -> None:
    matches = [
        transition
        for transition in workflow.transitions
        if transition.state == COUNTERPARTY_REVIEW_STATE
        and transition.action == action
    ]
    if matches:
        if (
            len(matches) == 1
            and matches[0].next_state == next_state
            and matches[0].allowed == PORTAL_ROLE
        ):
            return

        frappe.throw(f"Workflow action {action} already exists with different settings.")

    transition_data = {
        fieldname: base_transition.get(fieldname)
        for fieldname in (
            "allow_self_approval",
            "send_email_to_creator",
            "transition_tasks",
            "condition",
        )
    }
    workflow.append(
        "transitions",
        {
            **transition_data,
            "state": COUNTERPARTY_REVIEW_STATE,
            "action": action,
            "next_state": next_state,
            "allowed": PORTAL_ROLE,
        },
    )
