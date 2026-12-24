from database.connection import test_connection


def main():

    try:

        result = test_connection()

        print("\nDatabase Connection Successful!")

        print(f"Database: {result[0]}")
        print(f"User: {result[1]}")
        print(f"PostgreSQL Version: {result[2]}")

    except Exception as error:

        print("\nDatabase Connection Failed!")
        print(f"Error: {error}")


if __name__ == "__main__":
    main()