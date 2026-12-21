# AI use in SiteProof

We asked for short Python examples to check five specific parts of SiteProof. The screenshots show the questions and responses. We compared the examples with the code and ran the unit and integration tests. All 38 tests passed.

The dates follow the team log. Screenshots 4 and 5 show Codex with GPT-6.3 Astra. The log lists Sonnet 3.5 for the other three exchanges, but their screenshots do not display a model name.

| Date | Topic | Prompt and response | Comparison with the project |
|---|---|---|---|
| 2026-12-17 | [Photo timestamps](../siteproof/services.py) | [Screenshot 1](screenshots/1.png) | The example allows five minutes of clock drift. The upload service uses local time and does not store a time zone. |
| 2026-12-18 | [Approval order](../siteproof/states.py) | [Screenshot 4](screenshots/4.png) | The State example checks the reviewer role. SiteProof also prevents a second decision on a closed order. |
| 2026-12-19 | [Flask forms](../siteproof/web.py) | [Screenshot 2](screenshots/2.png) | The example handles a form submission. SiteProof checks the form token centrally and delegates validation to a service. |
| 2026-12-20 | [Event history](../siteproof/ledger.py) | [Screenshot 5](screenshots/5.png) | The example uses a simplified hash. SiteProof also includes the actor, event type, record and timestamp. |
| 2026-12-21 | [Permission test](../tests/test_unit.py) | [Screenshot 3](screenshots/3.png) | The pytest example expects PermissionDenied. Our test checks that neither the owner nor the contractor can skip the consultant. |

## Limitations and review

A snippet can omit checks or assume different field names. For example, the sample hash would give a different result on our records. We used the project’s own event format for verification.

We also used Codex to review the application in Chrome, prepare presentation materials and edit the project documentation.
