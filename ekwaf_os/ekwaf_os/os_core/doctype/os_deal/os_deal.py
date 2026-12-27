import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class OSDeal(Document):
	def validate(self) -> None:
		if flt(self.amount) < 0:
			frappe.throw(_("Amount cannot be negative"))
