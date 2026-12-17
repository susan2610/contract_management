# Copyright (c) 2026, Susanna and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from contract_management.counterparty_access import (
    get_counterparty_for_user,
    is_website_user,
)


class Contract(Document):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from contract_management.contract_management.doctype.contract_collaborator.contract_collaborator import ContractCollaborator
        from contract_management.contract_management.doctype.contract_version.contract_version import ContractVersion
        from frappe.types import DF

        amended_from: DF.Link | None
        cancellation_reason: DF.SmallText | None
        collaborator_details: DF.Table[ContractCollaborator]
        contract_document: DF.Attach | None
        contract_owner: DF.Link
        contract_status: DF.Literal["Draft", "Internal Review", "Pending Approval", "Counterparty Review", "Approved", "Sent for Signature", "Partially Signed", "Executed", "Active", "Rejected", "Cancelled", "Expired", "Terminated"]
        contract_title: DF.Data
        contract_type: DF.Literal["Master Services Agreement", "Non-Disclosure Agreement", "Service Agreement", "Employment Agreement", "Vendor Agreement", "Partnership Agreement", "Other"]
        contract_value: DF.Currency
        contract_version: DF.Link | None
        counterparty: DF.Link
        currency: DF.Link | None
        description: DF.SmallText | None
        end_date: DF.Date | None
        start_date: DF.Date | None
        version_history: DF.Table[ContractVersion]
    # end: auto-generated types

    _DOCTYPE_NAME = "Contract"

    def before_submit(self):
        if not is_website_user(frappe.session.user):
            return

        old_doc = self.get_doc_before_save()
        if (
            frappe.flags.get("counterparty_portal_workflow_action")
            != "Counterparty Approve"
            or not old_doc
            or old_doc.contract_status != "Counterparty Review"
            or self.contract_status != "Approved"
        ):
            frappe.throw("Counterparties can only submit a contract by approving it.")

    def validate(self):
        self.validate_counterparty_portal_update()

        for row in self.version_history:
            if not row.created_by:
                row.created_by = frappe.session.user

            if not row.created_on:
                row.created_on = frappe.utils.now_datetime()

        current_versions = [
            row for row in self.version_history if row.is_current_version
        ]

        if current_versions:
            current_version = current_versions[-1]
            self.contract_version = current_version.name
            self.current_version_display = current_version.version_title or ""
        else:
            self.contract_version = None
            self.current_version_display = None

    def validate_counterparty_portal_update(self):
        user = frappe.session.user
        if not is_website_user(user):
            return

        counterparty = get_counterparty_for_user(user)
        if not counterparty or self.counterparty != counterparty:
            frappe.throw("You are not permitted to update this contract.")

        old_doc = self.get_doc_before_save()
        if not old_doc:
            frappe.throw("Counterparties cannot create contracts.")

        changed_fields = [
            field.fieldname
            for field in self.meta.fields
            if self.get(field.fieldname) != old_doc.get(field.fieldname)
        ]
        if not changed_fields:
            return

        workflow_action_targets = {
            "Counterparty Approve": "Approved",
            "Counterparty Reject": "Rejected",
        }
        workflow_action = frappe.flags.get("counterparty_portal_workflow_action")
        if not workflow_action:
            frappe.throw(
                "Counterparties can only update contracts through the review actions."
            )

        if (
            workflow_action not in workflow_action_targets
            or old_doc.contract_status != "Counterparty Review"
            or self.contract_status != workflow_action_targets[workflow_action]
        ):
            frappe.throw("This counterparty workflow transition is not permitted.")