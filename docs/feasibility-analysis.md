# SmartShop AI Integration Feasibility Analysis

Prepared by: Reika Ng
Date: 4 December 2026
Scope: Local demonstration using fictional customer and review data

## 1. Technical feasibility

The implemented application connects a React frontend, Django APIs,
a MySQL database and Groq-hosted AI services.

Docker Compose starts separate frontend, backend and database services.
Database migrations and demonstration data are loaded at backend startup.
MySQL data is stored in a persistent Docker volume.

Demonstrated features include:
- Personalised recommendations using fictional customer profiles.
- Natural-language product search and autocomplete.
- A shopping assistant using catalogue information.
- Generated descriptions and review summaries.
- Related products and checkout suggestions.
- Dated product-page views and browsing comparisons.

The original product description remains unchanged when alternative
AI copy is generated. AI requests are separate from ordinary catalogue
requests, allowing the catalogue to be browsed without generating AI content.

The brief repeatedly refers to OpenAI. This implementation uses Groq
with the model identifier openai/gpt-oss-20b. This is a Groq-hosted service,
not the OpenAI API. Trainer acceptance of this substitution remains to
be confirmed.

## 2. Operational feasibility

The application was demonstrated locally on an Apple Silicon MacBook Air.

The administrator can update products through Django admin. A stock
change from 10 to 9 appeared in React and was subsequently restored to 10.

Cart items and totals remained available after restarting the Docker
services in the same browser session.

AI services handle connection errors, HTTP errors and unusable response
structures. Users receive readable messages and can retry.

External network access and a valid Groq key are needed for AI features.
Docker Desktop must be running before starting the containers.

No payment, order placement or stock reservation is implemented.
Checkout is explicitly labelled as a demonstration.

## 3. Performance observations

### Catalogue API

Environment: local Docker deployment
Endpoint: /api/products/
Requests: 100
Concurrent workers: 5
Successful requests: 100
Failed requests: 0
Average response: 7.24 milliseconds
95th percentile: 12.47 milliseconds
Slowest response: 16.60 milliseconds
Throughput: 680.92 requests per second

### Live AI assistant

Endpoint: /api/assistant/
One request per worker in each batch.
CSRF setup was excluded from timing.

| Concurrent requests | Successful | Average | Slowest |
|---|---|---|---|
| 1 | 1 of 1 | 0.77 seconds | 0.77 seconds |
| 3 | 3 of 3 | 0.77 seconds | 0.94 seconds |
| 5 | 5 of 5 | 0.79 seconds | 1.07 seconds |

AI success meant a non-empty answer, not verified factual accuracy.

These short tests demonstrate light-load behaviour only. They do not
establish sustained throughput, production capacity, peak-user limits
or performance of every AI feature. Results may vary with network
conditions, provider load, model changes and rate limits.

## 4. Infrastructure and scalability

The demonstration uses Django runserver and the Vite development server.
A public deployment would require a production application server,
a built frontend, HTTPS and hardened configuration.

The assistant currently supplies up to 50 products and up to 10 reviews
per product to the model. Larger catalogues would require targeted
retrieval, tighter prompt budgets and further performance testing.

Each AI request occupies backend resources while waiting for the
provider. Before scaling, assess worker capacity, database connections,
request queues, timeouts, provider quotas and response caching.

Product-view events have an index on product and timestamp. Larger
event volumes would require retention rules, query measurements and
potential aggregation.

Multiple application instances would need shared database access,
consistent secrets and a planned migration process. Scalability has
not been demonstrated by the current single-machine setup.

## 5. Financial feasibility

No verified production cost estimate has been prepared.

Potential costs include:
- AI input and output token usage.
- Hosting for frontend, backend and database.
- Storage, backups, monitoring and network traffic.
- Maintenance and security updates.

Before release, check current provider pricing and quotas, measure
typical token usage, estimate traffic and set spending limits.

The small successful load test does not establish affordability at scale.

## 6. Business feasibility

The features could help customers discover relevant products and
understand product information more easily.

Potential benefits include clearer product comparisons, reduced search
effort and explanations for recommendations.

These are expected benefits, not measured outcomes. The project has
not demonstrated increased sales, conversion rates or customer
satisfaction through a controlled user study.

Independent user feedback and measurable success criteria are needed.
The previously drafted sample feedback is not evidence of an actual
peer review.

## 7. Privacy, security and data quality

Fictional customer profiles and labelled sample reviews support the demo.

Questions and selected product/review information are sent to Groq.
Only aggregate browsing counts are included in description trend context;
individual event IDs and timestamps are not included in that payload.

Page views are not unique shoppers, sales or market demand. Repeated
visits and demonstration activity can affect counts. The comparison
uses a conservative demo threshold, not a statistical significance test.

AI output can be inaccurate despite validation and prompt instructions.
Product cards use database values, while generated answer text still
requires review.

The deployment check reported one email configuration error and five
security warnings. Production HTTPS, secure cookies, disabling debug,
rate limiting, private customer access and retention controls remain
open work. See security-review.md for details.

## 8. Conclusion

AI integration is technically feasible for the demonstrated local
SmartShop prototype.

A production release is conditional on:
- Trainer acceptance of the AI provider substitution.
- Production infrastructure and security configuration.
- Real-data privacy assessment and access controls.
- Sustained load testing and provider quota assessment.
- Cost estimation and spending controls.
- Independent usability testing and factuality evaluation.
- Backup and recovery testing.

No claim of production readiness or commercial benefit is made.
