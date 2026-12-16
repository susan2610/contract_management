# Copyright (c) 2026, Susanna and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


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

    def validate(self):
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