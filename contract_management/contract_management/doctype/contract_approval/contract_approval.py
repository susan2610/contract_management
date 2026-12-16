# Copyright (c) 2026, Susanna and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.model.workflow import apply_workflow


class ContractApproval(Document):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from frappe.types import DF

        approval_level: DF.Int
        approver: DF.Link
        approver_role: DF.Literal[
            "Legal Head", "Finance Head", "Department Head", "Management", "Other"
        ]
        approver_status: DF.Literal[
            "Pending", "In Progress", "Approved", "Rejected", "Skipped"
        ]
        assigned_on: DF.Datetime | None
        comments: DF.SmallText | None
        contract: DF.Link
        decision: DF.Literal["", "Approve", "Reject", "Request Changes"]
        decision_date: DF.Datetime | None

    # end: auto-generated types

    _DOCTYPE_NAME = "Contract Approval"

    def before_insert(self):
        if not self.assigned_on:
            self.assigned_on = frappe.utils.now_datetime()

        if self.decision:
            frappe.throw(
                "Create the approval assignment first. "
                "The approver must submit their decision afterward."
            )

    def validate(self):
        old_doc = self.get_doc_before_save()

        if old_doc and old_doc.decision:
            protected_fields = [
                "contract",
                "approver",
                "approval_level",
                "approver_role",
                "approver_status",
                "decision",
                "decision_date",
                "assigned_on",
                "comments",
            ]

            for field in protected_fields:
                if self.get(field) != old_doc.get(field):
                    frappe.throw(
                        "A submitted approval decision and its history "
                        "cannot be changed."
                    )

            return

        if not self.decision:
            return

        if not old_doc:
            frappe.throw(
                "Create the approval assignment before submitting a decision."
            )

        if (
            frappe.session.user != self.approver
            and frappe.session.user != "Administrator"
            and "System Manager" not in frappe.get_roles()
        ):
            frappe.throw(
                "Only the assigned approver can submit an approval decision."
            )

        contract = frappe.get_doc("Contract", self.contract)

        if contract.contract_status != "Pending Approval":
            frappe.throw(
                "Approval decisions can only be submitted while the "
                "contract is Pending Approval."
            )

        if self.decision == "Approve":
            self.approver_status = "Approved"
        elif self.decision == "Reject":
            self.approver_status = "Rejected"
        elif self.decision == "Request Changes":
            self.approver_status = "In Progress"

        self.decision_date = frappe.utils.now_datetime()

    def on_update(self):
        old_doc = self.get_doc_before_save()

        if not old_doc or old_doc.decision == self.decision or not self.decision:
            return

        contract = frappe.get_doc("Contract", self.contract)

        if contract.contract_status != "Pending Approval":
            return

        if self.decision == "Reject":
            apply_workflow(contract, "Reject")
            return

        if self.decision == "Request Changes":
            apply_workflow(contract, "Request Changes")
            return

        if self.decision == "Approve":
            statuses = frappe.get_all(
                "Contract Approval",
                filters={"contract": self.contract},
                pluck="approver_status",
            )

            if statuses and all(
                status in ["Approved", "Skipped"] for status in statuses
            ):
                apply_workflow(contract, "Approve")
