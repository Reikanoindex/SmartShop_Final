# SmartShop SDLC Selection and Timeline

Prepared by: Reika Ng
Documentation date: 4 December 2026

## Selected approach

The work followed an iterative and incremental approach, aligned with
Agile principles. Features were implemented, tested and improved in
small steps.

This description reflects the development evidence retrospectively.
Formal Scrum ceremonies, sprint planning and a complete development
team are not claimed.

## Why this approach fits

AI responses can vary and need repeated evaluation. Small iterations
allow prompt changes, validation improvements and regression tests
without rebuilding the entire application.

The approach also supports checking React, Django, MySQL and external
AI integration separately before testing them together.

## Alternatives considered

| Approach | Suitability |
|---|---|
| Waterfall | Provides clear phases, but a single pass would make repeated AI-output and usability adjustments harder to accommodate. |
| Iterative and incremental | Selected because features can be built, evaluated and improved in manageable steps. |
| Formal Scrum | Could help a larger team, but its full roles and ceremonies were not used in this individual project. |

## Application of SDLC phases

| Phase | Application | Status |
|---|---|---|
| Requirements | Used the brief to identify recommendations, search, assistant, descriptions, review summaries, testing and deployment evidence. | Reviewed; provider substitution needs trainer confirmation. |
| Design | Separated React components, Django APIs, AI services and database models. | Implemented in the prototype; design documentation is being assembled. |
| Implementation | Built shopping features, admin support and AI integration. | Implemented for local demonstration. |
| Testing | Used automated tests, manual workflows, CI and short catalogue/AI load tests. | Evidence collected; independent peer review remains pending. |
| Deployment | Containerised React, Django and MySQL with persistent database storage. | Demonstrated locally; staging and production are not demonstrated. |
| Maintenance | Improved checkout visibility, fixed assistant stock filtering and added regression coverage. | Ongoing; production security work remains open. |

## Recorded milestone timeline

Dates below are Git author dates. They show recorded milestones,
not exact task start dates, durations or the complete development history.

| Date | Milestone | Commit evidence | Status |
|---|---|---|---|
| 2 Dec 2026 | Initial recorded React frontend, Django APIs and automated tests | e9ff0fc | Committed |
| 2 Dec 2026 | Continuous integration for Django and React checks | d6502ab | Implemented |
| 2 Dec 2026 | Backend Docker image and build exclusions | 9dcd093 | Implemented |
| 3 Dec 2026 | Docker Compose frontend, backend and MySQL setup | 81f276e | Locally demonstrated |
| 3 Dec 2026 | README and startup instructions | 16f69ef | Documented |
| 3 Dec 2026 | Checkout link changed into a prominent button | ad293e7 | Manually retested |
| 3 Dec 2026 | Assistant product cards filter current stock | cc8b076 | Implemented |
| 3 Dec 2026 | Regression test for stock changes during an AI request | b534a42 | Test passed |
| 3 Dec 2026 | Stock regression test included in CI | 0f1dae3 | CI passed |
| 3 Dec 2026 | Dated product views, browsing comparisons and nine tests | 311c5f5 | Local tests and CI passed |
| 4 Dec 2026 | Security review and deployment gaps | 5ec69e7 | Documented; gaps remain open |
| 4 Dec 2026 | AI integration feasibility and capacity limitations | b5cfbf8 | Documented |

Implementation before the first commit is not separately dated here.
No project start date or assessment deadline is inferred from Git history.

## Examples of iteration

### Checkout visibility

The checkout action was initially a text link. It was styled as a
prominent teal button. Manual retesting showed the same two products
and S$64.00 total on checkout.

This was a usability improvement. The drafted sample feedback is not
presented as an independently completed peer review.

### Assistant stock validation

Code review identified that the assistant prompt requested in-stock
products, but returned product cards needed a database stock check.
The service was updated and a mocked regression test confirmed that
a product becoming unavailable during the AI request was excluded.

### Browsing evidence

The description service initially excluded trends. Dated view events
and a seven-day comparison were added. The interface reports
insufficient history instead of inventing a trend.

Nine tests cover date boundaries, minimum history, duplicate event
handling and endpoint protections.

## Remaining milestones

| Milestone | Status |
|---|---|
| Framework and tool selection rationale | Pending documentation |
| Final test and debugging evidence summary | Pending assembly |
| Independent peer feedback | Pending |
| Trainer acceptance of Groq substitution and browsing-trend interpretation | Not confirmed |
| Final report and presentation | In preparation |
| Production security and deployment | Future work; not claimed complete |

Submission dates must be checked against the course schedule.
