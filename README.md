# InvoiceFlow

InvoiceFlow is an offline mock accounts-payable portal for studying how UI changes affect UI-based RPA workflows. It uses Flask, Jinja templates, SQLite, and plain HTML, CSS, and JavaScript.

> This is a research/demo application, not production software. Its seeded passwords are stored as mock credentials, and its default Flask secret key is for local development only.

## Requirements

- Python 3.11 or newer
- Dependencies listed in `requirements.txt`

The application does not need an internet connection after its Python dependencies are installed. It does not use a JavaScript or CSS framework, CDN, or build step.

## Setup and run

From PowerShell:

```powershell
cd "C:\Users\anama\Documents\VScode Projects\InvoiceMockApp"
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m app.seed --reset
python run.py
```

If PowerShell prevents virtual-environment activation, invoke its Python executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.seed --reset
.\.venv\Scripts\python.exe run.py
```

Open [http://127.0.0.1:5000/login](http://127.0.0.1:5000/login). Stop the development server with **Ctrl+C**.

`python -m app.seed --reset` recreates `data/invoiceflow.db` and replaces any data currently in that database with the deterministic seed data.

## Demo accounts

There is no sign-up page. Use one of the accounts created by the seed command:

| Username | Password | Role |
|---|---|---|
| `ap.clerk` | `Clerk#2026` | Clerk |
| `ap.manager` | `Manager#2026` | Manager |

## Main workflow and pages

After signing in, the portal supports:

1. **Dashboard** (`/dashboard`) — welcome message and invoice status counts.
2. **Vendors** (`/vendors`) — search by vendor name or ID and browse paginated results.
3. **Invoices** (`/invoices`) — browse invoices, filter by status, and start a new invoice.
4. **New invoice** (`/invoices/new`) — choose an active vendor and enter invoice details and line items. The form uses a review/confirm modal and submits through `/api/invoices`.
5. **Invoice detail** (`/invoices/<id>`) — view invoice information, its confirmation ID, and line items.
6. **Logout** (`/logout`) — clear the current session.

All pages other than login and logout require a session. Invalid login credentials are shown on the login page.

## Seed data

The seed command creates:

- 2 demo users
- 20 fictional vendors (17 active, 3 blocked)
- 50 invoices with deterministic statuses, confirmation IDs, and line items

The invoice seed uses `random.Random(42)` so generated line-item values are repeatable. The database is stored at `data/invoiceflow.db`; the database and `logs/` directory are ignored by Git.

## Mutation-stage configuration

Mutation definitions are kept in `app/mutations/catalog.py`; stage membership is configured in `app/mutations/stages.json`. Stage 0 is the baseline. Stage 1 renames the invoice-number field, replaces its `.field-input` class, and delays the successful submission dialog. Stage 2 renames the invoice-date field and replaces the original four-field grid with separate identity and scheduling sections. Stage 3 renames the vendor selector and reorganizes the form into primary, sidebar, and review sections. These structural changes break locators that depend on the original ancestry or layout, while leaving field names and form submission intact. Stages 2 and 3 are independent so you can test each change separately.

The active stage is resolved in this order:

1. `mutation_stage` query parameter
2. `mutation_stage` cookie
3. `INVOICEFLOW_STAGE` environment variable
4. Stage 0

For example, open `/login?mutation_stage=1` to activate stage 1. A stage supplied in the query string is saved in a cookie, so it remains active across page navigations and API requests. Use the environment variable when you want a stage active from server startup:

```powershell
$env:INVOICEFLOW_STAGE = "1"
python run.py
```

Invalid or negative stage values fall back to stage 0 and are logged. The stage file supports an `extends` field for inheriting another stage's mutation IDs.

The registry is in `app/ui_registry.py`, and `python -m app.registry_dump` prints its entries. Configured attribute and behavior mutations are applied to matching rendered elements. Each attribute mutation also adds a `mutation-demo` class to the changed element.

## Tests

Run the test suite from the repository root:

```powershell
python -m pytest -q
```

## Project layout

```text
app/
  mutations/       Mutation catalog, stage configuration, and engine
  static/          Offline CSS and vanilla JavaScript
  templates/       Jinja templates for the portal
  db.py            SQLite schema and database queries
  routes.py        Page routes, login flow, and invoice API
  seed.py          Deterministic demo-data generator
  ui_registry.py   Baseline UI element registry
  registry_dump.py Registry inspection command
run.py             Local development server entry point
tests/             Route, mutation, and workflow tests
data/              Local SQLite database (gitignored)
logs/              Local log files (gitignored)
```
