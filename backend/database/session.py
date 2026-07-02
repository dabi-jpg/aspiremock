from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from backend.config.settings import DATABASE_URL
import sys

# Reconfigure output to support Unicode checkmarks in Windows terminal
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Configure SQLAlchemy connection pooling for PostgreSQL
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_recycle=300,
    pool_pre_ping=True
)

# Verify Supabase PostgreSQL connection during import/startup
try:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    print("\n✓ Connected to Supabase PostgreSQL\n")
except Exception as e:
    print(f"\n✗ Failed to connect to Supabase PostgreSQL: {e}\n", file=sys.stderr)
    sys.exit(1)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
