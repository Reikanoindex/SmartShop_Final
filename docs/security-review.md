# SmartShop Security Review

Review date: 4 December 2026
Scope: Local Docker demonstration
Code baseline: 311c5f5

This is a limited review of supplied code, configuration and test
evidence. It is not a penetration test, security certification or
confirmation of legal compliance.

## Existing protections

| Area | Implemented protection | Evidence / limitation |
|---|---|---|
| Secrets | Django secret, database passwords and Groq key use environment variables. | .env.docker is ignored by Git. This does not prove that all repository history is free of secrets. |
| Request forgery | Django CSRF middleware and frontend CSRF tokens protect POST requests. | Automated tests check rejection of requests without valid tokens. CSRF is not authentication or rate limiting. |
| Input validation | Assistant questions must be non-empty and no longer than 500 characters. | Validation exists in the API and assistant service. |
| External communication | Groq requests use HTTPS. | Local browser connections use HTTP. Internal database encryption has not been verified. |
| AI response validation | Responses are parsed as JSON and checked for expected types. | Valid structure does not guarantee factual accuracy. |
| Product suggestions | Assistant product IDs must exist in the supplied catalogue, are deduplicated and limited to three. Current stock is checked before returning cards. | A regression test covers a product becoming unavailable during the AI request. Answer text can still be inaccurate. |
| Prompt handling | Prompts tell AI to treat supplied content as data and use catalogue evidence. | Prompt instructions do not prevent every prompt injection. |
| Failure handling | AI services handle HTTP and connection errors and use a 45-second requests timeout. | This timeout is not a guaranteed total request-duration limit. |
| Review transparency | Fictional sample review opinions are labelled. | AI may still paraphrase opinions inaccurately. |
| View tracking | Events store a UUID, product and server timestamp. Repeated submissions of the same UUID are counted once. | No customer identity or IP field is stored in this model. Server logs may contain connection information. |
| Browsing evidence | Python calculates separate seven-day view counts and reports insufficient history when the demo threshold is unmet. | Counts include repeat visits and demo activity. They do not establish market demand or statistical significance. |
| Administration | Django admin requires an authorised staff account. | Docker admin login and stock updates were manually demonstrated. |
| Local exposure | Compose publishes frontend and backend ports on 127.0.0.1. MySQL has no published host port. | This limits host-network exposure; it is not a complete security boundary. |
| Continuous checks | GitHub Actions runs selected Django tests and React lint/build. | Passing checks do not establish production security. |

## Deployment check findings

Command:
docker compose --env-file .env.docker exec backend python manage.py check --deploy

Observed result: one error and five warnings.

| Check | Finding | Required production action |
|---|---|---|
| mail.E001 | Console email backend is development-only. | Configure and test a production email backend if email is required. |
| security.W004 | HSTS is not configured. | Configure HTTPS first, then evaluate and test HSTS. |
| security.W008 | HTTPS redirect is not enabled. | Configure HTTPS termination and redirects. |
| security.W012 | Session cookies are not Secure-only. | Enable secure session cookies with HTTPS. |
| security.W016 | CSRF cookies are not Secure-only. | Enable secure CSRF cookies with HTTPS. |
| security.W018 | DEBUG is enabled. | Disable DEBUG and verify error handling before public deployment. |

The local HTTP configuration remains unchanged. HTTPS settings must be
tested with an actual HTTPS deployment.

## Remaining risks and planned measures

| Risk | Current limitation | Planned measure |
|---|---|---|
| API abuse and cost | No application rate limiting was identified in the reviewed flow. | Add request limits, quotas, monitoring and spending controls. |
| Customer-data exposure | Demo customer APIs allow selecting fictional profiles. This is not private account isolation. | Add authentication and ownership checks before using real customer data. |
| Analytics manipulation | Clients can submit fresh event UUIDs repeatedly. | Add abuse controls and monitoring; keep claims limited to recorded page views. |
| AI hallucinations | Free-text answers are not fully checked against catalogue facts. | Expand factuality tests and show authoritative product information alongside AI text. |
| Prompt injection | User questions and catalogue/review text can contain hostile instructions. | Maintain strict data boundaries, output validation and adversarial tests. |
| Data sent to Groq | Questions, catalogue information and review comments are sent externally. | Avoid sensitive input, provide a clear notice and review provider handling before real-data use. |
| Data retention | No automatic view-event retention or deletion schedule is implemented. | Define retention periods and implement deletion procedures. |
| Production runtime | Django runserver and Vite development server are used. | Use a production application server, built frontend, HTTPS and hardened configuration. |
| Dependency vulnerabilities | Dependency pins and CI do not establish vulnerability-free software. | Add dependency scanning, review updates and rerun regression tests. |
| Recovery | Docker volume persistence was demonstrated, but backup restoration was not. | Implement backups and perform a documented restore test. |

## Review-related changes

- cc8b076: Added current-stock filtering to assistant product cards.
- b534a42: Added the stock-change regression test.
- 0f1dae3: Included that regression test in CI.
- 311c5f5: Added dated page views, browsing evidence and nine trend tests.

No dependency security patches or AI model upgrades are claimed as part
of these changes.

## Verification evidence

- Assistant stock-change regression test: passed.
- Nine browsing-trend and endpoint tests: passed.
- GitHub Actions for commit 311c5f5: Django and React jobs passed.
- Live assistant load test: nine non-empty answers across batches of
  one, three and five concurrent requests.
- Load testing did not verify answer accuracy, resistance to attacks
  or sustained production capacity.
- Deployment check: unresolved findings documented above.

## Privacy and release status

The seeded customers and sample reviews are fictional. Product-view
events represent actual activity on the demonstration application.

Consent, retention, deletion, access rights, provider agreements and
applicable privacy obligations require further assessment before
processing real customer data. GDPR compliance has not been established.

Status: Suitable for continued local demonstration and assessment.
Production readiness has not been established.
