# SmartShop

SmartShop is a demonstration shopping application built with React, Django and MySQL.

## Features

- Product catalogue and product details
- Search with autocomplete
- AI shopping assistant powered by Groq
- Personalised customer recommendations
- AI product descriptions and review summaries
- Shopping cart and demonstration checkout
- Suggested additional products
- Django administration
- Automated tests and GitHub Actions checks

This demonstration does not place orders, reserve stock or take payment.

## Technologies

- React and Vite
- Python and Django
- MySQL
- Groq API
- Docker and Docker Compose
- GitHub Actions

## Start with Docker

Install and open Docker Desktop.

Clone this repository:

```bash
git clone https://github.com/Reikanoindex/SmartShop_Final.git
cd SmartShop_Final
```

Create a file named `.env.docker` in the project root:

```dotenv
DOCKER_DJANGO_SECRET=replace-with-a-long-random-secret
DOCKER_DB_PASSWORD=replace-with-a-strong-database-password
DOCKER_ROOT_PASSWORD=replace-with-a-different-strong-password
DOCKER_GROQ_API_KEY=replace-with-your-groq-api-key
```

Choose your own secret and passwords before starting. The Groq key is required for AI features and can be created at https://console.groq.com/keys.

Keep `.env.docker` private. It is excluded from Git.

Start the application:

```bash
docker compose --env-file .env.docker up --build -d
```

Database migrations and fictional demonstration data are loaded during backend startup.

Open:

- Frontend: http://localhost:5174
- Django admin: http://localhost:8003/admin/

These containers use development servers for local demonstration.

## Create an administrator

```bash
docker compose --env-file .env.docker exec backend python manage.py createsuperuser
```

Follow the prompts, then log in through the Django admin page.

## Container commands

Check containers:

```bash
docker compose --env-file .env.docker ps
```

View backend logs:

```bash
docker compose --env-file .env.docker logs --tail=60 backend
```

Stop the application:

```bash
docker compose --env-file .env.docker down
```

Start it again:

```bash
docker compose --env-file .env.docker up -d
```

MySQL data is stored in a persistent Docker volume. Do not use `down -v` unless you intend to delete that data.

## Automated testing

Run the backend test suite inside the backend container:

```bash
docker compose --env-file .env.docker exec \
  -e DJANGO_SECRET_KEY=test-only-secret \
  -e SMARTSHOP_DB_PASSWORD=unused-for-sqlite-tests \
  backend python manage.py test \
  recommendations.test_api \
  recommendations.test_cart_checkout \
  recommendations.test_cart_api \
  recommendations.test_customer_api \
  recommendations.test_product_api \
  --settings=smartshop.test_settings -v 2
```

These tests use SQLite and mocked AI responses.

Run frontend checks:

```bash
cd frontend
npm ci
npm run lint
npm run build
```

GitHub Actions automatically runs Django tests and React lint/build checks.

## Demonstration data

Products, customers and sample reviews are fictional. Sample reviews are labelled in the application.

The Docker database is separate from any MySQL database used outside Docker.
