
# Copyright (c) 2026, Susanna and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase


EXTRA_TEST_RECORD_DEPENDENCIES = []
IGNORE_TEST_RECORD_DEPENDENCIES = []


class IntegrationTestContract(IntegrationTestCase):

    def setUp(self):
        super().setUp()

        unique_id = frappe.generate_hash()

        self.counterparty = frappe.get_doc({
            "doctype": "Counterparty",
            "party_name": f"Contract Test Counterparty {unique_id}",
            "party_type": "Company",
            "email": f"contract-{unique_id}@example.com",
        }).insert(ignore_permissions=True)

    def make_contract(self, **overrides):
        contract_data = {
            "doctype": "Contract",
            "contract_title": "Test Contract",
            "contract_type": "Master Services Agreement",
            "counterparty": self.counterparty.name,
            "contract_owner": frappe.session.user,
        }
        contract_data.update(overrides)

        return frappe.get_doc(contract_data)

    def test_contract_creation(self):
        contract = self.make_contract()
        contract.insert(ignore_permissions=True)

        self.assertTrue(contract.name.startswith("CON-"))
        self.assertEqual(contract.contract_title, "Test Contract")
        self.assertEqual(contract.contract_type, "Master Services Agreement")
        self.assertEqual(contract.counterparty, self.counterparty.name)

    def test_default_contract_status_is_draft(self):
        contract = self.make_contract()
        contract.insert(ignore_permissions=True)

        self.assertEqual(contract.contract_status, "Draft")

    def test_default_contract_owner_is_current_user(self):
        contract = self.make_contract(contract_owner=None)
        contract.insert(ignore_permissions=True)

        self.assertEqual(contract.contract_owner, frappe.session.user)

    def test_contract_requires_title(self):
        contract = self.make_contract(contract_title=None)

        with self.assertRaises(frappe.MandatoryError):
            contract.insert(ignore_permissions=True)
