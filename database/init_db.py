
from sqlalchemy import inspect

from database.connection import engine
from database.models import Base


def initialize_database():

    print("Creating database tables...")

    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)

    tables = inspector.get_table_names()

    print("\nDatabase initialized successfully!")

    print("\nCreated Tables:")

    for table in tables:
        print(f"- {table}")


if __name__ == "__main__":
    initialize_database()
