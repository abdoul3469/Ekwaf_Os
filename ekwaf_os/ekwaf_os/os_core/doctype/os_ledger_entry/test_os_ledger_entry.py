import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import today


class TestOSLedgerEntry(IntegrationTestCase):
	def make_entry(self, title: str, **values) -> frappe.Document:
		data = {
			"doctype": "OS Ledger Entry",
			"entry_type": "Income",
			"posting_date": today(),
			"axis": "Trade",
			"currency": "XOF",
			"amount": 100,
			"exchange_rate": 1,
			"description": title,
		}
		data.update(values)
		return frappe.get_doc(data).insert(ignore_permissions=True)

	def test_currency_and_fx_rules(self) -> None:
		xof_entry = self.make_entry("XOF Entry", exchange_rate=2)
		self.assertEqual(xof_entry.exchange_rate, 1)
		self.assertEqual(xof_entry.amount_xof, 100)

		with self.assertRaises(frappe.ValidationError):
			self.make_entry("Invalid EUR Entry", currency="EUR", exchange_rate=1)

		with self.assertRaises(frappe.ValidationError):
			self.make_entry("Zero Amount Entry", amount=0)

		with self.assertRaises(frappe.ValidationError):
			self.make_entry("Zero Exchange Rate Entry", exchange_rate=0)

		eur_entry = self.make_entry("EUR Entry", currency="EUR", amount=100.4, exchange_rate=655.957)
		self.assertEqual(eur_entry.amount_xof, 65858)

	def test_transfer_handling(self) -> None:
		transfer = self.make_entry(
			"Transfer Entry",
			entry_type="Transfer",
			axis="Trade",
			from_axis="Trade",
			to_axis="Tenga",
		)
		self.assertEqual(transfer.axis, "Financials")
		self.assertEqual(transfer.amount_xof, 100)
		self.assertIsNone(transfer.deal)

		with self.assertRaises(frappe.ValidationError):
			self.make_entry(
				"Invalid Transfer",
				entry_type="Transfer",
				from_axis="Trade",
				to_axis="Trade",
			)

		with self.assertRaises(frappe.ValidationError):
			self.make_entry(
				"Missing Transfer Axis",
				entry_type="Transfer",
				from_axis="Trade",
				to_axis=None,
			)

	def test_income_and_expense_clear_transfer_axes(self) -> None:
		income = self.make_entry(
			"Income Entry",
			entry_type="Income",
			from_axis="Trade",
			to_axis="Tenga",
		)
		expense = self.make_entry(
			"Expense Entry",
			entry_type="Expense",
			from_axis="Trade",
			to_axis="Tenga",
		)

		self.assertIsNone(income.from_axis)
		self.assertIsNone(income.to_axis)
		self.assertIsNone(expense.from_axis)
		self.assertIsNone(expense.to_axis)

	def test_deal_axis_must_match_entry_axis(self) -> None:
		contact = frappe.get_doc(
			{
				"doctype": "OS Contact",
				"full_name": "Ledger Deal Contact",
				"axis_roles": [{"axis": "Tenga", "role": "Customer"}],
			}
		).insert(ignore_permissions=True)
		deal = frappe.get_doc(
			{
				"doctype": "OS Deal",
				"title": "Tenga Ledger Deal",
				"axis": "Tenga",
				"contact": contact.name,
			}
		).insert(ignore_permissions=True)

		with self.assertRaises(frappe.ValidationError):
			self.make_entry("Mismatched Deal Entry", axis="Trade", deal=deal.name)

	def test_submit_cancel_and_amend(self) -> None:
		entry = self.make_entry("Submitted Entry")
		entry.submit()
		self.assertEqual(entry.docstatus, 1)

		entry.cancel()
		self.assertEqual(entry.docstatus, 2)

		amended = frappe.copy_doc(entry)
		amended.docstatus = 0
		amended.amended_from = entry.name
		amended.insert(ignore_permissions=True)
		self.assertEqual(amended.amended_from, entry.name)

	def test_non_system_manager_cannot_read_ledger_entry(self) -> None:
		entry = self.make_entry("Restricted Entry")
		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": "ledger-no-system-manager@example.com",
				"first_name": "Ledger Restricted",
				"send_welcome_email": 0,
			}
		).insert(ignore_permissions=True)

		try:
			frappe.set_user(user.name)
			with self.assertRaises(frappe.PermissionError):
				frappe.get_doc("OS Ledger Entry", entry.name).check_permission("read")
		finally:
			frappe.set_user("Administrator")
