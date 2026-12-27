# os_core Manifest (Frappe v16, app ekwaf_os)

## How to use
Save as docs/os_core-manifest.md. Do one step per Copilot chat:
Read AGENTS.md and docs/os_core-manifest.md. Implement ONLY Step N, following the Global rules. List the files you changed, then stop.
After each step: run the check, then commit. Do not move on until it passes.
cd /home/frappe/frappe-bench
bench --site ekwaf.localhost migrate

## Global rules
- Module: OS Core. Path: ekwaf_os/ekwaf_os/os_core/doctype/<name>/.
- Standard DocTypes (not Custom), each with <name>.json, <name>.py, __init__.py, and test_<name>.py.
- Permissions: System Manager only, full access on parent DocTypes. Other roles come with later modules.
- Never create a field named owner (reserved by Frappe).
- Do not modify core Contact or ToDo. Do not use ERPNext.
- Put validation in the Python controller, not only in the browser.
- Track Changes on for every parent DocType.
- reqd below means mandatory.

## Step 0: Groundwork
- Confirm OS Core is in modules.txt and ekwaf_os is installed.
- Run bench --site ekwaf.localhost set-config allow_tests true (dev only).
- Add to AGENTS.md: "OS Contact holds axis on its role rows, not on the parent."
Check: bench --site ekwaf.localhost list-apps shows ekwaf_os; migrate is clean.

## Step 1: OS Axis
Naming: field:axis_name
- axis_name: Data, reqd, unique
- is_active: Check, default 1
- description: Small Text
Create records: Trade, Tigiya, Tenga, Financials, Personal. In hooks.py add fixtures = [{"dt": "OS Axis"}], then run:
bench --site ekwaf.localhost export-fixtures --app ekwaf_os
Check: five records exist and the fixture JSON is in Git.

## Step 2: OS Contact + OS Contact Role
OS Contact Role is a child table (istable: 1):
- axis: Link OS Axis, reqd
- role: Select Buyer, Supplier, Seller, Customer, Friend, Family, Staff; reqd
OS Contact, naming series CON-.#####, title field full_name:
- full_name: Data, reqd
- company_name: Data
- phone: Data
- whatsapp: Data
- wechat_id: Data
- email: Data, Options Email
- country: Link Country
- axis_roles: Table OS Contact Role, reqd
- notes: Small Text
Validation: reject duplicate (axis, role) rows.
Check: one contact can be a Trade Supplier and a Tenga Supplier.

## Step 3: OS Cycle
Naming: field:cycle_name
- cycle_name: Data, reqd, unique
- axis: Link OS Axis, reqd, default Personal
- start_date: Date, reqd
- end_date: Date, reqd
- status: Select Planned, Active, Closed; default Planned
Validation: end_date after start_date (fill start + 89 days if empty); only one Active cycle.
Check: a second Active cycle is refused.

## Step 4: OS Goal
Naming series GOAL-.####, title field title
- title: Data, reqd
- axis: Link OS Axis, reqd
- status: Select Open, Achieved, Dropped; default Open
- target_date: Date
- description: Text Editor
Check: create one Tenga goal.

## Step 5: OS Task
Naming series TASK-.#####, title field title
- title: Data, reqd
- axis: Link OS Axis, reqd
- task_type: Select Planned, Inbound; reqd, default Inbound
- status: Select Open, In Progress, Done, Parked, Cancelled; default Open
- triage: Select blank, Do Today, Delegate, Park
- assigned_to: Link User
- due_date: Date
- cycle: Link OS Cycle
- goal: Link OS Goal
- contact: Link OS Contact
- completed_on: Date, read only
- details: Small Text
Validation: goal axis matches task axis; set completed_on when Done and clear otherwise; triage Park sets status Parked; Delegate requires assigned_to.
Check: a Trade task cannot link to a Tenga goal.

## Step 6: OS Deal
Naming series DEAL-.#####, title field title
- title: Data, reqd
- axis: Link OS Axis, reqd
- contact: Link OS Contact, reqd
- stage: Select New, Qualified, Quoted, Won, Lost; default New
- amount: Currency, options currency
- currency: Link Currency, default XOF
- expected_close: Date
- notes: Small Text
Validation: amount cannot be negative.
Check: filtering by axis shows only that axis's deals.

## Step 7: OS Ledger Entry
Submittable (include amended_from). Naming series LED-.YYYY.-.#####
- entry_type: Select Income, Expense, Transfer; reqd
- posting_date: Date, reqd, default Today
- axis: Link OS Axis, reqd
- from_axis: Link OS Axis, shown and mandatory for Transfer
- to_axis: Link OS Axis, shown and mandatory for Transfer
- currency: Link Currency, reqd, default XOF
- amount: Currency, options currency, reqd
- exchange_rate: Float, XOF per 1 unit, precision 6, reqd, default 1
- amount_xof: Currency, read only
- contact: Link OS Contact
- deal: Link OS Deal
- description: Small Text, reqd
Validation: amount and exchange_rate > 0; XOF forces exchange_rate = 1 (other currencies not 1); amount_xof rounded to whole francs; Transfer has from_axis != to_axis and axis = Financials; Income/Expense clear from_axis and to_axis; linked deal matches axis (not Transfer).
Check: submit a Trade to Tenga transfer; not counted as income or expense; submitted entry can only be cancelled and amended.

## Step 8: Workspace
Create a public OS Core workspace, limited to System Manager, with shortcuts to Axis, Contact, Cycle, Goal, Task (filtered to open Inbound), Deal and Ledger Entry.
Check: appears after migrate and its files are in Git.

## Step 9: Tests
Write IntegrationTestCase tests for every validation above, plus: non-System Manager cannot read OS Ledger Entry.
Run: bench --site ekwaf.localhost run-tests --app ekwaf_os
Check: all pass.

## Step 10: Release readiness
- Fresh test site, install ekwaf_os, confirm five axes load.
- Resolve ekwaf_os/ subfolder layout for apps.json, build custom frappe_docker image, test on throwaway site.
- Back up production and test restore.
- Deploy image, run install-app ekwaf_os once, then migrate.
Check: list-apps on production shows frappe and ekwaf_os.
