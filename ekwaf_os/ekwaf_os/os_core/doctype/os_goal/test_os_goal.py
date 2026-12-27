import frappe
from frappe.tests import IntegrationTestCase


class TestOSGoal(IntegrationTestCase):
	def test_create_tenga_goal(self) -> None:
		goal = frappe.get_doc(
			{
				"doctype": "OS Goal",
				"title": "Tenga Test Goal",
				"axis": "Tenga",
				"status": "Open",
			}
		)
		goal.insert(ignore_permissions=True)

		self.assertEqual(goal.axis, "Tenga")
		self.assertEqual(goal.status, "Open")
