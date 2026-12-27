import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, getdate, today


class TestOSCycle(IntegrationTestCase):
	def make_cycle(self, name: str, status: str = "Planned", end_date=None) -> frappe.Document:
		cycle = frappe.get_doc(
			{
				"doctype": "OS Cycle",
				"cycle_name": name,
				"axis": "Personal",
				"start_date": today(),
				"end_date": end_date,
				"status": status,
			}
		)
		cycle.insert(ignore_permissions=True)
		return cycle

	def test_end_date_must_be_after_start_date(self) -> None:
		with self.assertRaises(frappe.ValidationError):
			self.make_cycle("Invalid Cycle", end_date=today())

	def test_end_date_defaults_to_89_days_after_start_date(self) -> None:
		cycle = self.make_cycle("Default End Cycle")

		self.assertEqual(getdate(cycle.end_date), getdate(add_days(cycle.start_date, 89)))

	def test_second_active_cycle_is_refused(self) -> None:
		self.make_cycle("First Active Cycle", status="Active")

		with self.assertRaises(frappe.ValidationError):
			self.make_cycle("Second Active Cycle", status="Active")
