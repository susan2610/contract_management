# Copyright (c) 2026, Susanna and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase


class IntegrationTestSignatureRequest(IntegrationTestCase):

    def make_request(self, **overrides):
        data = {
            "doctype": "Signature Request",
            "status": "Draft",
        }
        data.update(overrides)
        return frappe.get_doc(data)

    def test_requires_contract_or_amendment(self):
        request = self.make_request()

        with self.assertRaises(frappe.ValidationError):
            request.validate()

    def test_contract_signing_requires_version(self):
        request = self.make_request(
            contract="CON-TEST",
        )

        with self.assertRaises(frappe.ValidationError):
            request.validate()

    def test_amendment_signing_must_not_have_version(self):
        request = self.make_request(
            contract_amendment="CA-TEST",
            version="CV-TEST",
        )

        with self.assertRaises(frappe.ValidationError):
            request.validate()
