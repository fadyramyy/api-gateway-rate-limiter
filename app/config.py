import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = os.getenv("APP_NAME", "API Gateway Rate Limiter")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./gateway.db")
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "change-this-admin-token")
DEFAULT_RATE_LIMIT = int(os.getenv("DEFAULT_RATE_LIMIT", "10"))
RATE_LIMIT_WINDOW_SECONDS = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))
