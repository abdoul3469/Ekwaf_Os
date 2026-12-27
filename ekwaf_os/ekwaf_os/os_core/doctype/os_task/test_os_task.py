import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import today


class TestOSTask(IntegrationTestCase):
	def make_goal(self, name: str, axis: str) -> frappe.Document:
		return frappe.get_doc(
			{
				"doctype": "OS Goal",
				"title": name,
				"axis": axis,
			}
		).insert(ignore_permissions=True)

	def make_task(self, name: str, axis: str = "Trade", **values) -> frappe.Document:
		data = {
			"doctype": "OS Task",
			"title": name,
			"axis": axis,
			"task_type": "Inbound",
			"status": "Open",
		}
		data.update(values)
		return frappe.get_doc(data).insert(ignore_permissions=True)

	def test_goal_axis_must_match_task_axis(self) -> None:
		tenga_goal = self.make_goal("Tenga Test Goal", "Tenga")

		with self.assertRaises(frappe.ValidationError):
			self.make_task("Mismatched Goal Task", goal=tenga_goal.name)

	def test_park_and_delegate_triage(self) -> None:
		parked_task = self.make_task("Parked Task", triage="Park")
		self.assertEqual(parked_task.status, "Parked")

		with self.assertRaises(frappe.ValidationError):
			self.make_task("Delegated Task", triage="Delegate")

	def test_completed_on_is_set_for_done_and_cleared_otherwise(self) -> None:
		done_task = self.make_task("Done Task", status="Done")
		self.assertEqual(done_task.completed_on, today())

		done_task.status = "Open"
		done_task.save(ignore_permissions=True)
		self.assertIsNone(done_task.completed_on)
