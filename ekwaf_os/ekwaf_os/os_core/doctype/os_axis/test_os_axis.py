import frappe
from frappe.tests import IntegrationTestCase


class TestOSAxis(IntegrationTestCase):
	def test_fixture_axes_exist(self) -> None:
		for axis_name in ("Trade", "Tigiya", "Tenga", "Financials", "Personal"):
			self.assertTrue(frappe.db.exists("OS Axis", axis_name))

	def test_axis_name_is_unique(self) -> None:
		axis = frappe.get_doc(
			{
				"doctype": "OS Axis",
				"axis_name": "Trade",
				"is_active": 1,
			}
		)

		with self.assertRaises(frappe.DuplicateEntryError):
			axis.insert(ignore_permissions=True)
