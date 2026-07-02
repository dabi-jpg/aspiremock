import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "fallback-secret")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRATION_MINUTES = int(os.getenv("JWT_EXPIRATION_MINUTES", "1440"))

FERNET_ENCRYPTION_KEY = os.getenv("FERNET_ENCRYPTION_KEY")
if not FERNET_ENCRYPTION_KEY:
    raise ValueError("FERNET_ENCRYPTION_KEY environment variable is not set")
