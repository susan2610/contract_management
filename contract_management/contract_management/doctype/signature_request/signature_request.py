# Copyright (c) 2026, Susanna and contributors
# For license information, please see license.txt

import frappe
import json
from frappe.model.document import Document


class SignatureRequest(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		completed_on: DF.Datetime | None
		contract: DF.Link | None
		contract_amendment: DF.Link | None
		document_id: DF.Data | None
		remarks: DF.SmallText | None
		sent_on: DF.Datetime | None
		signed_document: DF.Attach | None
		signing_fields: DF.Code | None
		status: DF.Literal["Draft", "Sent", "In Progress", "Completed", "Rejected", "Cancelled", "Failed"]
		version: DF.Link | None
	# end: auto-generated types

	_DOCTYPE_NAME = "Signature Request"

	def validate(self):
		# Set default signing layout if no layout has been saved.
		if not self.signing_fields:
			self.signing_fields = json.dumps(
				[
					{
						"signer": 1,
						"type": "SIGNATURE",
						"page": 1,
						"x": 24.36,
						"y": 32.31,
						"width": 39.48,
						"height": 4.75,
					},
					{
						"signer": 1,
						"type": "DATE",
						"page": 1,
						"x": 24.36,
						"y": 40.62,
						"width": 20.16,
						"height": 2.38,
					},
					{
						"signer": 2,
						"type": "SIGNATURE",
						"page": 1,
						"x": 24.36,
						"y": 56.06,
						"width": 39.48,
						"height": 4.75,
					},
					{
						"signer": 2,
						"type": "DATE",
						"page": 1,
						"x": 24.36,
						"y": 64.38,
						"width": 20.16,
						"height": 2.38,
					},
				],
				indent=2,
			)

		has_contract = bool(self.contract)
		has_amendment = bool(self.contract_amendment)

		if has_contract == has_amendment:
			frappe.throw(
				"Select either a Contract or a Contract Amendment, not both."
			)

		if has_contract:
			contract_doc = frappe.get_doc("Contract", self.contract)

			if not contract_doc.contract_version:
				frappe.throw(
					"Please set a current version on the Contract before sending a signing request."
				)

			version = next(
				(
					row for row in contract_doc.version_history
					if row.name == contract_doc.contract_version
				),
				None,
			)

			if not version:
				frappe.throw("The Contract's current version could not be found.")

			self.version = version.name

		if has_amendment and self.version:
			frappe.throw(
				"A Contract Amendment signing request must not have a Contract Version."
			)
