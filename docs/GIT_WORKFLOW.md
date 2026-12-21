# Git and team contributions

## Repository
Remote: `https://github.com/uakcuber/SITEPROOF.git`, branch `main`.

## Working agreement
- Every member commits under their **own** name and e-mail (`git config user.name`, `git config user.email`). Shared or generic accounts hide who did what.
- `main` always passes the test suite. Work happens on `feature/<area>` branches (for example `feature/ledger`, `feature/pdf-report`, `feature/ui`, `feature/tests`, `feature/docs`), reviewed by a teammate in a pull request before merge.
- Commit messages: imperative and specific ("Add magic-byte check for uploads"), one purpose per commit.
- Before a commit: `python -B -m pytest -q`.

## Commit history at the time of writing
| Commit | Author | Message |
|---|---|---|
| `bdd865b` | SiteProof Team (team@example.com) | Initial SiteProof system: services, ledger, UI, tests and docs |
| `d14a13f` | uakcuber | Keep damaged photos from breaking PDF reports |
| `8b268ad` | uakcuber | Notify reviewers about new photos |

The first commit was made under a shared placeholder identity, so it cannot be attributed to a person. Later commits are individual. Documentation added after these commits (this folder's SRS, design, test report, findings, known issues) is not yet committed.

## Contribution record
The entries below are examples from the main-branch commit history through 20 December 2026; areas are not exclusive.

| Member | Contributions (examples) | Example commits | Evidence (files) |
|---|---|---|---|
| Ulvi Acar Kalyoncu (`uakcuber`) | Package organization and README | `a3efef0`, `b34a4a8` | `siteproof/`, `README.md` |
| Samet Abdussamed İbiş (`sametibis2003`) | README, dependencies and change templates | `0447188`, `fc0f1a2`, `c191f3d`, `77ad6f5` | `README.md`, `requirements.txt`, `siteproof/templates/change.html`, `change_new.html` |
| Yahya Tekgül (`Yahya-th`) | README, ignore rules and templates | `29ec6fc`, `3e646b5`, `7b4fcf3`, `3fec8bf` | `README.md`, `.gitignore`, `siteproof/templates/changes.html`, `dashboard.html`, `evidence_new.html` |
| Ömer Can Ulus (`omercanulus`) | Unit and integration tests | `a7296d1`, `fe1ad49` | `tests/test_unit.py`, `tests/test_integration.py` |

## Suggested split of the remaining work (not yet done)
| Area | Files |
|---|---|
| Fix KI-1/KI-2 (full-row hashing, anchored head) | `ledger.py`, `services.py`, `tests/` |
| Fix KI-3 (decision under lock) and add a concurrency test | `services.py`, `tests/` |
| Real interviews and field notes | `docs/INDUSTRY_FINDINGS.md` section E, `docs/SRS.md` |
| Tests for dashboard, PDF branches, decide errors | `tests/` |
