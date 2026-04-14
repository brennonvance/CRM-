# Partnership CRM

A simple CRM for tracking leads and MRR across **Submattic** and
**Superbroker**, shared between Brennon Vance and James Exarchou.

**Two ways to use this:**

1. **[Just try it out](#-easiest-way-to-see-it-running-no-installs-runs-in-your-browser)** — no installs, runs in your browser via a free GitHub Codespace. Data only lasts while the Codespace is open.
2. **[Deploy it permanently to a real URL](#-deploy-to-a-permanent-url-your-real-crm)** — e.g. `partnership-crm.onrender.com` or a custom domain like `crm.submattic.com`. This is what you want for your actual business.

---

## 🚀 Easiest way to see it running (no installs, runs in your browser)

You don't need Python, git, or a terminal on your computer. GitHub gives
you a free "Codespace" that runs everything in the browser for you.

### Step 1 — Open a Codespace

1. Go to the repo on GitHub: **github.com/brennonvance/CRM-**
2. Make sure the branch dropdown (top-left) is set to
   `claude/crm-business-dashboard-LTfez`
3. Click the green **`< > Code`** button
4. Click the **Codespaces** tab (next to "Local")
5. Click **Create codespace on claude/crm-business-dashboard-LTfez**

Wait about 60–90 seconds. A VS Code editor will appear in your browser
tab. That's your whole development machine, running in the cloud — free,
up to 60 hours/month.

### Step 2 — Start the CRM

At the bottom of the Codespace window you'll see a **Terminal** panel
(if you don't, press **Ctrl + \`** — that's the backtick key next to
the `1` key — or click **Terminal → New Terminal** in the top menu).

In the terminal, type this and press Enter:

```
./start.sh
```

You'll see some text scroll past ending in something like:

```
 * Running on http://127.0.0.1:5000
```

### Step 3 — Open the CRM in your browser

A small popup will appear in the bottom-right of the Codespace window
saying **"Your application running on port 5000 is available."** Click
**Open in Browser**.

(If you miss the popup: click the **Ports** tab at the bottom of the
Codespace, find port 5000, and click the little globe icon 🌐 next to
it.)

A new browser tab opens with the CRM login screen. Sign in with:

- **Username:** `brennon`
- **Password:** `changeme`

That's it. You're looking at your CRM.

### Step 4 — Stopping it

- **To stop the server:** Go back to the Codespace tab, click in the
  terminal, and press **Ctrl + C**.
- **To close the Codespace entirely:** Go to
  github.com/codespaces, find yours in the list, and click **⋯ → Stop**.
  (Codespaces stop automatically after 30 minutes of inactivity, so you
  don't have to worry about wasting your free hours.)
- **To come back later:** Go to github.com/codespaces and click your
  existing Codespace. It remembers your data.

---

## What to click once you're in

Sign in as `brennon` / `changeme`. Here's a 2-minute tour that shows
off every feature:

1. **Click "+ New Lead"** in the top-right of the nav bar.
2. Pick **Submattic** as the company. Fill in a fake name
   (e.g. "Alice Smith"), an organization ("Acme"), monthly amount `500`,
   set status to **Customer (paying)**. Click **Add lead**.
3. Click **+ New Lead** again. Pick **Superbroker** — notice a new
   **Commission %** field appears. Monthly amount `10000`, commission
   `3`, status **Customer**. Click **Add lead**.
4. Click **Dashboard** in the top nav. You should see:
   - **Combined MRR: $800.00**
   - **Submattic MRR: $500.00** (the full monthly payment)
   - **Superbroker MRR: $300.00** (only the 3% commission on the $10k,
     not the full $10k — this is how Superbroker works)
5. Click **+ New Lead** one more time. Pick either company, status
   **Prospect (follow up)**, set a follow-up date. Save.
6. Click **Follow-ups** in the nav — you'll see the prospect listed.
   Overdue ones show in red.
7. Click **Account** in the top-right to change your password from
   `changeme` to something real.
8. Click **Logout**, then sign in as `james` / `changeme` to see the
   partner's view (James sees everything Brennon entered — it's a
   shared CRM).

---

## What it tracks

- **Leads** with first/last name, organization, monthly amount,
  status (prospect / customer / lost), follow-up date, and notes.
- **Submattic MRR** = sum of monthly payments from paying customers.
- **Superbroker MRR** = sum of commissions from paying customers
  (monthly payment × commission %, typically 1–5%).
- **Per-partner dashboard** so each of you sees exactly what you and
  your partner are bringing in.
- **Shared follow-ups** so unsold prospects don't slip through.
- **Each lead belongs to exactly one company.** You pick Submattic or
  Superbroker when you create the lead, and it can't switch later.

---

## Default accounts

Created automatically on first run. **Change both passwords from the
Account page after your first login.**

| Username  | Display name    | Password   |
|-----------|-----------------|------------|
| `brennon` | Brennon Vance   | `changeme` |
| `james`   | James Exarchou  | `changeme` |

---

## Running it on your own computer (optional, for later)

If you ever want to run it locally instead of in a Codespace, you'll
need Python 3.11+ installed. Then from a terminal in the repo folder:

```bash
./start.sh
```

That's the same script Codespaces uses — it installs dependencies on
first run and then starts the server.

Or the manual version:

```bash
pip install -r requirements.txt
python app.py
```

Then open **http://localhost:5000**.

---

## Where your data lives

Your leads are stored in a file called `instance/crm.db`. It's created
automatically the first time the app runs. If you ever want to start
completely fresh, delete that file and re-run `./start.sh` — a brand
new empty database will be created.

> **Heads up:** Codespaces are temporary. The data you enter there is
> fine for playing around, but for your real business use the
> permanent deploy below.

---

## 🌐 Deploy to a permanent URL (your real CRM)

This gives you a live website like `partnership-crm.onrender.com` that
you and James can access from any device, any time, with your real
business data safely stored.

### Recommended: Render.com (~$8/month)

Why Render: it auto-detects the `render.yaml` file in this repo and
builds everything for you with almost no configuration. Your SQLite
database sits on a persistent disk so your data survives restarts
and redeploys.

**Cost breakdown:**
- Starter web service: **$7/month** (always-on, doesn't sleep)
- 1 GB persistent disk: **$0.25/month** (1 GB fits *millions* of leads)
- **Total: ~$7.25/month**

You need the paid plan because Render's free plan (a) spins down after
15 minutes of inactivity, and (b) does not support persistent disks,
which means your SQLite database would get wiped on every restart.
For a real business CRM you need persistence.

#### Step-by-step

1. **Create a Render account** at [render.com](https://render.com) —
   sign in with your GitHub so Render can see your repos.
2. **Add your payment method** under Account → Billing (you won't be
   charged until you actually create a paid service).
3. In the Render dashboard, click **New +** (top-right) →
   **Blueprint**.
4. Click **Connect a repository**, find **CRM-**, and click **Connect**.
5. Render will find the `render.yaml` file in this repo and show you
   a preview: one web service named `partnership-crm` + one disk.
6. **Pick the branch** `claude/crm-business-dashboard-LTfez` (or
   whatever branch you've merged this into — probably `main` by then).
7. Click **Apply**. Render will start building. Watch the logs — after
   2–3 minutes you'll see `Your service is live 🎉`.
8. At the top of the service page you'll see a URL like
   `https://partnership-crm.onrender.com`. Click it. Sign in with
   `brennon` / `changeme`. **Change the passwords immediately** from
   the Account page.

That's it. Bookmark the URL. Share it with James. Your CRM is live.

#### Hooking up a custom domain (optional)

If you own a domain (e.g. `submattic.com`) and want the CRM at
`crm.submattic.com`:

1. On the Render service page, click **Settings** → **Custom Domains**
   → **Add Custom Domain**.
2. Type `crm.submattic.com` (or whatever subdomain you want).
3. Render gives you a DNS record to add (typically a CNAME pointing
   to `<your-service>.onrender.com`).
4. Go to your domain registrar (GoDaddy, Namecheap, Cloudflare, etc.)
   and add that DNS record. Wait 5–30 minutes for DNS to propagate.
5. Render automatically provisions a free SSL certificate, so
   `https://crm.submattic.com` just works.

#### Auto-deploys when you change the code

Render watches your GitHub branch. Every time new code is pushed, it
rebuilds and redeploys automatically. Your data on the persistent disk
is *not* touched by redeploys — only the app code is replaced.

### Alternatives (if Render isn't your thing)

| Option | Cost | Difficulty | Notes |
|---|---|---|---|
| **Render** (above) | ~$7.25/mo | Easiest | `render.yaml` is already in the repo. |
| **Railway** | $5/mo minimum | Easy | Also GitHub-connected, similar UX. |
| **Fly.io** | Free tier available | Medium | Has a generous free allowance with persistent volumes, but requires installing their CLI. |
| **PythonAnywhere** | Free tier | Medium | Free `username.pythonanywhere.com` URL, no custom domain on free plan. Web-based setup but slightly fiddly. |
| **Your own VPS** (DigitalOcean, Hetzner, etc.) | $4–6/mo | Hard | Most control, most work. Not recommended unless you already run servers. |

If you want me to set up one of the alternatives instead, just say
which one and I'll walk you through it.

### Backing up your data

Your whole CRM lives in one file: `instance/crm.db` on the Render
persistent disk. To back it up on Render:

1. Render dashboard → your service → **Shell** tab
2. Run: `cp instance/crm.db /tmp/crm-backup-$(date +%F).db`
3. Then from the Shell, download the file via the Files browser or
   `base64 < /tmp/crm-backup-*.db` and copy-paste the output.

Or simpler: once a month, sign in to the CRM as yourself, export
customer data however you need it, and keep a copy in your own
records.

---

## Troubleshooting

- **`./start.sh: Permission denied`** — type `chmod +x start.sh` once
  and try again.
- **"Port 5000 already in use"** — something else is using that port.
  Stop the old server with Ctrl+C first.
- **Can't log in** — the default password is `changeme`. If you
  already changed it and forgot, in the terminal type
  `rm -rf instance` and then `./start.sh` again. This wipes the
  database and starts fresh.
- **Dashboard numbers look off** — remember: a Superbroker $10k/mo
  lead at 3% commission contributes **$300** to MRR, not $10,000.
  That's the whole point of the commission model.
