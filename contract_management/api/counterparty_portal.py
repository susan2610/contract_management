import os
import frappe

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

    counterparty_name = frappe.db.get_value(
        "Counterparty",
        {"email": user.email, "status": "Active"},
        "name",
    )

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

    version = None

    if contract.contract_version:
        contract_doc = frappe.get_doc("Contract", contract.name)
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

    contract["approvals"] = frappe.get_all(
        "Contract Approval",
        filters={"contract": contract.name},
        fields=[
            "approval_level",
            "approver_role",
            "approver_status",
        ],
        order_by="approval_level asc",
    )

    signature_requests = frappe.get_all(
        "Signature Request",
        filters={"contract": contract.name},
        fields=[
            "status",
            "sent_on",
            "completed_on",
            "signed_document",
        ],
        order_by="creation desc",
        limit_page_length=1,
    )

    signature = signature_requests[0] if signature_requests else None

    contract["signature"] = {
        "status": signature.status if signature else None,
        "sent_on": signature.sent_on if signature else None,
        "completed_on": signature.completed_on if signature else None,
        "has_signed_document": bool(
            signature.signed_document if signature else None
        ),
    }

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