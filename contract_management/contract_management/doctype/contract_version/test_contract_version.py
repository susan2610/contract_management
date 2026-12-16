# Copyright (c) 2026, Susanna and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase

from contract_management.contract_management.doctype.contract_version.contract_version import (
    add_contract_version,
)


EXTRA_TEST_RECORD_DEPENDENCIES = []
IGNORE_TEST_RECORD_DEPENDENCIES = []


class IntegrationTestContractVersion(IntegrationTestCase):

    def setUp(self):
        super().setUp()

        unique_id = frappe.generate_hash()

        counterparty = frappe.get_doc({
            "doctype": "Counterparty",
            "party_name": f"Version Test Counterparty {unique_id}",
            "party_type": "Company",
            "email": f"version-{unique_id}@example.com",
        }).insert(ignore_permissions=True)

        self.contract = frappe.get_doc({
            "doctype": "Contract",
            "contract_title": f"Version Test Contract {unique_id}",
            "contract_type": "Master Services Agreement",
            "counterparty": counterparty.name,
            "contract_owner": frappe.session.user,
        }).insert(ignore_permissions=True)

    def test_adding_versions_increments_number_and_updates_current(self):
        first_version = add_contract_version(
            contract_name=self.contract.name,
            document="/files/test-contract-v1.pdf",
            version_type="Initial Draft",
            version_title="Initial Version",
        )

        second_version = add_contract_version(
            contract_name=self.contract.name,
            document="/files/test-contract-v2.pdf",
            version_type="Revised Draft",
            version_title="Revised Version",
        )

        self.contract.reload()

        self.assertEqual(len(self.contract.version_history), 2)
        self.assertEqual(first_version.version_number, 1)
        self.assertEqual(second_version.version_number, 2)

        self.assertEqual(
            self.contract.version_history[0].is_current_version, 0
        )
        self.assertEqual(
            self.contract.version_history[1].is_current_version, 1
        )

        self.assertEqual(
            self.contract.contract_version,
            second_version.name,
        )

    def test_version_metadata_and_review_status(self):
        version = add_contract_version(
            contract_name=self.contract.name,
            document="/files/test-amendment.pdf",
            version_type="Amendment",
            version_title="Scope Amendment",
            change_summary="Updated project scope",
        )

        self.assertEqual(version.version_type, "Amendment")
        self.assertEqual(version.review_status, "Approved")
        self.assertEqual(version.version_title, "Scope Amendment")
        self.assertEqual(version.change_summary, "Updated project scope")
        self.assertEqual(version.created_by, frappe.session.user)
        self.assertTrue(version.created_on)
        self.assertEqual(version.is_current_version, 1)

    def test_non_amendment_version_defaults_to_draft_review(self):
        version = add_contract_version(
            contract_name=self.contract.name,
            document="/files/test-contract.pdf",
            version_type="Initial Draft",
        )

        self.assertEqual(version.review_status, "Draft")
