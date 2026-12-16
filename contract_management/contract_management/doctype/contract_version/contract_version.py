# Copyright (c) 2026, Susanna and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


def add_contract_version(
    contract_name,
    document,
    version_type,
    version_title=None,
    change_summary=None,
):
    contract = frappe.get_doc("Contract", contract_name)

    for row in contract.version_history:
        row.is_current_version = 0

    next_number = max(
        (row.version_number or 0 for row in contract.version_history),
        default=0,
    ) + 1

    contract.append(
        "version_history",
        {
            "version_number": next_number,
            "document": document,
            "version_type": version_type,
            "version_title": version_title,
            "change_summary": change_summary,
            "created_by": frappe.session.user,
            "created_on": frappe.utils.now_datetime(),
            "is_current_version": 1,
            "review_status": "Approved" if version_type == "Amendment" else "Draft",
        },
    )

    contract.save(ignore_permissions=True)

    current_version = contract.version_history[-1]

    frappe.db.set_value(
        "Contract",
        contract.name,
        "contract_version",
        current_version.name,
        update_modified=False,
    )

    return current_version


class ContractVersion(Document):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from frappe.types import DF

        change_summary: DF.TextEditor | None
        created_by: DF.Link | None
        created_on: DF.Datetime | None
        document: DF.Attach
        is_current_version: DF.Check
        parent: DF.Data
        parentfield: DF.Data
        parenttype: DF.Data
        review_status: DF.Literal["Draft", "In Review", "Approved", "Rejected", "Superseded"]
        version_number: DF.Int
        version_title: DF.Data | None
        version_type: DF.Literal["Initial Draft", "Revised Draft", "Legal Review", "Final Version", "Amendment"]
    # end: auto-generated types

    def validate(self):
        if not self.created_by:
            self.created_by = frappe.session.user

        if not self.created_on:
            self.created_on = frappe.utils.now_datetime()

        if not self.document:
            frappe.throw("Attach the contract document before saving this version.")

        if not self.version_type:
            frappe.throw("Version Type is required.")

        if self.parenttype != "Contract" or self.parentfield != "version_history":
            frappe.throw("Contract Version must belong to a Contract's version history.")
