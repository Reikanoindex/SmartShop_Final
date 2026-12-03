from .settings import *


DATABASES["default"]["HOST"] = "db"

ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
    "backend",
]

CSRF_TRUSTED_ORIGINS = [
    "http://localhost:5174",
    "http://127.0.0.1:5174",
]

SESSION_COOKIE_NAME = "smartshop_docker_session"
CSRF_COOKIE_NAME = "smartshop_docker_csrf"
