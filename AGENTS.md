# Ekwaf OS — AI Coding Rules

- **Stack:** Frappe Framework v16 (Standalone — NO ERPNext). Bench path: `/home/frappe/frappe-bench`.
- **Site & Dev Login:** `ekwaf.localhost` (`Administrator` / `admin`). `developer_mode` is ON.
- **App & Modules:** Custom app `ekwaf_os` with 6 modules: `os_core`, `trade`, `tigiya`, `tenga`, `financials`, `personal`.
- **Architecture Spine:** `os_core` holds shared DocTypes (`OS Axis`, `OS Cycle`, `OS Contact`, `OS Deal`, `OS Task`, `OS Ledger Entry`). Every business record links to `OS Axis`. Never duplicate contact, task, or ledger tables.
- **Git & Fixtures:** Export all Workflows, Role Permissions, and Property Setters via `bench --site ekwaf.localhost export-fixtures` so 100% of schema state stays in Git.
- **Verification:** After any DocType or schema change, always run `bench --site ekwaf.localhost migrate`.
