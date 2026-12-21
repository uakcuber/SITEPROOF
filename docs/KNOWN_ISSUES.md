# Known issues and limits

The table lists observed defects, their effects and proposed fixes.

## Integrity and correctness
| ID | Issue | How to reproduce | Impact | Proposed fix |
|---|---|---|---|---|
| KI-1 | **Some stored fields are outside the hash.** The `evidence.submitted` event payload holds only the photo hash, targets and taken-at time. The evidence `note`, `latitude`, `longitude`, `filename`, and a change order's `description` are not in any payload. | Upload evidence; `DROP TRIGGER evidence_no_update`; `UPDATE evidence SET note='FORGED', latitude=10`; call `ledger.verify()`. Result: `(True, None)`. | A person with raw database access can change the note or position of a photo without the integrity check failing. The photo itself is still protected by its SHA-256. | Put every stored field (or a hash of the whole row) into the event payload; make `verify()` also recompute row hashes for evidence, decisions and change orders. |
| KI-2 | **Tail truncation is not detected.** The chain proves entries are linked, not that the newest one is still present. | Drop `events_no_delete`; delete the entry with the highest `seq`; call `verify()`. Result: `(True, None)`. | Most recent actions can disappear unnoticed. | Publish or e-mail the latest `seq` and hash on a schedule to all parties; compare in `verify()`. |
| KI-3 | **Stale decision accepted.** `ChangeService.decide` reads the status and chooses the state before it takes the write lock (`BEGIN IMMEDIATE`) and does not re-check inside the transaction. | Two consultants submit "approve" for the same SUBMITTED change at the same moment (reproduced by replaying a stale read): the second is accepted and two consultant decisions and two events exist for one stage. | Duplicate decision rows; extra notifications; the order of events stays valid but a stage is recorded twice. | Move the `get` and `state_for` calls inside `go()` (after `begin`), or add a unique rule on (change, stage). |
| KI-4 | **Orphan file on rollback.** The photo file is written before the commit. If a later step fails, the database rolls back but the file stays. | Force an exception after `write_bytes` (for example in a subscriber). | Unreferenced files in `instance/uploads/`; no data exposure (names are random). | Write to a temporary name and rename after commit, or delete in the exception path. |
| KI-5 | **Photo time has no time zone.** `taken_at` is a local time typed by the user and compared with the server's local clock; event times are UTC. | Enter a time from another zone. | Ordering between "taken" and "uploaded" times can look off by hours; the 5-minute future check depends on the server zone. | Store an offset with the time, or require UTC. |

## Security and operations
| ID | Issue | Impact | Proposed fix |
|---|---|---|---|
| KI-6 | No login throttling or lockout | Passwords can be guessed by repetition | Delay or lock after N failures per account and IP |
| KI-7 | No password change or reset; demo passwords are public in the README | Demo accounts must not exist in a real deployment | First-run user creation, forced change, admin screen (FR14, FR15) |
| KI-8 | Default `SECRET_KEY` if `SITEPROOF_SECRET` is not set | Sessions can be forged by anyone who knows the default | Refuse to start without a secret outside testing |
| KI-9 | No `Secure` cookie flag, no HSTS/CSP headers | Needed once served over HTTPS | Set in production config; add headers |
| KI-10 | No user management screen | New staff require a command-line step | Admin role or script with documented procedure |
| KI-11 | Notifications are in-app only | A reviewer who does not log in does not know | E-mail subscriber on the existing event bus |
| KI-12 | Dashboard and history load all events | Slow for very large projects | Pagination |
| KI-13 | Requirements are unpinned (`>=`) | A future library release could change behaviour | Pin tested versions (Flask 3.1.3, Werkzeug 3.1.9, ReportLab 5.x, Pillow 13, pytest 9) |
| KI-14 | Built-in Flask server is the documented way to run | Not for production | gunicorn/waitress behind HTTPS |
| KI-15 | Some Turkish letters appeared as boxes in the exported PDF | Names and notes can be hard to read | Embed a font with Turkish glyphs and test the exported text |

## Scope limits (by design for v1)
One project; no offline capture; no EXIF reading; no multi-file upload; no photo annotations; no drawings or BoQ; no digital signatures; no data retention or deletion process (a project decision, see SRS R6).
