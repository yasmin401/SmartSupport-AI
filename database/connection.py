from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from config import DATABASE_URL


if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL is missing. Check your .env file."
    )


# Convert URL to use Psycopg 3 driver
database_url = DATABASE_URL.replace(
    "postgresql://",
    "postgresql+psycopg://",
    1
)


# Create Database Engine
engine = create_engine(
    database_url,
    pool_pre_ping=True,
    connect_args={
        "sslmode": "require"
    }
)

def test_connection():

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    current_database(),
                    current_user,
                    version();
            """)
        )

        return result.fetchone()


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False
)