import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import today


class OSTask(Document):
	def validate(self) -> None:
		self.validate_goal_axis()
		self.validate_triage()
		self.update_completed_on()

	def validate_goal_axis(self) -> None:
		if not self.goal:
			return

		goal_axis = frappe.db.get_value("OS Goal", self.goal, "axis")
		if goal_axis and goal_axis != self.axis:
			frappe.throw(_("Goal axis must match task axis"))

	def validate_triage(self) -> None:
		if self.triage == "Park":
			self.status = "Parked"
		elif self.triage == "Delegate" and not self.assigned_to:
			frappe.throw(_("Assigned To is required for delegated tasks"))

	def update_completed_on(self) -> None:
		self.completed_on = today() if self.status == "Done" else None
