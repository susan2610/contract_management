
# Copyright (c) 2026, Susanna and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase


EXTRA_TEST_RECORD_DEPENDENCIES = []
IGNORE_TEST_RECORD_DEPENDENCIES = []


class IntegrationTestContractAmendment(IntegrationTestCase):

    def setUp(self):
        super().setUp()

        unique_id = frappe.generate_hash()

        self.counterparty = frappe.get_doc({
            "doctype": "Counterparty",
            "party_name": f"Amendment Test Counterparty {unique_id}",
            "party_type": "Company",
            "email": f"amendment-{unique_id}@example.com",
        }).insert(ignore_permissions=True)

        self.contract = frappe.get_doc({
            "doctype": "Contract",
            "contract_title": f"Amendment Test Contract {unique_id}",
            "contract_type": "Master Services Agreement",
            "counterparty": self.counterparty.name,
            "contract_owner": frappe.session.user,
        }).insert(ignore_permissions=True)

        # Set Active directly for test setup, bypassing workflow transitions.
        frappe.db.set_value(
            "Contract",
            self.contract.name,
            "contract_status",
            "Active",
        )

        self.contract.reload()

    def save_without_workflow(self, amendment):
        previous_flag = frappe.flags.get("in_install")
        frappe.flags.in_install = "frappe"

        try:
            amendment.save(ignore_permissions=True)
        finally:
            frappe.flags.in_install = previous_flag

    def make_amendment(self, status="Draft", document=None):
        return frappe.get_doc({
            "doctype": "Contract Amendment",
            "original_contract": self.contract.name,
            "amendment_title": "Test Amendment",
            "reason": "Automated test",
            "changes": "Test changes",
            "status": status,
            "document": document,
        })

    def make_completed_signature_request(self, amendment, document):
        frappe.get_doc({
            "doctype": "Signature Request",
            "contract_amendment": amendment.name,
            "status": "Completed",
            "signed_document": document,
        }).insert(ignore_permissions=True)

    def test_draft_amendment_does_not_create_version(self):
        amendment = self.make_amendment()
        amendment.insert(ignore_permissions=True)

        self.contract.reload()

        self.assertEqual(len(self.contract.version_history), 0)
        self.assertFalse(self.contract.contract_version)

    def test_executing_amendment_creates_one_version(self):
        amendment = self.make_amendment()
        amendment.insert(ignore_permissions=True)

        amendment.document = "/files/test-amendment.pdf"
        self.make_completed_signature_request(amendment, amendment.document)
        amendment.status = "Executed"
        self.save_without_workflow(amendment)

        self.contract.reload()

        self.assertEqual(len(self.contract.version_history), 1)

        version = self.contract.version_history[0]

        self.assertEqual(version.version_number, 1)
        self.assertEqual(version.version_type, "Amendment")
        self.assertEqual(version.is_current_version, 1)
        self.assertEqual(version.review_status, "Approved")
        self.assertEqual(self.contract.contract_version, version.name)

    def test_saving_executed_amendment_does_not_create_duplicate_version(self):
        amendment = self.make_amendment()
        amendment.insert(ignore_permissions=True)

        amendment.document = "/files/test-amendment.pdf"
        self.make_completed_signature_request(amendment, amendment.document)
        amendment.status = "Executed"
        self.save_without_workflow(amendment)

        amendment.reload()
        self.contract.reload()

        version_count = len(self.contract.version_history)

        with self.assertRaises(frappe.ValidationError):
            self.save_without_workflow(amendment)

        self.contract.reload()

        self.assertEqual(len(self.contract.version_history), version_count)

    def test_executed_amendment_requires_document(self):
        amendment = self.make_amendment(status="Executed")

        with self.assertRaises(frappe.ValidationError):
            amendment.insert(ignore_permissions=True)
