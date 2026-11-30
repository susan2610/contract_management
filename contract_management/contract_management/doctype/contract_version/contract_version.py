# Copyright (c) 2026, Susanna and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class ContractVersion(Document):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from frappe.types import DF

        change_summary: DF.TextEditor | None
        contract: DF.Link
        created_by: DF.Link | None
        created_on: DF.Datetime | None
        document: DF.Attach
        is_current_version: DF.Check
        review_status: DF.Literal["Draft", "In Review", "Approved", "Rejected", "Superseded"]
        version_number: DF.Int
        version_title: DF.Data | None
        version_type: DF.Literal["Initial Draft", "Revised Draft", "Legal Review", "Final Version", "Amendment"]
    # end: auto-generated types

    def before_insert(self):
        self.set_version_number()
        self.set_audit_fields()
        self.set_current_version()

    def validate(self):
        if not self.is_new():
            contract_status = frappe.db.get_value(
                "Contract",
                self.contract,
                "contract_status"
            )

            locked_statuses = [
                "Executed",
                "Active",
                "Expired",
                "Terminated"
            ]

            if contract_status in locked_statuses:
                frappe.throw(
                    "This contract version cannot be edited because "
                    "the contract has been executed or closed."
                )

    def set_version_number(self):
        next_number = frappe.db.sql(
            """
            SELECT COALESCE(MAX(version_number), 0) + 1
            FROM `tabContract Version`
            WHERE contract = %s
            """,
            self.contract
        )[0][0]

        self.version_number = next_number

    def set_audit_fields(self):
        self.created_by = frappe.session.user
        self.created_on = frappe.utils.now_datetime()

    def set_current_version(self):
        frappe.db.sql(
            """
            UPDATE `tabContract Version`
            SET is_current_version = 0
            WHERE contract = %s
            """,
            self.contract
        )

        self.is_current_version = 1

    def after_insert(self):
        frappe.db.set_value(
            "Contract",
            self.contract,
            "contract_version",
            self.name,
            update_modified=False
        )
