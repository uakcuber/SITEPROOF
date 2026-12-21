| Student ID | Full name |
| --- | --- |
| 240229044 | ULVİ ACAR KALYONCU |
| 240229095 | ABDÜSSAMED İBİŞ |
| 230229065 | YAHYA TEKGÜL |
| 250229106 | ÖMER CAN ULUS |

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
2. *Add a site photo*: choose the photo (some mobile browsers offer the camera), check the time (prefilled), press *Use my current location* if you have signal, write what the photo shows, pick the work item **or** change order, Save.
3. *Propose a change*: title, reason, cost impact, optional work item. The consultant is notified. Add photos to it from its page.
4. Watch the status on the change page: *Waiting for consultant* > *Waiting for owner* > *Approved* or *Rejected*.

**Consultant:** open the notification, read the change and its photos, then *Approve* or *Reject*. A rejection needs a reason. You can also upload inspection photos to work items.

**Owner:** after the consultant approves, the change is waiting for you. Approve or reject (reason required for rejection). Your decision locks the change.

**Rules to know:** nothing can be edited or deleted after saving. A wrong photo or note is corrected by adding a new photo with a note that refers to it. A decided change takes no more photos.

## 4. Who can do what
| | Contractor | Consultant | Owner |
|---|---|---|---|
| View everything, download PDF | yes | yes | yes |
| Create work items, propose changes | yes | no | no |
| Upload photo evidence | yes | yes (inspections) | no |
| First review of a change | no | yes | no |
| Final decision | no | no | yes |

Notifications: a work item photo notifies the consultants; a consultant's inspection photo notifies the work item's creator; a photo on a change notifies the current reviewer and the proposer. The uploader never gets their own notification.

## 5. Demo script for the presentation
1. **Contractor:** create work item, then *Propose a change* ("Reroute riser", cost 800); add a photo to it.
2. **Consultant:** check notification, approve with a comment.
3. **Owner:** approve; try rejecting with an empty comment first to show validation.
4. **Anyone:** *History* shows the sealed chronology and "passed"; open the *PDF report*.
5. **Tamper demo:** `sqlite3 instance/siteproof.db "DELETE FROM events"` is refused by the database. Drop the trigger (`DROP TRIGGER events_no_update`), edit an event's payload, reload *History*: the check fails at that entry. (Note the limits in `docs/KNOWN_ISSUES.md` KI-1 and KI-2.)

## 6a. Screenshots
Taken from a clean run with the demo data (demo story from section 5; the site photo is a generated sample image).

| | |
|---|---|
| ![Login](docs/screenshots/01-login.png) Login | ![Dashboard](docs/screenshots/02-dashboard.png) Contractor dashboard |
| ![Work items](docs/screenshots/03-work-items.png) Work items | ![Evidence form](docs/screenshots/04-evidence-form.png) Add evidence |
| ![Change, contractor](docs/screenshots/05-change-contractor.png) Change waiting for consultant | ![Mobile form](docs/screenshots/06-evidence-form-mobile.png) Phone-width evidence form |
| ![Notifications](docs/screenshots/07-notifications.png) Consultant notifications | ![Consultant view](docs/screenshots/08-change-consultant.png) Consultant decision box |
| ![Validation](docs/screenshots/09-validation-error.png) Rejection needs a reason | ![Owner view](docs/screenshots/10-change-owner.png) Owner's turn, after consultant approval |
| ![Approved](docs/screenshots/11-change-approved.png) Approved and locked | ![History](docs/screenshots/12-history.png) History with integrity check |

PDF report: `docs/screenshots/13-pdf-report.png`.

## 6. Tests
```bash
python -B -m pytest -v
```
38 tests (unit and integration), all passing, 96% line coverage. Details and the list of what is **not** tested: `docs/TEST_REPORT.md`.

## 7. Project layout
```
siteproof/  web.py (routes) -> services.py (rules) -> repositories.py (SQL) -> schema.sql
            states.py (State)  events.py (Observer)  ledger.py (hash chain)  report.py (PDF)
            security.py (role table)  photos.py (image check)  describe.py  seed.py
tests/      test_unit.py  test_integration.py  conftest.py
docs/       SRS.md  INDUSTRY_FINDINGS.md  DESIGN.md  TEST_REPORT.md  KNOWN_ISSUES.md  GIT_WORKFLOW.md  diagrams/
```

## 8. Documentation
| Document | Content |
|---|---|
| `docs/SRS.md` | Requirements, use cases, rules, NFRs, traceability |
| `docs/INDUSTRY_FINDINGS.md` | Desk research, stakeholder needs, interview plan |
| `docs/DESIGN.md` | Architecture, UML (use-case, class, sequence, state, ER), design patterns, SOLID, integrity and security design |
| `docs/TEST_REPORT.md` | Test strategy, all 38 test cases, coverage, defects found |
| `docs/KNOWN_ISSUES.md` | Open issues with reproduction and fixes |
| [Team contributions](docs/GIT_WORKFLOW.md) | Git workflow and example commits |
| [AI use](docs/AI_USE.md) | Five coding questions, screenshots and verification notes |
## 9. Troubleshooting
| Problem | Fix |
|---|---|
| `Database already exists` on init | Delete the `instance/` folder and run `init` again |
| "Your form expired" | Reload the page (the session token changed, e.g. after restarting the server) |
| Upload refused | Only JPG or PNG up to 8 MB that can really be opened as an image |
| "Use my location" does nothing on a phone | Browsers only share location on `localhost` or HTTPS pages |
| PowerShell blocks `Activate.ps1` | `Set-ExecutionPolicy -Scope Process RemoteSigned`, or use `cmd` and `.venv\Scripts\activate.bat` |
| Port 5000 busy | Stop the other program; macOS AirPlay Receiver uses 5000 |

## 10. Known limits (short list)
Single project; no password reset, login throttling or user admin screen; SQLite and local disk; in-app notifications only; photo time and GPS are typed or taken from the browser, not read from EXIF (the server's upload time is stored beside them). Integrity caveats (some fields outside the hash, newest entries can be removed unnoticed, a stale approval can be accepted) are in `docs/KNOWN_ISSUES.md`.


## 11. Team contributions

The table lists examples from the main branch. Each commit identifies the contributor and the files they changed.

| Member | GitHub | Contributions | Example commits |
|---|---|---|---|
| Ulvi Acar Kalyoncu | [uakcuber](https://github.com/uakcuber) | Organized the Python package and added repositories and access checks. | [a3efef0](https://github.com/uakcuber/SITEPROOF/commit/a3efef0), [6c013c6](https://github.com/uakcuber/SITEPROOF/commit/6c013c6), [10b9dcd](https://github.com/uakcuber/SITEPROOF/commit/10b9dcd) |
| Abdüssamed İbiş | [sametibis2003](https://github.com/sametibis2003) | Added workflow states, dependency declarations and change order forms. | [4b9f6c3](https://github.com/uakcuber/SITEPROOF/commit/4b9f6c3), [c191f3d](https://github.com/uakcuber/SITEPROOF/commit/c191f3d), [77ad6f5](https://github.com/uakcuber/SITEPROOF/commit/77ad6f5) |
| Yahya Tekgül | [Yahya-th](https://github.com/Yahya-th) | Added the event history, notifications and dashboard templates. | [ed9252c](https://github.com/uakcuber/SITEPROOF/commit/ed9252c), [8410356](https://github.com/uakcuber/SITEPROOF/commit/8410356), [7b4fcf3](https://github.com/uakcuber/SITEPROOF/commit/7b4fcf3) |
| Ömer Can Ulus | [omercanulus](https://github.com/omercanulus) | Added the history and login pages and the unit and integration tests. | [ef7a1a2](https://github.com/uakcuber/SITEPROOF/commit/ef7a1a2), [6fc0de7](https://github.com/uakcuber/SITEPROOF/commit/6fc0de7), [a7296d1](https://github.com/uakcuber/SITEPROOF/commit/a7296d1), [fe1ad49](https://github.com/uakcuber/SITEPROOF/commit/fe1ad49) |
