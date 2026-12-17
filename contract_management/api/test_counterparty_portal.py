from unittest.mock import patch

import frappe
from frappe.model.workflow import apply_workflow
from frappe.tests import IntegrationTestCase
from frappe.tests.classes.context_managers import set_user

from contract_management.api.counterparty_portal import (
    get_contract_details,
    submit_counterparty_decision,
    submit_counterparty_review_comment,
)
from contract_management.counterparty_access import (
    PORTAL_ROLE,
    sync_counterparty_portal_role,
)


class IntegrationTestCounterpartyPortal(IntegrationTestCase):
    def create_counterparty(self):
        email = f"counterparty-{frappe.generate_hash(length=8)}@example.com"
        counterparty = frappe.get_doc(
            {
                "doctype": "Counterparty",
                "party_name": f"Portal Test {frappe.generate_hash(length=6)}",
                "party_type": "Company",
                "email": email,
            }
        ).insert(ignore_permissions=True)
        return counterparty, email

    def create_portal_user(self, email):
        user = frappe.get_doc(
            {
                "doctype": "User",
                "email": email,
                "first_name": "Portal Test",
                "user_type": "Website User",
                "send_welcome_email": 0,
            }
        )
        user.flags.ignore_password_policy = True
        user.insert(ignore_permissions=True)
        user.reload()

        self.assertIn(PORTAL_ROLE, [role.role for role in user.roles])
        self.assertEqual(user.user_type, "Website User")
        self.assertFalse(frappe.db.get_value("Role", PORTAL_ROLE, "desk_access"))
        return user.name

    def create_contract_manager(self):
        email = f"contract-manager-{frappe.generate_hash(length=8)}@example.com"
        user = frappe.get_doc(
            {
                "doctype": "User",
                "email": email,
                "first_name": "Contract Manager Test",
                "user_type": "System User",
                "send_welcome_email": 0,
                "roles": [{"role": "Contract Manager"}],
            }
        )
        user.flags.ignore_password_policy = True
        user.insert(ignore_permissions=True)
        return user.name

    def create_contract(self, counterparty, status="Counterparty Review"):
        contract = frappe.get_doc(
            {
                "doctype": "Contract",
                "contract_title": "Counterparty Portal Test",
                "contract_type": "Master Services Agreement",
                "counterparty": counterparty.name,
                "contract_owner": frappe.session.user,
                "contract_status": "Draft",
            }
        ).insert(ignore_permissions=True)

        if status != "Draft":
            contract.db_set("contract_status", status)
            contract.reload()

        return contract

    def create_portal_contract(self, status="Counterparty Review"):
        counterparty, email = self.create_counterparty()
        user = self.create_portal_user(email)
        contract = self.create_contract(counterparty, status)
        return user, contract

    def test_counterparty_comment_is_saved_and_returned(self):
        user, contract = self.create_portal_contract()

        with set_user(user):
            result = submit_counterparty_review_comment(
                contract.name,
                "Please clarify the renewal term.",
            )
            details = get_contract_details(contract.name)

        self.assertTrue(result["name"])
        self.assertEqual(len(details["review_comments"]), 1)
        self.assertIn(
            "Please clarify the renewal term.",
            details["review_comments"][0].content,
        )

    def test_counterparty_approval_uses_workflow_and_records_decision(self):
        user, contract = self.create_portal_contract()

        with set_user(user):
            result = submit_counterparty_decision(
                contract.name,
                "Approve",
                "The agreement looks good.",
            )

        contract.reload()
        self.assertEqual(result["contract_status"], "Approved")
        self.assertEqual(contract.contract_status, "Approved")
        self.assertEqual(contract.docstatus, 1)
        self.assertTrue(
            frappe.db.exists(
                "Comment",
                {
                    "reference_doctype": "Contract",
                    "reference_name": contract.name,
                    "comment_type": "Workflow",
                    "content": "Approved",
                },
            )
        )
        decision_comment = frappe.db.get_value(
            "Comment",
            {
                "reference_doctype": "Contract",
                "reference_name": contract.name,
                "comment_type": "Comment",
                "comment_email": user,
                "subject": "Counterparty Review",
            },
            "content",
        )
        self.assertIn("The agreement looks good.", decision_comment)

    def test_counterparty_rejection_uses_workflow(self):
        user, contract = self.create_portal_contract()

        with set_user(user):
            result = submit_counterparty_decision(contract.name, "Reject")

        contract.reload()
        self.assertEqual(result["contract_status"], "Rejected")
        self.assertEqual(contract.contract_status, "Rejected")
        self.assertEqual(contract.docstatus, 0)

    def test_counterparty_cannot_comment_on_another_company_contract(self):
        user, contract = self.create_portal_contract()
        other_counterparty, _ = self.create_counterparty()
        other_contract = self.create_contract(other_counterparty)

        with set_user(user):
            visible_contracts = frappe.get_list("Contract", pluck="name")
            with self.assertRaises(frappe.ValidationError):
                submit_counterparty_review_comment(
                    other_contract.name,
                    "Unauthorized comment.",
                )

            self.assertFalse(frappe.has_permission(other_contract, "read"))
            self.assertIn(contract.name, visible_contracts)
            self.assertNotIn(other_contract.name, visible_contracts)

    def test_review_actions_are_rejected_outside_counterparty_review(self):
        user, contract = self.create_portal_contract(status="Draft")

        with set_user(user):
            with self.assertRaises(frappe.ValidationError):
                submit_counterparty_review_comment(
                    contract.name,
                    "This should not be accepted.",
                )

            with self.assertRaises(frappe.ValidationError):
                submit_counterparty_decision(contract.name, "Approve")

    def test_counterparty_cannot_edit_contract_fields_directly(self):
        user, contract = self.create_portal_contract()

        with set_user(user):
            contract = frappe.get_doc("Contract", contract.name)
            contract.contract_title = "Unauthorized direct update"

            with self.assertRaises(frappe.ValidationError):
                contract.save()

            contract.reload()
            with self.assertRaises(frappe.PermissionError):
                contract.submit()

    def test_counterparty_workflow_flag_must_match_action(self):
        user, contract = self.create_portal_contract()

        with set_user(user):
            contract = frappe.get_doc("Contract", contract.name)
            contract.contract_status = "Rejected"
            previous_flag = frappe.flags.get("counterparty_portal_workflow_action")
            frappe.flags.counterparty_portal_workflow_action = True
            try:
                with self.assertRaises(frappe.ValidationError):
                    contract.save()
            finally:
                frappe.flags.counterparty_portal_workflow_action = previous_flag

    def test_portal_role_sync_is_idempotent_for_website_users(self):
        user, _ = self.create_portal_contract()
        user_doc = frappe.get_doc("User", user)
        original_modified = user_doc.modified

        sync_counterparty_portal_role(user_doc)

        user_doc.reload()
        self.assertEqual(user_doc.user_type, "Website User")
        self.assertEqual(
            sum(role.role == PORTAL_ROLE for role in user_doc.roles),
            1,
        )
        self.assertEqual(user_doc.modified, original_modified)

    def test_portal_role_sync_rejects_desk_enabled_roles(self):
        user, _ = self.create_portal_contract()
        user_doc = frappe.get_doc("User", user)
        user_doc.set(
            "roles",
            [role for role in user_doc.roles if role.role != PORTAL_ROLE],
        )
        user_doc.append("roles", {"role": "Website Manager"})

        with (
            patch(
                "contract_management.counterparty_access.get_counterparty_for_user",
                return_value="CP-PORTAL-TEST",
            ),
            patch(
                "contract_management.counterparty_access.frappe.get_doc",
                return_value=user_doc,
            ),
            self.assertRaises(frappe.ValidationError),
        ):
            sync_counterparty_portal_role(user_doc)

        self.assertEqual(user_doc.user_type, "Website User")
        self.assertNotIn(PORTAL_ROLE, [role.role for role in user_doc.roles])

    def test_contract_manager_workflow_actions_are_preserved(self):
        manager = self.create_contract_manager()
        contract = self.create_contract(
            self.create_counterparty()[0],
            status="Counterparty Review",
        )

        with set_user(manager):
            updated_contract = apply_workflow(
                frappe.get_doc("Contract", contract.name),
                "Accept",
            )

        self.assertEqual(updated_contract.contract_status, "Approved")
