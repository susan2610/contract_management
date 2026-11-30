# Copyright (c) 2026, Susanna and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class SignatureRequest(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		completed_on: DF.Datetime | None
		contract: DF.Link
		document_id: DF.Data | None
		remarks: DF.SmallText | None
		sent_on: DF.Datetime | None
		signed_document: DF.Attach | None
		signing_fields: DF.Code | None
		status: DF.Literal["Draft", "Sent", "In Progress", "Completed", "Rejected", "Cancelled", "Failed"]
		version: DF.Link
	# end: auto-generated types

	_DOCTYPE_NAME = "Signature Request"
