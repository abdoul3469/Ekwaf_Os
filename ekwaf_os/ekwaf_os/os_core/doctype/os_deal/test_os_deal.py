import frappe
from frappe.tests import IntegrationTestCase


class TestOSDeal(IntegrationTestCase):
	def make_contact(self, name: str) -> frappe.Document:
		return frappe.get_doc(
			{
				"doctype": "OS Contact",
				"full_name": name,
				"axis_roles": [{"axis": "Trade", "role": "Customer"}],
			}
		).insert(ignore_permissions=True)

	def make_deal(self, title: str, axis: str, contact: str, amount: float = 100) -> frappe.Document:
		return frappe.get_doc(
			{
				"doctype": "OS Deal",
				"title": title,
				"axis": axis,
				"contact": contact,
				"amount": amount,
				"currency": "XOF",
			}
		).insert(ignore_permissions=True)

	def test_negative_amount_is_rejected(self) -> None:
		contact = self.make_contact("Negative Amount Contact")

		with self.assertRaises(frappe.ValidationError):
			self.make_deal("Negative Amount Deal", "Trade", contact.name, amount=-1)

	def test_deals_can_be_filtered_by_axis(self) -> None:
		contact = self.make_contact("Axis Filter Contact")
		trade_deal = self.make_deal("Trade Deal", "Trade", contact.name)
		tenga_deal = self.make_deal("Tenga Deal", "Tenga", contact.name)

		trade_names = frappe.get_all("OS Deal", filters={"axis": "Trade"}, pluck="name")
		tenga_names = frappe.get_all("OS Deal", filters={"axis": "Tenga"}, pluck="name")

		self.assertIn(trade_deal.name, trade_names)
		self.assertNotIn(tenga_deal.name, trade_names)
		self.assertIn(tenga_deal.name, tenga_names)
