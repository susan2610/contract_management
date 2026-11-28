# Copyright (c) 2026, Susanna and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class Counterparty(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		address: DF.SmallText | None
		contact_person: DF.Data | None
		country: DF.Data | None
		email: DF.Data
		notes: DF.SmallText | None
		party_name: DF.Data
		party_type: DF.Literal["Company", "Individual", "Government", "Other"]
		phone: DF.Phone | None
		registration_number: DF.Data | None
		status: DF.Literal["Active", "Inactive", "Blacklisted"]
		tax_id: DF.Data | None
		website: DF.Data | None
	# end: auto-generated types

	_DOCTYPE_NAME = "Counterparty"
