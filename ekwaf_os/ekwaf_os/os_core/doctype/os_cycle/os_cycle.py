import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, getdate


class OSCycle(Document):
	def validate(self) -> None:
		if not self.end_date:
			self.end_date = add_days(self.start_date, 89)

		if getdate(self.end_date) <= getdate(self.start_date):
			frappe.throw(_("End Date must be after Start Date"))

		self.validate_single_active_cycle()

	def validate_single_active_cycle(self) -> None:
		if self.status != "Active":
			return

		filters = {"status": "Active"}
		if not self.is_new():
			filters["name"] = ["!=", self.name]

		if frappe.db.exists("OS Cycle", filters):
			frappe.throw(_("Only one OS Cycle can be Active"))
