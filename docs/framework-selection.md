# SmartShop Framework and Tool Selection

Prepared by: Reika Ng
Date: 4 December 2026

## Selection criteria

Tools were assessed against:
- The project brief's technical environment.
- Support for the required shopping and AI features.
- Integration with the existing application.
- Ease of development, testing and maintenance.
- Security controls and deployment requirements.

This is a retrospective explanation of the implemented choices.
It does not claim that every alternative was prototyped or benchmarked.

## Framework and tool comparison

| Area | Selected tool | Alternative considered | Reason and trade-off |
|---|---|---|---|
| Backend | Django | Flask | Django matches the brief and supplies models, migrations, admin, sessions and CSRF protection. Flask could support APIs but would require assembling more application components. |
| Frontend | React | Django templates alone | React matches the brief and supports interactive search, AI results and cart updates. It introduces a separate JavaScript build and frontend state management. |
| Database | MySQL | SQLite | MySQL matches the brief and is used by the running application. SQLite provides an isolated database for automated tests, but does not verify MySQL-specific behaviour. |
| AI integration | Groq HTTPS API through Python requests | OpenAI API named in the brief | The implemented Groq integration supports the demonstrated features. Provider substitution requires trainer confirmation; no price or performance superiority is claimed. |
| Local frontend tooling | Vite | Serving only server-rendered pages | Vite supports the React development and build workflow. Its development server is not the proposed production runtime. |
| Containerisation | Docker Compose | Manual setup of separate services | Compose defines frontend, backend and MySQL services together and provides persistent database storage. It requires Docker Desktop and does not itself establish scalability. |
| Backend tests | Django TestCase and unittest.mock | Manual testing alone | Automated tests provide repeatable API, validation and service checks. Mocked responses do not establish live AI accuracy. |
| Frontend checks | ESLint and Vite build | Manual inspection alone | These detect selected code issues and build failures. They are not browser interaction tests. |
| Continuous integration | GitHub Actions | Running checks only on the developer's Mac | The workflow runs selected Django tests and React lint/build after pushes and pull requests. It does not currently run the Docker stack or live AI load tests. |
| Development editor | VS Code | Eclipse listed in the brief | VS Code was used for editing and terminal work. This environment difference should be disclosed and trainer acceptance checked if required. |

## How the selected tools interact

1. React requests product and cart information from Django APIs.
2. Django reads and updates application data through its models.
3. MySQL stores products, customers, reviews, sessions and view events.
4. Python service functions send selected evidence to Groq over HTTPS.
5. Services validate returned JSON and resolve product IDs against the database.
6. React displays product data, AI text, loading states and errors.

The API key remains on the backend and is not supplied to React.

## AI development approach

The application integrates a hosted model; it does not train or
fine-tune a model.

The configured model identifier is openai/gpt-oss-20b, hosted through
Groq. The model name does not mean the application uses the OpenAI API.

Separate service modules handle search, assistant answers,
recommendations, descriptions and review summaries.

Prompts restrict generated content to supplied evidence. Python checks
response structure and selected business rules. These measures reduce
some errors but do not guarantee factual accuracy or prevent every
prompt-injection attempt.

## Configuration evidence

- requirements.txt: backend dependency versions.
- frontend/package.json and package-lock.json: frontend dependencies.
- smartshop/settings.py: Django application configuration.
- smartshop/docker_settings.py: Docker-specific configuration.
- compose.yaml: frontend, backend and database services.
- Dockerfile and frontend/Dockerfile: container builds.
- .github/workflows/ci.yml: automated checks.
- recommendations/: Python API and AI service implementation.

## Outstanding checks

- Confirm trainer acceptance of Groq in place of the named OpenAI API.
- Confirm whether VS Code is acceptable in place of the listed IDE.
- Add separate Postman evidence if required; the Python load tests
  should not be described as Postman tests.
- Evaluate current provider pricing, quotas and model availability
  before any production decision.
- Complete production security and deployment work described in
  security-review.md.
