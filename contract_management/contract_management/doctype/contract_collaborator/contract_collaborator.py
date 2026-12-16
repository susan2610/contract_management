
# Copyright (c) 2026, Susanna and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class ContractCollaborator(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		assigned_on: DF.Datetime | None
		collaborator: DF.Link
		comments: DF.SmallText | None
		contract: DF.Link
		invitation_status: DF.Literal["Pending", "Accepted", "Declined", "Revoked"]
		permission_level: DF.Literal["Read Only", "Comment", "Edit"]
		review_status: DF.Literal["Not Started", "In Progress", "Approved", "Changes Requested", "Rejected"]
		reviewed_on: DF.Datetime | None
		role: DF.Literal["Legal Reviewer", "Finance Reviewer", "Business Reviewer", "Compliance Reviewer", "Other"]
	# end: auto-generated types


	_DOCTYPE_NAME = "Contract Collaborator"

	def validate(self):
		if not self.assigned_on:
			self.assigned_on = frappe.utils.now_datetime()

		old_doc = None
		if not self.is_new():
			old_doc = self.get_doc_before_save()

		if old_doc:
			review_changed = (
				old_doc.review_status != self.review_status
				or old_doc.comments != self.comments
			)
		else:
			review_changed = (
				self.review_status not in [None, "Not Started"]
				or bool(self.comments)
			)

		if not review_changed:
			return

		if (
			frappe.session.user != self.collaborator
			and "System Manager" not in frappe.get_roles()
		):
			frappe.throw(
				"Only the assigned collaborator can submit review feedback."
			)

		if (
			self.review_status in ["Changes Requested", "Rejected"]
			and not self.comments
		):
			frappe.throw(
				"Please add comments when requesting changes or rejecting a Contract."
			)

		self.reviewed_on = frappe.utils.now_datetime()
