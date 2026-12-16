# Copyright (c) 2026, Susanna and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase
from frappe.tests.classes.context_managers import set_user


class IntegrationTestContractCollaborator(IntegrationTestCase):

    def make_collaborator(self, **overrides):
        data = {
            "doctype": "Contract Collaborator",
            "role": "Legal Reviewer",
            "collaborator": "test@example.com",
            "permission_level": "Comment",
            "review_status": "Changes Requested",
        }
        data.update(overrides)
        return frappe.get_doc(data)

    def test_only_assigned_collaborator_can_submit_feedback(self):
        row = self.make_collaborator()

        with self.assertRaises(frappe.ValidationError):
            row.validate()

    def test_changes_requested_requires_comments(self):
        row = self.make_collaborator(collaborator=frappe.session.user)

        with self.assertRaises(frappe.ValidationError):
            row.validate()

    def test_changes_requested_with_comments_is_allowed(self):
        row = self.make_collaborator(
            collaborator=frappe.session.user,
            comments="Please clarify the payment terms.",
        )
        row.validate()
        self.assertTrue(row.reviewed_on)

    def test_default_review_status_does_not_require_feedback(self):
        row = self.make_collaborator(
            collaborator=frappe.session.user,
            review_status="Not Started",
        )
        row.validate()
        self.assertTrue(row.assigned_on)
