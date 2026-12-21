# Software Requirements Specification: SiteProof v1.0

Project: SiteProof, construction evidence and change records (Software Engineering course project)
Status of this document: matches the implemented system (git `main`). Every requirement has a status, so nothing here claims more than the code does.

## 1. Introduction

### 1.1 Problem
On a construction project, the proof of what happened on site and the decisions about changes end up in different places: photos on personal phones, approvals in chat threads, cost agreements in email. A photo on its own does not say which activity it belongs to, exactly when it was taken, or whether anyone agreed to the change it shows. When a disagreement comes up months later, someone has to rebuild the sequence from several people's message archives.

### 1.2 Purpose of the system
SiteProof is one shared record for one project. Photos are uploaded with their time, place and a written note and are tied to a **work item** or a **change order**. Change orders go through a fixed two-step approval. Every action is stored under the responsible person's name in a chronological history that is protected against quiet alteration. A PDF report turns that record into something a project review can read.

### 1.3 Scope
In scope (v1): one project, three roles (contractor, consultant, owner), responsive web UI, photo evidence, change orders with two-stage approval, in-app notifications, tamper-evident history, PDF report.

Out of scope for v1 (agreed, not forgotten): several projects at once, user administration screens, drawings and BoQ/pricing, RFIs and submittals, offline capture, e-mail/SMS push, native mobile app, digital signatures with a certificate authority.

### 1.4 Definitions
| Term | Meaning in this system |
|---|---|
| Work item | A unit of site work with a short unique code, e.g. `FND-01` Foundation slab pour. |
| Evidence | One photo with its taken-at time, optional GPS position, a note, the uploader, and a SHA-256 fingerprint of the file. |
| Change order | A proposed change to the work, with reason and cost impact. Moves through the statuses in section 5. |
| Decision | One approval or rejection of a change order by a named user in a named role. |
| Event / history | The append-only, hash-chained list of everything that happened. |
| Seal | The first 8 characters of an event's hash, shown in the report. |

### 1.5 References
`docs/INDUSTRY_FINDINGS.md` (stakeholder analysis and desk research), `docs/DESIGN.md`, `docs/TEST_REPORT.md`, `docs/KNOWN_ISSUES.md`.

## 2. Stakeholders and their needs
Full reasoning and sources are in `INDUSTRY_FINDINGS.md`. The needs below are what the requirements in section 4 were derived from. They come from desk research and domain knowledge, not from interviews yet (see that document for the interview plan).

| Stakeholder | Typical person | What they need from the system | Main concern |
|---|---|---|---|
| Contractor | Site engineer or foreman, phone, gloves, weak signal | Log proof of site conditions in under a minute; get a change approved without chasing people | Being paid for extra work; being blamed for something that was approved verbally |
| Consultant | Project engineer / site supervisor for the design team | See the photo that goes with the exact issue; record a technical opinion with their name on it | Approving something they did not properly see; liability for the opinion |
| Owner | Owner's representative or project manager | Clear cost impact and a trail of who agreed; no need to be on site | Unplanned cost; decisions he cannot reconstruct later |
| Project reviewer / auditor (indirect) | Claims consultant, lawyer, lender | A readable record with order and authorship that is hard to dispute | Records that could have been edited afterwards |
| Course assessors (project context) | Lecturers | Complete SDLC evidence, working system, honest limits | Unverifiable claims |

## 3. Use cases
Actors: Contractor (C), Consultant (K), Owner (O). Diagram: `docs/diagrams/usecase.png`.

| ID | Use case | Actors | Pre-condition | Main flow | Alternative / error flows |
|---|---|---|---|---|---|
| UC1 | Log in | C K O | Account exists | Enter e-mail and password; system starts a session and shows the dashboard. | Wrong credentials: generic message, no hint which part was wrong. Not logged in: any page redirects to login. |
| UC2 | Create work item | C | Logged in as contractor | Enter code, title, optional description; item appears in the list and is written to the history. | Code already used: message, form kept. Code or title too short/long: message. Consultant or owner: 403. |
| UC3 | Upload photo evidence | C K | Work item exists, or change order is still open | Pick or take a photo; confirm time (prefilled with now); optional GPS (button fills it from the phone); write what it shows; choose work item or change order; save. System stores file under a random name, records SHA-256, appends history, notifies the right people. | Not JPG/PNG, empty, over 8 MB, wrong content, unreadable image: rejected, nothing saved. Note under 5 characters. Time in the future (more than 5 min). Only one of latitude/longitude. No target chosen. Change order already decided: rejected. Owner: 403. |
| UC4 | Propose change order | C | Logged in as contractor | Enter title, reason, cost impact, optional work item; status becomes SUBMITTED; consultants notified. | Invalid or negative cost, short description: message, form kept. |
| UC5 | Review change (stage 1) | K | Change is SUBMITTED | Open change, read description and photos, approve (optional comment) or reject (comment required). Approve: status CONSULTANT_APPROVED; owners and the proposer notified. | Reject without reason: message. Another role, or change in another status: refused. |
| UC6 | Decide change (final) | O | Change is CONSULTANT_APPROVED | Approve or reject (reason required). Status becomes APPROVED or REJECTED and the change is locked; proposer and consultants notified. | Owner cannot act while the change is still SUBMITTED. Decided change: refused. |
| UC7 | Read notifications | C K O | Logged in | Open the list; unread count in the header; all marked read once opened. | None. |
| UC8 | View history and integrity check | C K O | Logged in | Open history (newest first); system re-computes the hash chain and shows passed, or the first entry that fails. | Chain broken: warning with the entry number on dashboard and history. |
| UC9 | Download PDF report | C K O | Logged in | System builds the report: integrity result, work items with photos, change orders with decisions, full chronology. | Photo file missing or changed: the report says so in place of the picture and still opens. |

## 4. Functional requirements
Priority uses MoSCoW. Status: **Done** = implemented and tested; **Partial** = implemented with a stated limit; **Future** = not in v1.

| ID | Requirement | Priority | Status | Acceptance check |
|---|---|---|---|---|
| FR1 | A user logs in with e-mail and password. Each user has exactly one role: contractor, consultant or owner. | Must | Done | Wrong password is refused with a neutral message; protected pages redirect to login. |
| FR2 | Only a contractor creates work items. Each has a unique code (2-20 chars, stored upper-case), a title (3-120) and an optional description. | Must | Done | Duplicate code, `t-01` vs `T-01`, is refused. |
| FR3 | Contractor and consultant can upload a JPG or PNG with a taken-at time, optional latitude/longitude, and a note of 5-1000 characters, linked to a work item or to an open change order. | Must | Done | See UC3 error flows; after any rejection the evidence table is unchanged. |
| FR3a | The file is checked by extension, by its first bytes, by size (max 8 MB) and by actually decoding the pixels. The stored name is random. | Must | Done | A text file renamed `x.png` and a truncated PNG are both refused. |
| FR3b | The server stores its own upload time next to the user-entered taken-at time. | Should | Done | Both appear in the evidence listing and the PDF. |
| FR4 | A contractor proposes a change order: title, description (10-2000), cost impact (0 to 1,000,000,000), optional work item. | Must | Done | Non-numeric or out-of-range cost refused. |
| FR5 | A change order is first reviewed by a consultant, then decided by the owner. Either can reject; a rejection needs a written reason of at least 5 characters. | Must | Done | Owner cannot decide a SUBMITTED change; contractor cannot decide any. |
| FR5a | APPROVED and REJECTED are final. No further decision, no further photos. | Must | Done | Attempt returns a clear refusal; database trigger also refuses an UPDATE. |
| FR6 | The party who must act is notified when action is needed, and the others involved when a decision is made. In-app notification list with unread counter. | Must | Partial | In-app only. No e-mail or SMS (Future, see R5). |
| FR6a | Photo notifications go to the people with a stake: new work item photo notifies consultants; a consultant's inspection photo notifies the work item's creator; a photo on a change notifies the current reviewer and the proposer. The uploader is never notified of their own upload. | Should | Done | Three unit tests, one per case. |
| FR7 | Every create, upload, submit and decide action appends one event with user, role (via user), type, time and a summary of the content. History is shown newest first with a plain-language description. | Must | Done | Each service test checks the last event type. |
| FR8 | Evidence, decisions and history entries cannot be edited or deleted through the application or by plain SQL (database triggers). Decided change orders are locked. Change orders cannot be deleted. | Must | Done | Direct `UPDATE`/`DELETE` raise `IntegrityError`. |
| FR9 | The system can verify that the history has not been altered and shows the first entry that does not match. | Must | Partial | Detects edits and removal of any entry that has a successor, for the fields covered by the hash. Does not detect removal of the newest entries or changes to fields outside the hash. See KNOWN_ISSUES KI-1, KI-2. |
| FR10 | A PDF report with: integrity result, work items with their photos and fingerprint check, change orders with decisions, and the full chronology with seals. | Must | Done | Response starts with `%PDF`; damaged stored photo does not break the report. |
| FR11 | Pages work on a phone screen; the upload field requests the rear camera where supported. | Should | Partial | Layout is a single responsive stylesheet; `capture="environment"` on the file field. Real-device test is listed as not done. |
| FR12 | All roles can view every record of the project. | Must | Done | Role matrix, section 6. |
| FR13 | Data entry errors are explained in plain words and the typed values are kept. | Should | Done | Integration test checks the note text survives a rejected upload. |
| FR14 | User accounts are created by an administrator. | Must | Partial | Done by command (`manage.py init` seeds three demo users). No admin screen (Future, R4). |
| FR15 | Reset password, change password, lock after repeated failures. | Could | Future | Not implemented. See R3. |
| FR16 | E-mail or SMS notification. | Could | Future | Observer design allows adding a subscriber without touching services. |
| FR17 | Read time and position from the photo's EXIF data. | Could | Future | Currently entered by the user; server upload time is kept so a mismatch is visible. |

## 5. Business rules
| ID | Rule |
|---|---|
| BR1 | Status flow: SUBMITTED, then consultant approves, then CONSULTANT_APPROVED, then owner approves, then APPROVED. A rejection at either step gives REJECTED. |
| BR2 | The consultant's approval is a precondition for the owner's decision; the owner cannot skip it. |
| BR3 | Nobody changes the past. A mistake in a photo or note is corrected by adding new evidence that refers to it, never by editing. |
| BR4 | A decision belongs to the person who made it: user, role and time are stored with it. |
| BR5 | A photo needs a target (work item or open change order) and a note saying what it shows. A photo with no target is rejected. |
| BR6 | A photo cannot be taken in the future. A 5 minute tolerance covers phone clock differences. |
| BR7 | A "photo evidence is approved" step does not exist: evidence is sealed from the moment it is uploaded. What is approved or rejected is the **change order** the evidence supports (see assumption A3). |

## 6. Roles and rights
| Action | Contractor | Consultant | Owner |
|---|---|---|---|
| View all records, history, PDF | yes | yes | yes |
| Create work item | yes | no | no |
| Upload photo evidence | yes | yes (inspections) | no |
| Propose change order | yes | no | no |
| Stage 1 review | no | yes | no |
| Final decision | no | no | yes |

Rights are held in one table (`security.PERMISSIONS`) and are checked both in the route and inside the service, so a new route cannot forget them.

## 7. Non-functional requirements
| ID | Category | Requirement | Verification |
|---|---|---|---|
| NFR1 | Security | Passwords stored only as salted hashes (Werkzeug `generate_password_hash`); CSRF token on every POST; parameterised SQL only; output auto-escaped; session cookie HttpOnly and SameSite=Lax; server-side role check on every protected route. | `test_csrf_enforced`, `test_xss_is_escaped`, role tests |
| NFR2 | Integrity | Hash-chained history; database triggers; SHA-256 of every photo stored and re-checked when the PDF is built. | Unit tests on triggers and chain |
| NFR3 | Data validation | All input validated on the server (type, range, length, content). Client attributes are only a convenience. | 11 parametrised validation cases + others |
| NFR4 | Reliability | One user action is one transaction: record, history entry and notifications are saved together or not at all. The decision status is read before the write lock (KI-3). Writes use (`BEGIN IMMEDIATE`). | Selected upload tests check for partial records |
| NFR5 | Usability | Core task (upload evidence) fits on one screen, form is prefilled with the current time; plain-language errors; no training needed for a first upload. | Not yet measured with real users |
| NFR6 | Responsiveness | Usable from 360 px width up. | Visual check only |
| NFR7 | Maintainability | Layers: routes, services, repositories. Business rules testable without HTTP. Line coverage 96%. | `TEST_REPORT.md` |
| NFR8 | Portability | Runs on Windows, macOS, Linux with Python 3.10+; no external services. | Developed on Windows 11 / Python 3.12; test run also on Linux / Python 3.13 |
| NFR9 | Performance | Target: pages under 1 s for a project of a few hundred events and a few hundred photos on a normal laptop. | Not measured. History and dashboard read all events, so very large projects would need paging. |
| NFR10 | Data protection | Photos can show people. Access is limited to logged-in project members. Retention and deletion policy must be decided by the project owner (see R6). | Process, not code |

## 8. Constraints, assumptions and dependencies
- C1: Python, Flask, SQLite, ReportLab, Pillow, pytest (see `requirements.txt`). No JavaScript framework.
- C2: Single server process, local disk for photos.
- A1: Everyone on the project has an account created for them; there is no self-registration.
- A2: Time of the photo is trusted from the user, because EXIF is easy to edit as well. The system stores the upload time so a large gap is visible.
- A3: In the brief, "approved evidence" is read as "evidence that supports an approved decision". Evidence is therefore sealed on upload and a decision seals the change order.
- A4: Users see all project records. Hiding a record from a party would be a different product (needs a decision from the project, not the software).
- A5: One server clock is the reference for event times (UTC). Photo time is local time as entered.
- A6: The project name is a configuration value (`PROJECT_NAME`), because v1 serves one project.

## 9. Risks that shaped the requirements
| ID | Risk | Response |
|---|---|---|
| R1 | Users skip the system because it is slower than WhatsApp | One-screen upload, prefilled time, mobile camera hint, GPS by one button |
| R2 | Weak signal on site | GPS optional; offline capture left as Future work and said so |
| R3 | Shared or weak passwords | Hashing now; policy, reset and lockout are Future work |
| R4 | No way to add users from the UI | Admin screen is Future work; seed command documented |
| R5 | Nobody sees the notification | In-app only today; e-mail is the first planned subscriber |
| R6 | Personal data in photos | Access limited to project members; retention to be agreed with the owner; legal review needed before real use (Turkish KVKK / GDPR-type rules apply to identifiable people) |
| R7 | Someone with database access rewrites the history | Triggers and hash chain raise the cost; external anchoring of the latest hash is the recommended production step |

## 10. Traceability: requirement to code to tests
| Requirement | Code | Tests (file::name) |
|---|---|---|
| FR1, FR12 | `web.py` (login, `need()`), `security.py` | integration::login_required_and_bad_password, role_boundaries_over_http; unit::only_contractor_creates_items_and_changes |
| FR2 | `WorkItemService.create` | unit::duplicate_item_code, only_contractor...; integration::xss_is_escaped |
| FR3, FR3a, FR3b | `EvidenceService.submit`, `photos.py` | unit::evidence_saved_with_fingerprint_and_history, evidence_validation (11), future_photo_rejected, owner_cannot_submit_evidence; integration::truncated_photo_is_not_saved, bad_input_shows_friendly_message |
| FR4 | `ChangeService.submit` | unit::change_validation; integration::full_story_end_to_end |
| FR5, FR5a | `states.py`, `ChangeService.decide` | unit::state_* (3), owner_cannot_skip_consultant, rejection_needs_reason, decided_change_is_locked |
| FR6, FR6a | `events.py` | unit::full_approval_flow_notifies_people, work_item_photo_notifies_consultant, inspection_photo_notifies_contractor, change_photo_follows_current_reviewer; integration::full_story_end_to_end |
| FR7 | `ledger.append`, `describe.py` | unit::evidence_saved_with_fingerprint_and_history; integration::full_story_end_to_end |
| FR8 | `schema.sql` triggers | unit::evidence_and_decisions_cannot_be_edited_or_deleted, decided_change_is_locked |
| FR9 | `ledger.verify` | unit::chain_detects_tampering |
| FR10 | `report.py` | integration::full_story_end_to_end, report_still_opens_if_a_stored_photo_is_damaged |
| FR11, FR13 | `templates/`, `static/style.css` | integration::bad_input_shows_friendly_message_and_keeps_form (responsive layout: manual check only) |
| NFR1 | `web.py`, `security.py` | integration::csrf_enforced, xss_is_escaped |
| NFR4 | `db.begin`, `services._unit` | selected validation tests check for partial records |

FR14-FR17 and the "Partial" limits have no test because the behaviour does not exist yet; they are listed in `KNOWN_ISSUES.md`.
