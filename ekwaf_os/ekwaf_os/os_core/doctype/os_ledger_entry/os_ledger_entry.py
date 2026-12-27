import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, rounded


class OSLedgerEntry(Document):
	def validate(self) -> None:
		self.validate_amounts()
		self.validate_currency()
		self.validate_entry_type()
		self.validate_deal()

	def before_save(self) -> None:
		self.amount_xof = rounded(flt(self.amount) * flt(self.exchange_rate), 0)

	def validate_amounts(self) -> None:
		if flt(self.amount) <= 0:
			frappe.throw(_("Amount must be greater than zero"))
		if flt(self.exchange_rate) <= 0:
			frappe.throw(_("Exchange Rate must be greater than zero"))

	def validate_currency(self) -> None:
		if self.currency == "XOF":
			self.exchange_rate = 1
		elif flt(self.exchange_rate) == 1:
			frappe.throw(_("Exchange Rate must not equal 1 for a non-XOF currency"))

	def validate_entry_type(self) -> None:
		if self.entry_type == "Transfer":
			if not self.from_axis or not self.to_axis:
				frappe.throw(_("From Axis and To Axis are required for transfers"))
			if self.from_axis == self.to_axis:
				frappe.throw(_("From Axis and To Axis must be different"))
			self.axis = "Financials"
			return

		self.from_axis = None
		self.to_axis = None

	def validate_deal(self) -> None:
		if self.entry_type == "Transfer" or not self.deal:
			return

		deal_axis = frappe.db.get_value("OS Deal", self.deal, "axis")
		if deal_axis and deal_axis != self.axis:
			frappe.throw(_("Deal axis must match ledger entry axis"))
