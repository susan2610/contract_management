# Copyright (c) 2026, Susanna and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class Contract(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		cancellation_reason: DF.SmallText | None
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
	# end: auto-generated types

	_DOCTYPE_NAME = "Contract"
