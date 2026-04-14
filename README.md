# Partnership CRM

A lightweight CRM for tracking leads and MRR across two businesses —
**Submattic** and **Superbroker** — shared between Brennon Vance and
James Exarchou.

## What it tracks

- **Leads** with first name, last name, organization, monthly amount,
  status (prospect / customer / lost), follow-up date, and notes.
- **Submattic MRR** = sum of monthly payments from paying customers.
- **Superbroker MRR** = sum of *commissions* from paying customers
  (monthly payment × commission %, typically 1–5%).
- **Per-partner breakdown** on the dashboard so each of you can see
  exactly what you and your partner are bringing in.
- **Shared follow-ups** so unsold prospects don't slip through.

## Running it

Requires Python 3.11+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5000.

## Default accounts

On first run two users are created. Sign in and change the passwords
immediately from the **Account** page.

| Username  | Display name    | Password  |
|-----------|-----------------|-----------|
| `brennon` | Brennon Vance   | `changeme`|
| `james`   | James Exarchou  | `changeme`|

## Data

SQLite database lives at `instance/crm.db` (auto-created, gitignored).

## Production notes

- Set a real `SECRET_KEY` environment variable before deploying.
- Run behind a real WSGI server (e.g. `gunicorn app:app`) rather than
  Flask's dev server.
- Back up `instance/crm.db` regularly — it's your whole CRM.
