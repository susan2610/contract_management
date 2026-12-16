# Copyright (c) 2026, Susanna and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase


class IntegrationTestCounterparty(IntegrationTestCase):

    def make_counterparty(self, **overrides):
        data = {
            "doctype": "Counterparty",
            "party_name": f"Test Company {frappe.generate_hash()}",
            "party_type": "Company",
            "email": f"test-{frappe.generate_hash()}@example.com",
        }
        data.update(overrides)
        return frappe.get_doc(data)

    def test_counterparty_creation(self):
        counterparty = self.make_counterparty()
        counterparty.insert()

        self.assertTrue(counterparty.name)
        self.assertEqual(counterparty.party_type, "Company")

    def test_default_status_is_active(self):
        counterparty = self.make_counterparty()
        counterparty.insert()

        self.assertEqual(counterparty.status, "Active")

    def test_counterparty_requires_party_name(self):
        counterparty = self.make_counterparty(party_name=None)

        with self.assertRaises(frappe.MandatoryError):
            counterparty.insert()
