from frappe import _
import frappe
from frappe.model.document import Document


class OSContact(Document):
	def validate(self) -> None:
		seen_roles: set[tuple[str, str]] = set()

		for row in self.axis_roles:
			key = (row.axis, row.role)
			if key in seen_roles:
				frappe.throw(_("Duplicate role {0} for axis {1}").format(row.role, row.axis))
			seen_roles.add(key)
