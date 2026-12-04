# SmartShop Architecture and AI Integration

Prepared by: Reika Ng
Date: 4 December 2026

## 1. Architecture

SmartShop separates the user interface, backend processing, database
and external AI provider.

```mermaid
flowchart TD
    U["Customer browser"] --> F["React frontend"]
    F -->|"API requests through Vite proxy"| B["Django backend"]
    A["Administrator browser"] -->|"Admin login"| B
    B -->|"Django ORM"| D["MySQL database"]
    B -->|"HTTPS requests"| G["Groq AI service"]
    D --> V["Persistent Docker volume"]
```

The diagram represents the local demonstration.
Browser-to-application connections use HTTP; Groq requests use HTTPS.

## 2. Component responsibilities

| Component | Responsibility |
|---|---|
| React | Displays catalogue, search, assistant, product details, recommendations, cart and checkout. |
| Django API views | Validate requests, call services and return JSON responses. |
| Python AI services | Prepare evidence and prompts, call Groq and validate responses. |
| Django models | Define products, customers, reviews and dated product views. |
| MySQL | Stores application data and database-backed sessions. |
| Django admin | Provides authorised administrative access. |
| Docker Compose | Starts the frontend, backend and database services. |

## 3. Database relationships

- Product stores catalogue facts, price, stock and attributes.
- Review belongs to one Product; a Product can have many reviews.
- Customer has many-to-many relationships with purchased and viewed products.
- ProductView belongs to one Product and records an event UUID and timestamp.
- Cart contents are stored in the Django session.

Customer viewed-product relationships and dated ProductView events are
separate. The latter do not identify a customer.

## 4. Assistant request flow

1. The customer enters a question in React.
2. The frontend obtains a CSRF token and sends a POST request.
3. Django rejects empty questions and questions over 500 characters.
4. The assistant service loads up to 50 products and up to 10 reviews
   per product.
5. Python sends the question and catalogue evidence to Groq over HTTPS.
6. The service parses the returned JSON and checks its structure.
7. Product IDs are checked against the supplied catalogue, deduplicated
   and limited to three.
8. Current database stock is checked before returning product cards.
9. Django serialises the products and answer for React to display.

The stock check applies to product cards. It does not independently
verify every statement in the generated answer.

## 5. Python integration details

The reviewed services use requests.post with:
- A backend-only GROQ_API_KEY environment variable.
- Endpoint: https://api.groq.com/openai/v1/chat/completions
- Model identifier: openai/gpt-oss-20b
- System instructions and supplied evidence.
- JSON response format.
- A 1,500-token completion limit in the reviewed assistant and
  description services.
- A 45-second requests timeout.

This is a Groq-hosted model integration, not the OpenAI API.
No model training or fine-tuning is implemented.

Illustrative excerpts from the assistant service:

```python
api_key = os.environ.get("GROQ_API_KEY")
```

```python
related_products = Product.objects.filter(
    stock__gt=0
).in_bulk(valid_ids)
```

The complete implementation is in
recommendations/assistant_service.py.

## 6. AI feature mapping

| Feature | Frontend / API | Backend implementation |
|---|---|---|
| Personalised homepage suggestions | Customer selection and /api/customer-recommendations/ | customer_api_views.py and ai_service.py |
| Natural-language search | Search interface and /api/search/ | api_views.py and search_service.py |
| Autocomplete | /api/autocomplete/ | search_views.py; database-based suggestions |
| Shopping assistant | ShoppingAssistant.jsx and /api/assistant/ | api_views.py and assistant_service.py |
| Alternative description | ProductDetails.jsx and product AI action | description_service.py |
| Review summary | Product AI summary action | review_service.py |
| Related products | Product AI recommendations action | product_recommendation_service.py |
| Checkout suggestions | /api/checkout/suggestions/ | checkout_api_views.py and checkout_recommendation_service.py |
| Browsing evidence | Product view POST endpoint | trend_views.py and trend_service.py |

Autocomplete is database-based; it should not be described as a
separate generative AI call.

## 7. Descriptions and browsing evidence

The description service supplies catalogue attributes, review comments
and aggregate browsing evidence to Groq.

Product facts and review opinions are kept distinct. Fictional sample
review opinions are labelled. The original stored description is not
overwritten.

Python compares recorded product-page views in the latest seven days
with the previous seven days.

The demo only describes a direction when:
- The product has a recorded view at least 14 days old.
- Each comparison period has at least five views.

Otherwise, it reports insufficient history and the actual counts.

This rule does not prove continuous tracking coverage or statistical
significance. Recorded views can include repeated visits, automated
submissions and demonstration activity.

The browsing statement is appended by Python. The AI is instructed not
to invent trends or infer sales, unique shoppers or market demand.

## 8. Error handling and security boundaries

HTTP failures, connection failures and unusable AI response structures
produce readable errors in the reviewed services.

The frontend displays loading and error states.

API keys remain on the backend. CSRF protects POST requests, but does
not provide user authentication, customer ownership checks or request
rate limiting.

Catalogue fields and reviews may contain untrusted text. Prompts tell
the model to treat them as data; output validation provides additional
checks but cannot guarantee safe or accurate free text.

See security-review.md for risks and outstanding work.

## 9. Local Docker configuration

| Service | Host access | Internal access |
|---|---|---|
| Frontend | http://localhost:5174 | frontend:5173 |
| Backend | http://localhost:8003 | backend:8002 |
| Database | No published host port | db:3306 |

The Vite proxy sends /api requests to backend:8002.
Django connects to MySQL using the Compose service name db.

Compose waits for the database health check before starting the backend.
The backend runs migrations and demonstration seeding before starting
Django. The frontend depends on backend startup, not an application
readiness health check.

Development servers are used. Staging and production deployments have
not been demonstrated.

## 10. Evidence and limitations

Supporting evidence:
- Repository source and configuration.
- Docker build and startup output.
- Admin-to-React stock update screenshots.
- Cart and checkout screenshots.
- 76 passing selected automated tests.
- Successful GitHub Actions run for 311c5f5.
- Short live assistant load test.

Outstanding work includes production infrastructure, broader AI
evaluation, private customer access, abuse controls and provider
substitution confirmation.
