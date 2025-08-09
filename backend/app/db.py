from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from .config import settings
import redis

DATABASE_URL = (
    f"postgresql+psycopg2://{settings.postgres_user}:{settings.postgres_password}"
    f"@{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_size=20, max_overflow=40)
SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))

redis_client = redis.Redis(host=settings.redis_host, port=settings.redis_port, db=settings.redis_db) 


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()