# Copyright (c) 2026, Susanna and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase
from frappe.tests.classes.context_managers import set_user


EXTRA_TEST_RECORD_DEPENDENCIES = []
IGNORE_TEST_RECORD_DEPENDENCIES = []


class IntegrationTestContractApproval(IntegrationTestCase):
    def create_approver(self):
        email = f"approval-test-{frappe.generate_hash(length=8)}@example.com"

        user = frappe.new_doc("User")
        user.email = email
        user.first_name = "Approval Test"
        user.user_type = "System User"
        user.send_welcome_email = 0
        user.new_password = "TestPassword123!"
        user.flags.ignore_password_policy = True
        user.append("roles", {"role": "Contract Approver"})
        user.insert(ignore_permissions=True)

        return email

    def create_contract(self, status="Pending Approval"):
        counterparty = frappe.get_doc({
            "doctype": "Counterparty",
            "party_name": f"Approval Test Company {frappe.generate_hash(length=6)}",
            "party_type": "Company",
            "email": f"counterparty-{frappe.generate_hash(length=6)}@example.com",
        }).insert(ignore_permissions=True)

        contract = frappe.get_doc({
            "doctype": "Contract",
            "contract_title": "Approval Workflow Test",
            "contract_type": "Master Services Agreement",
            "counterparty": counterparty.name,
            "contract_owner": "Administrator",
            "contract_status": "Draft",
        }).insert(ignore_permissions=True)

        if status != "Draft":
            contract.db_set("contract_status", status)
            contract.reload()

        return contract

    def create_approval(self, contract, approver, level=1, role="Legal Head"):
        return frappe.get_doc({
            "doctype": "Contract Approval",
            "contract": contract.name,
            "approval_level": level,
            "approver": approver,
            "approver_role": role,
        }).insert(ignore_permissions=True)

    def submit_decision(self, approval_name, approver, decision):
        with set_user(approver):
            approval = frappe.get_doc("Contract Approval", approval_name)
            approval.decision = decision
            approval.save()

    def test_first_approval_does_not_advance_contract(self):
        contract = self.create_contract()
        first_approver = self.create_approver()
        second_approver = self.create_approver()

        first = self.create_approval(contract, first_approver, 1, "Legal Head")
        self.create_approval(contract, second_approver, 2, "Finance Head")

        self.submit_decision(first.name, first_approver, "Approve")

        contract.reload()
        self.assertEqual(contract.contract_status, "Pending Approval")

    def test_all_approvals_advance_contract(self):
        contract = self.create_contract()
        first_approver = self.create_approver()
        second_approver = self.create_approver()

        first = self.create_approval(contract, first_approver, 1, "Legal Head")
        second = self.create_approval(contract, second_approver, 2, "Finance Head")

        self.submit_decision(first.name, first_approver, "Approve")
        self.submit_decision(second.name, second_approver, "Approve")

        contract.reload()
        self.assertEqual(contract.contract_status, "Counterparty Review")

    def test_rejection_immediately_rejects_contract(self):
        contract = self.create_contract()
        approver = self.create_approver()
        approval = self.create_approval(contract, approver)

        self.submit_decision(approval.name, approver, "Reject")

        contract.reload()
        self.assertEqual(contract.contract_status, "Rejected")

    def test_request_changes_returns_contract_to_draft(self):
        contract = self.create_contract()
        approver = self.create_approver()
        approval = self.create_approval(contract, approver)

        self.submit_decision(approval.name, approver, "Request Changes")

        contract.reload()
        self.assertEqual(contract.contract_status, "Draft")

    def test_unassigned_user_cannot_submit_decision(self):
        contract = self.create_contract()
        approver = self.create_approver()
        other_user = self.create_approver()
        approval = self.create_approval(contract, approver)

        with set_user(other_user):
            approval = frappe.get_doc("Contract Approval", approval.name)
            approval.decision = "Approve"

            with self.assertRaises(frappe.ValidationError):
                approval.save(ignore_permissions=True)

    def test_submitted_decision_cannot_be_changed(self):
        contract = self.create_contract()
        approver = self.create_approver()
        approval = self.create_approval(contract, approver)

        self.submit_decision(approval.name, approver, "Approve")

        with set_user(approver):
            approval = frappe.get_doc("Contract Approval", approval.name)
            approval.decision = "Reject"

            with self.assertRaises(frappe.ValidationError):
                approval.save()

    def test_submitted_approval_comments_cannot_be_changed(self):
        contract = self.create_contract()
        approver = self.create_approver()
        approval = self.create_approval(contract, approver)

        with set_user(approver):
            approval = frappe.get_doc("Contract Approval", approval.name)
            approval.comments = "Approved after legal review."
            approval.decision = "Approve"
            approval.save()

            approval.comments = "Changed after submission."

            with self.assertRaises(frappe.ValidationError):
                approval.save()
