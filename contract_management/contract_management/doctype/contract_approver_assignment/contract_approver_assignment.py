# Copyright (c) 2026, Susanna and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class ContractApproverAssignment(Document):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from frappe.types import DF

        approver: DF.Link
        approver_role: DF.Literal[
            "Legal Head", "Finance Head", "Department Head", "Management", "Other"
        ]
        approval_level: DF.Int | None

    # end: auto-generated types
