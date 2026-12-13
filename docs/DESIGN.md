# Design document: SiteProof

Diagram sources are in `docs/diagrams/` (`.mmd` Mermaid, `.dot` Graphviz) next to the rendered PNGs shown below.

## 1. Architecture
A layered monolith in one Flask process. Each layer only talks to the one below it.

| Layer | Files | Responsibility |
|---|---|---|
| Presentation | `web.py`, `templates/`, `static/style.css` | Parse request, check session, CSRF and role, call a service, render or redirect. No business rules. |
| Application / domain | `services.py`, `states.py`, `events.py`, `security.py` | Validation, permission checks, workflow rules, unit of work, notifications. No SQL. |
| Integrity | `ledger.py` | Append to and verify the hash-chained history. |
| Persistence | `repositories.py`, `schema.sql`, `db.py` | All SQL; schema constraints and triggers. |
| Output | `report.py`, `describe.py`, `photos.py` | PDF building, event wording, image decoding. |

![Architecture](diagrams/architecture.png)

### Why this shape
- **Server-rendered HTML, no JavaScript framework.** Site staff use cheap phones on weak connections; plain pages load fast and work with the phone's own camera field. The one script (time prefill and "use my location") is optional.
- **SQLite.** One project, one server, no installation. Schema and triggers are plain SQL and move to PostgreSQL with small changes.
- **Rules in the database as well as in code.** A bug or a new route in the application should not be able to edit evidence. The triggers are the last line.
- **Flask + plain `sqlite3`, no ORM.** The schema is small, and explicit SQL keeps the tamper rules visible.

## 2. Use cases
![Use-case diagram](diagrams/usecase.png)
The textual use cases (main and alternative flows) are in SRS section 3.

## 3. Data model
![Entity relationship diagram](diagrams/er.png)

Domain classes and their associations:

![Domain class diagram](diagrams/class_domain.png)

Key constraints (all in `schema.sql`):
- `evidence` has `CHECK(work_item_id IS NOT NULL OR change_id IS NOT NULL)`: a photo always belongs somewhere.
- `events.prev_hash` and `events.hash` are `UNIQUE`: two entries cannot continue from the same point.
- `users.role` has a `CHECK` limiting it to the three roles; `decisions.decision` to approved/rejected.
- Foreign keys are switched on for every connection (`PRAGMA foreign_keys=ON`).
- Eight triggers: no UPDATE or DELETE on `events`, `evidence`, `decisions`; no DELETE on `change_orders`; no UPDATE on a change order whose status is APPROVED or REJECTED.

## 4. Behaviour

### 4.1 Change order life cycle (State pattern)
![State diagram](diagrams/state.png)

### 4.2 Sequence: consultant decides on a change
![Sequence: decide](diagrams/seq_decide.png)

### 4.3 Sequence: uploading photo evidence
![Sequence: evidence](diagrams/seq_evidence.png)

### 4.4 Routes
| Route | Method | Needs | Purpose |
|---|---|---|---|
| `/login` | GET, POST | none | Sign in |
| `/logout` | POST | login | Sign out |
| `/` | GET | view | Dashboard: what waits for me, integrity banner, latest activity |
| `/items`, `/items/<id>` | GET, POST (create) | view / workitem.create | Work items and their photos and changes |
| `/evidence/new` | GET, POST | evidence.submit | Upload photo |
| `/photos/<id>` | GET | view | Serve a stored photo |
| `/changes`, `/changes/<id>` | GET | view | List and detail |
| `/changes/new` | GET, POST | change.submit | Propose change |
| `/changes/<id>/decide` | POST | view, then the permission of the current reviewer | Approve or reject |
| `/history` | GET | view | Full history and chain check |
| `/notifications` | GET | view | List and mark read |
| `/report.pdf` | GET | view | PDF report |

Every POST is rejected with 400 unless it carries the session's CSRF token. Roles are checked in `need()` for the route and again inside the service.

## 5. Design patterns
Class diagram of the pattern structure (classes in yellow are the pattern roles):

![Design class diagram](diagrams/class_design.png)

| Pattern | Where | Problem it solves | What it buys us |
|---|---|---|---|
| **State** | `states.py` (`State`, `Submitted`, `ConsultantApproved`, `Approved`, `Rejected`); used by `ChangeService.decide` and `EvidenceService.submit` | Who may act on a change order, and what happens next, depends on its status. Without it the rules would be nested `if status == ...` tests repeated in routes, services and notifications. | The services ask the state object, never test statuses themselves. A third approval stage (say, an owner's legal reviewer) is a new subclass plus one line in the table. The same object answers "who is the current reviewer?" for notifications. |
| **Observer** | `events.py` (`EventBus`, `on_evidence`, `on_submitted`, `on_stage_one`, `on_final`) | A decision must trigger notifications, but the service that records a decision should not know who is interested. | E-mail or SMS can be added as one more subscriber without editing a service. Subscribers run inside the caller's transaction, so a notification is never sent for an action that rolled back. |
| **Repository** | `repositories.py` (`Repo` base and one class per aggregate) | SQL scattered through services makes rules hard to read and to test. | Services read like the domain. All queries can be reviewed in one file. |
| **Unit of Work** (lightweight) | `services._unit()` and `db.begin()` | The record, its history entry and its notifications must commit together. | Atomic user actions; failed actions leave nothing behind. |
| **Service layer / facade** | `WorkItemService`, `EvidenceService`, `ChangeService` | The web layer should call one method per user intention. | Each public method is one use case. |
| **Table-driven permissions** | `security.PERMISSIONS` | Role rights spread over `if role ==` checks go stale. | The whole rights model fits on one screen and is easy to review with a stakeholder. |

## 6. OOP and SOLID: honest assessment
| Principle | Where it holds | Where it is weaker |
|---|---|---|
| **S**ingle responsibility | Routes only translate HTTP; repositories only run SQL; `ledger.py` only seals and checks; `report.py` only draws. | `EvidenceService.submit` validates, stores a file, writes the record, appends history and publishes in one method (about 40 lines). Readable, but a good next refactor is to split validation into its own function or class. |
| **O**pen/closed | New workflow stage = new `State` subclass. New notification channel = new subscriber. New role right = one line in the table. | Adding a *role* also touches the notification code and the dashboard map in `web.py`. |
| **L**iskov | Every `State` subclass can be used where `State` is expected; `decide()` has one contract (returns the next status or raises `InvalidTransition`). Every repository can be used as a `Repo`. | States are instantiated once and shared, so they must stay stateless.. |
| **I**nterface segregation | One small repository per aggregate; services receive only the repositories they need. | `from .repositories import *` in `services.py` and `web.py` hides which repositories each module uses. |
| **D**ependency inversion | Services call the bus and repositories rather than SQL or notification details. Services take `db` and `upload_dir` as constructor arguments, so tests give them a temporary database. | `events.bus` is a module-level singleton imported directly, so it cannot be swapped per test. Abstract base classes for repositories were not introduced; with one database that would be ceremony. |

Other OOP points: encapsulation of rules inside state objects, inheritance in `State` and `Repo`, polymorphism in `state.decide()`, composition (services hold their repositories), custom exception types (`ValidationError`, `PermissionDenied`, `InvalidTransition`) separating "user can fix this" from "not allowed".

## 7. Integrity design

### What is stored
`hash = SHA256([prev_hash, seq, actor_id, type, entity, entity_id, payload_json, created_at])`, where `prev_hash` is the previous entry's hash (64 zeros for the first). Every create, upload, submit and decide action appends one entry in the same transaction as the record itself. The payload of an evidence entry includes the photo's SHA-256, so the photo file and the history are cross-linked; the PDF re-hashes each file and prints "file matches" or "FILE DOES NOT MATCH RECORD".

### What it protects against
| Threat | Protection | Result |
|---|---|---|
| A user edits or deletes evidence or a decision through the app | No route exists; service refuses; trigger refuses | Blocked |
| A developer's bug issues an UPDATE or DELETE | Triggers abort the statement | Blocked |
| Someone with database access edits an old history entry | Its hash no longer matches, and every later entry's `prev_hash` link breaks | **Detected**, at the first bad entry |
| Someone deletes a middle entry | The next entry's `prev_hash` no longer matches | Detected |
| Someone replaces a photo file on disk | SHA-256 mismatch in the PDF | Detected |
| Two users add entries at once | `BEGIN IMMEDIATE` plus `UNIQUE(prev_hash)` | Second waits or fails cleanly |

### What it does not protect against (stated in KNOWN_ISSUES)
- **KI-1:** The hash covers the event payload, which does not contain every stored field. An evidence **note, latitude/longitude, filename** and a change order's **description** are outside the hash. Someone who drops the trigger can edit those without the chain noticing. (Reproduced; see `KNOWN_ISSUES.md`.)
- **KI-2:** Deleting the **newest** entries leaves a valid shorter chain.
- Someone with full database and server access can rebuild the whole chain. The standard answer is to publish the latest hash outside the system on a schedule (for example e-mailed to all three parties each evening); then any rewrite must also match what each party holds.

Triggers and the chain raise the cost of silent alteration and make it visible; they are not a substitute for access control on the server and database.

## 8. Security design
| Area | Measure |
|---|---|
| Authentication | Salted password hashes; session reset on login; logout is a POST with CSRF. Login messages do not say which half was wrong. |
| Authorisation | Permission table; checked in route and in service; 403 page for denials. |
| CSRF | Per-session random token, compared in constant time, required on every POST. |
| Injection | Parameterised SQL everywhere; Jinja auto-escaping; PDF text passed through `escape`. |
| Uploads | Extension allow-list, magic bytes, 8 MB check (Flask limit 9 MB), full image decode, random stored name, files outside `static/`, served only through a login-protected route. |
| Sessions | HttpOnly, SameSite=Lax. `Secure` flag must be added behind HTTPS (deployment note). |
| Secrets | `SITEPROOF_SECRET` from environment; the built-in default is for development only. |
| Errors | Friendly 400/403/404/413 pages; no stack traces shown (debug off). |
| Not covered | Login throttling, password rules and reset, security headers (CSP, HSTS), audit of failed logins. Listed in KNOWN_ISSUES. |

## 9. Design decisions and alternatives
| Decision | Alternative considered | Why this one |
|---|---|---|
| Two fixed approval steps | Configurable workflow engine | The brief names three roles with defined rights; a fixed flow is testable and understandable. The State pattern keeps the door open. |
| Evidence immutable on upload | "Approve evidence" step | Approval of evidence is not a decision anyone makes on site; what needs a decision is the change (assumption A3). |
| Hash chain in the same database | Separate ledger service or blockchain | Same transaction as the record, no extra infrastructure, and the weaknesses are explicit. |
| Notifications inside the transaction | Background queue | Simpler and consistent; a queue is needed once e-mail is added. |
| Photo time entered by user | Read EXIF | EXIF is editable too and often stripped by chat apps and phones; server upload time is stored beside it. |
| Contractor-only creation of work items and changes | Anyone can propose | Matches the brief's separation of responsibilities. |
| Local disk for photos | Object storage | One server for v1; the storage code is one call site. |

## 10. Deployment and configuration
Single process. Configuration keys: `SITEPROOF_SECRET` (environment variable), `DATABASE`, `UPLOAD_DIR`, `MAX_CONTENT_LENGTH`, `PROJECT_NAME` (in `create_app`). The built-in Flask server is for demos; production should use a WSGI server behind HTTPS, back up `instance/` (database and uploads together), and move the secret out of source.
