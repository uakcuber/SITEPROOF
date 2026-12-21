# Git and team contributions

## Repository
Remote: `https://github.com/uakcuber/SITEPROOF.git`, branch `main`.

## Working agreement
- Every member commits under their **own** name and e-mail (`git config user.name`, `git config user.email`). Shared or generic accounts hide who did what.
- `main` always passes the test suite. Work happens on `feature/<area>` branches (for example `feature/ledger`, `feature/pdf-report`, `feature/ui`, `feature/tests`, `feature/docs`), reviewed by a teammate in a pull request before merge.
- Commit messages: imperative and specific ("Add magic-byte check for uploads"), one purpose per commit.
- Before a commit: `python -B -m pytest -q`.

## Contribution record

The table lists examples from the main branch. Each commit identifies the contributor and the files they changed.

| Member | GitHub | Contributions | Example commits |
|---|---|---|---|
| Ulvi Acar Kalyoncu | [uakcuber](https://github.com/uakcuber) | Organized the Python package and added repositories and access checks. | [a3efef0](https://github.com/uakcuber/SITEPROOF/commit/a3efef0), [6c013c6](https://github.com/uakcuber/SITEPROOF/commit/6c013c6), [10b9dcd](https://github.com/uakcuber/SITEPROOF/commit/10b9dcd) |
| Abdüssamed İbiş | [sametibis2003](https://github.com/sametibis2003) | Added workflow states, dependency declarations and change order forms. | [4b9f6c3](https://github.com/uakcuber/SITEPROOF/commit/4b9f6c3), [c191f3d](https://github.com/uakcuber/SITEPROOF/commit/c191f3d), [77ad6f5](https://github.com/uakcuber/SITEPROOF/commit/77ad6f5) |
| Yahya Tekgül | [Yahya-th](https://github.com/Yahya-th) | Added the event history, notifications and dashboard templates. | [ed9252c](https://github.com/uakcuber/SITEPROOF/commit/ed9252c), [8410356](https://github.com/uakcuber/SITEPROOF/commit/8410356), [7b4fcf3](https://github.com/uakcuber/SITEPROOF/commit/7b4fcf3) |
| Ömer Can Ulus | [omercanulus](https://github.com/omercanulus) | Added the history and login pages and the unit and integration tests. | [ef7a1a2](https://github.com/uakcuber/SITEPROOF/commit/ef7a1a2), [6fc0de7](https://github.com/uakcuber/SITEPROOF/commit/6fc0de7), [a7296d1](https://github.com/uakcuber/SITEPROOF/commit/a7296d1), [fe1ad49](https://github.com/uakcuber/SITEPROOF/commit/fe1ad49) |

## Follow-up work
| Area | Files |
|---|---|
| Fix KI-1/KI-2 (full-row hashing, anchored head) | `ledger.py`, `services.py`, `tests/` |
| Fix KI-3 (decision under lock) and add a concurrency test | `services.py`, `tests/` |
| Validate approval and location requirements | `docs/INDUSTRY_FINDINGS.md` section E, `docs/SRS.md` |
| Tests for dashboard, PDF branches, decide errors | `tests/` |
