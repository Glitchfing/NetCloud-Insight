from backend.app.database.database import test_database_connection


if __name__ == "__main__":
    try:
        database = test_database_connection()
        print(f"Database connection successful: {database}")

    except Exception as error:
        print(f"Database connection failed: {error}")