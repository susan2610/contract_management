# Copyright (c) 2026, Susanna and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from contract_management.contract_management.doctype.contract_version.contract_version import add_contract_version


class ContractAmendment(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		amendment_number: DF.Int
		amendment_title: DF.Data
		changes: DF.TextEditor
		document: DF.Attach | None
		effective_date: DF.Date | None
		original_contract: DF.Link
		reason: DF.SmallText
		status: DF.Literal["Draft", "Under Review", "Approved", "Sent for Signature", "Executed", "Rejected", "Cancelled"]
	# end: auto-generated types

	_DOCTYPE_NAME = "Contract Amendment"


	def before_insert(self):
		self.set_amendment_number()

	def set_amendment_number(self):
		next_number = frappe.db.sql(
			"""
			SELECT COALESCE(MAX(amendment_number), 0) + 1
			FROM `tabContract Amendment`
			WHERE original_contract = %s
			""",
			self.original_contract
		)[0][0]

		self.amendment_number = next_number

	def validate(self):
		contract_status = frappe.db.get_value(
			"Contract",
			self.original_contract,
			"contract_status"
		)

		if contract_status not in ["Executed", "Active"]:
			frappe.throw(
				"Amendments can only be created for Executed or Active Contracts."
			)

		if self.status == "Executed":
			if not self.document:
				frappe.throw(
					"Attach the complete amended contract document before marking it Executed."
				)
			signed_request = frappe.db.exists(
				"Signature Request",
				{
					"contract_amendment": self.name,
					"status": "Completed",
					"signed_document": self.document,
				}
			)

			if not signed_request:
				frappe.throw(
					"An amendment can only be marked Executed after "
					"its linked Documenso Signature Request is completed "
					"and its signed PDF is attached."
				)

		if not self.is_new():
			old_doc = self.get_doc_before_save()

			if old_doc:
				if old_doc.status == "Executed":
					frappe.throw(
						"An executed amendment cannot be edited."
					)

				if old_doc.original_contract != self.original_contract:
					frappe.throw(
						"The original Contract cannot be changed after creating an amendment."
					)

				if old_doc.amendment_number != self.amendment_number:
					frappe.throw(
						"The amendment number cannot be changed."
					)

		duplicate = frappe.db.exists(
			"Contract Amendment",
			{
				"original_contract": self.original_contract,
				"amendment_number": self.amendment_number,
				"name": ["!=", self.name or ""]
			}
		)

		if duplicate:
			frappe.throw(
				"This amendment number already exists for this Contract."
			)

	def on_update(self):
		if self.status != "Executed":
			return

		old_doc = self.get_doc_before_save()

		if old_doc and old_doc.status == "Executed":
			return

		add_contract_version(
			contract_name=self.original_contract,
			document=self.document,
			version_type="Amendment",
			version_title=self.amendment_title,
			change_summary=self.changes,
		)