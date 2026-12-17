import os

import frappe
from frappe.model.workflow import apply_workflow

from contract_management.counterparty_access import get_counterparty_for_user


COUNTERPARTY_REVIEW_STATUS = "Counterparty Review"
MAX_COUNTERPARTY_REVIEW_COMMENT_LENGTH = 4000


def get_logged_in_counterparty():
    """Return the active counterparty linked to the logged-in website user."""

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

    counterparty_name = get_counterparty_for_user(frappe.session.user)

    if not counterparty_name:
        frappe.throw("No active counterparty account is linked to your login.")

    return counterparty_name


@frappe.whitelist()
def get_my_contracts() -> list[dict]:
    """Return contracts linked to the logged-in counterparty."""

    counterparty_name = get_logged_in_counterparty()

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


@frappe.whitelist()
def get_contract_details(contract_name: str) -> dict:
    """Return details of a contract belonging to the logged-in counterparty."""

    counterparty_name = get_logged_in_counterparty()

    contract = frappe.db.get_value(
        "Contract",
        {
            "name": contract_name,
            "counterparty": counterparty_name,
        },
        [
            "name",
            "contract_title",
            "contract_type",
            "contract_status",
            "start_date",
            "end_date",
            "contract_version",
        ],
        as_dict=True,
    )

    if not contract:
        frappe.throw("Contract not found or you are not permitted to access it.")

    contract_doc = frappe.get_doc("Contract", contract.name)
    contract_doc.check_permission("read")

    version = None

    if contract.contract_version:
        version = next(
            (
                row for row in contract_doc.version_history
                if row.name == contract.contract_version
            ),
            None,
        )

    contract["document"] = version.document if version else None
    contract["version_title"] = version.version_title if version else None
    contract["version_number"] = version.version_number if version else None

    signature_requests = frappe.get_all(
        "Signature Request",
        filters={"contract": contract.name},
        fields=[
            "status",
            "sent_on",
            "completed_on",
            "signed_document",
            "creation",
        ],
    )

    amendments = frappe.get_all(
        "Contract Amendment",
        filters={"original_contract": contract.name},
        pluck="name",
    )
    if amendments:
        amendement_requests = frappe.get_all(
            "Signature Request",
            filters={"contract_amendment": ["in", amendments]},
            fields=[
                "status",
                "sent_on",
                "completed_on",
                "signed_document",
                "creation",
            ],
        )
        signature_requests.extend(amendement_requests)
    signature_requests.sort(key=lambda r: r.creation, reverse=True)
    
    signature = signature_requests[0] if signature_requests else None

    contract["signature"] = {
        "status": signature.status if signature else None,
        "sent_on": signature.sent_on if signature else None,
        "completed_on": signature.completed_on if signature else None,
        "has_signed_document": bool(
            signature.signed_document if signature else None
        ),
    }

    contract["review_comments"] = frappe.get_all(
        "Comment",
        filters={
            "reference_doctype": "Contract",
            "reference_name": contract.name,
            "comment_type": "Comment",
            "comment_email": frappe.session.user,
            "subject": "Counterparty Review",
        },
        fields=["name", "comment_by", "content", "creation"],
        order_by="creation desc",
        limit=50,
    )

    return contract


@frappe.whitelist()
def download_contract_document(contract_name: str):
    """Serve the current contract version's document to its counterparty."""

    counterparty_name = get_logged_in_counterparty()

    contract = frappe.db.get_value(
        "Contract",
        {
            "name": contract_name,
            "counterparty": counterparty_name,
        },
        ["name", "contract_version"],
        as_dict=True,
    )

    if not contract or not contract.contract_version:
        frappe.throw("Contract document not found.")

    contract_doc = frappe.get_doc("Contract", contract.name)
    contract_doc.check_permission("read")
    version = next(
        (
            row for row in contract_doc.version_history
            if row.name == contract.contract_version
        ),
        None,
    )

    if not version or not version.document:
        frappe.throw("No document is attached to this contract version.")

    file_record = frappe.db.get_value(
        "File",
        {
            "file_url": version.document
        },
        ["file_name", "is_private"],
        as_dict=True,
    )

    if not file_record:
        frappe.throw("The contract document could not be found.")

    file_name = os.path.basename(file_record.file_name)

    folder = "private" if file_record.is_private else "public"
    file_path = frappe.get_site_path(folder, "files", file_name)

    if not os.path.isfile(file_path):
        frappe.throw("The contract document file is not available on the site.")

    with open(file_path, "rb") as file:
        file_content = file.read()

    frappe.local.response.filename = file_name
    frappe.local.response.filecontent = file_content
    frappe.local.response.type = "download"


def get_counterparty_contract(contract_name: str):
    counterparty_name = get_logged_in_counterparty()
    if not isinstance(contract_name, str):
        frappe.throw("A valid contract must be selected.")

    contract_name = contract_name.strip()
    if not contract_name:
        frappe.throw("A contract must be selected.")

    contract = frappe.db.get_value(
        "Contract",
        {"name": contract_name, "counterparty": counterparty_name},
        "name",
    )
    if not contract:
        frappe.throw("Contract not found or you are not permitted to access it.")

    contract_doc = frappe.get_doc("Contract", contract)
    contract_doc.check_permission("read")
    return contract_doc


def validate_review_comment(comment: str, required: bool = True) -> str:
    if comment is None:
        comment = ""
    if not isinstance(comment, str):
        frappe.throw("Review comments must be plain text.")

    comment = comment.strip()
    if required and not comment:
        frappe.throw("Please add a comment before submitting.")
    if len(comment) > MAX_COUNTERPARTY_REVIEW_COMMENT_LENGTH:
        frappe.throw(
            f"Review comments cannot exceed "
            f"{MAX_COUNTERPARTY_REVIEW_COMMENT_LENGTH} characters."
        )

    return comment


def add_counterparty_review_comment(contract, content: str):
    return frappe.get_doc(
        {
            "doctype": "Comment",
            "comment_type": "Comment",
            "comment_email": frappe.session.user,
            "subject": "Counterparty Review",
            "reference_doctype": "Contract",
            "reference_name": contract.name,
            "content": content,
        }
    ).insert(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def submit_counterparty_review_comment(contract_name: str, comment: str) -> dict:
    """Save counterparty feedback on a contract awaiting review."""

    comment = validate_review_comment(comment)
    contract = get_counterparty_contract(contract_name)
    if contract.contract_status != COUNTERPARTY_REVIEW_STATUS:
        frappe.throw("Comments can only be submitted while the contract is awaiting review.")

    review_comment = add_counterparty_review_comment(
        contract,
        f"Counterparty feedback:\n{comment}",
    )
    return {
        "name": review_comment.name,
        "content": review_comment.content,
        "creation": review_comment.creation,
    }


@frappe.whitelist(methods=["POST"])
def submit_counterparty_decision(
    contract_name: str,
    decision: str,
    comment: str = "",
) -> dict:
    """Apply the counterparty's decision through the Contract workflow."""

    workflow_actions = {
        "Approve": "Counterparty Approve",
        "Reject": "Counterparty Reject",
    }
    workflow_action = workflow_actions.get(decision)
    if not workflow_action:
        frappe.throw("Choose either Approve or Reject.")

    comment = validate_review_comment(comment, required=False)
    contract = get_counterparty_contract(contract_name)
    if contract.contract_status != COUNTERPARTY_REVIEW_STATUS:
        frappe.throw("A decision can only be submitted while the contract is awaiting review.")

    previous_flag = frappe.flags.get("counterparty_portal_workflow_action")
    frappe.flags.counterparty_portal_workflow_action = workflow_action
    try:
        updated_contract = apply_workflow(contract, workflow_action)
    finally:
        frappe.flags.counterparty_portal_workflow_action = previous_flag

    decision_comment = f"Counterparty {decision.lower()} this contract."
    if comment:
        decision_comment += f"\n\nCounterparty feedback:\n{comment}"
    add_counterparty_review_comment(updated_contract, decision_comment)

    return {
        "name": updated_contract.name,
        "contract_status": updated_contract.contract_status,
    }


@frappe.whitelist()
def get_my_counterparty():
    """Return the logged-in counterparty's display name."""

    counterparty_name = get_logged_in_counterparty()

    return {
        "name": counterparty_name,
        "party_name": frappe.db.get_value(
            "Counterparty",
            counterparty_name,
            "party_name",
        ),
    }