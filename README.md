# SiteProof: construction evidence and change records

SiteProof keeps site photos, change orders and approval decisions in one shared record, so nobody has to dig through chat threads to work out *what was documented, who agreed, and when*. One project, three roles (contractor, consultant, owner). Photos are linked to work items or change orders; changes go through a two-step approval; every action is stored under a named user in a tamper-evident history; a PDF report collects it for review.

**Stack:** Python 3.10+, Flask, SQLite, ReportLab (PDF), Pillow (image check), pytest. Plain HTML/CSS pages, no JavaScript framework.

## 1. Installation
Requirements: Python 3.10 or newer and `pip`. No database server needed.

```bash
git clone https://github.com/uakcuber/SITEPROOF.git && cd SITEPROOF
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py init              # creates instance/siteproof.db, three demo users, two demo work items
python manage.py run               # open http://127.0.0.1:5000
```
`init` refuses to run if the database exists; delete the `instance/` folder to start over.
Demo logins (password `SiteProof#2026`, **demo only**):

| Role | E-mail |
|---|---|
| Contractor (Sam Okafor) | `contractor@siteproof.test` |
| Consultant (Dana Reyes) | `consultant@siteproof.test` |
| Owner (Omar Haddad) | `owner@siteproof.test` |

## 2. Configuration
| Setting | Where | Default | Notes |
|---|---|---|---|
| `SITEPROOF_SECRET` | environment variable | `dev-only-change-me` | Signs sessions. **Set a long random value for anything beyond a demo.** PowerShell: `$env:SITEPROOF_SECRET="..."`; bash: `export SITEPROOF_SECRET=...` |
| `PROJECT_NAME` | `siteproof/__init__.py` | Riverside Clinic Extension | Shown in header and PDF |
| `DATABASE` | `create_app(config)` | `instance/siteproof.db` | SQLite file |
| `UPLOAD_DIR` | `create_app(config)` | `instance/uploads` | Photos, stored under random names |
| `MAX_CONTENT_LENGTH` | `siteproof/__init__.py` | 9 MB | Request limit; photos are limited to 8 MB |

Back up `instance/` as a whole (database and photos belong together). The built-in server is for demos; see `docs/KNOWN_ISSUES.md` for production notes.

## 3. User guide
**Everyone:** log in; the dashboard shows what waits for you, whether the history check passed, and the latest activity. The header has Work items, Changes, History, Notifications (with unread count) and the PDF report.

**Contractor**
1. *Work items* > fill code (e.g. `PLB-02`), title, optional description > Create.
2. *Add a site photo*: choose the photo (on a phone the camera opens), check the time (prefilled), press *Use my current location* if you have signal, write what the photo shows, pick the work item **or** change order, Save.
3. *Propose a change*: title, reason, cost impact, optional work item. The consultant is notified. Add photos to it from its page.
4. Watch the status on the change page: *Waiting for consultant* > *Waiting for owner* > *Approved* or *Rejected*.

**Consultant:** open the notification, read the change and its photos, then *Approve* or *Reject*. A rejection needs a reason. You can also upload inspection photos to work items.

**Owner:** after the consultant approves, the change is waiting for you. Approve or reject (reason required for rejection). Your decision locks the change.

**Rules to know:** nothing can be edited or deleted after saving. A wrong photo or note is corrected by adding a new photo with a note that refers to it. A decided change takes no more photos.
