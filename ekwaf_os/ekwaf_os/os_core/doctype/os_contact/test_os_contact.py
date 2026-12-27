import frappe
from frappe.tests import IntegrationTestCase


class TestOSContact(IntegrationTestCase):
	def test_duplicate_axis_role_is_rejected(self) -> None:
		contact = frappe.get_doc(
			{
				"doctype": "OS Contact",
				"full_name": "Duplicate Role Contact",
				"axis_roles": [
					{"axis": "Trade", "role": "Supplier"},
					{"axis": "Trade", "role": "Supplier"},
				],
			}
		)

		with self.assertRaises(frappe.ValidationError):
			contact.insert(ignore_permissions=True)

	def test_same_role_on_different_axes_is_allowed(self) -> None:
		contact = frappe.get_doc(
			{
				"doctype": "OS Contact",
				"full_name": "Multi Axis Contact",
				"axis_roles": [
					{"axis": "Trade", "role": "Supplier"},
					{"axis": "Tenga", "role": "Supplier"},
				],
			}
		).insert(ignore_permissions=True)

		self.assertEqual(len(contact.axis_roles), 2)
