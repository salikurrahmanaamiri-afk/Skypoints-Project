"""Optional manual Snowflake connectivity check."""

from src.snowflake_connection import get_snowflake_connection


def main():
    connection = cursor = None
    try:
        connection = get_snowflake_connection()
        cursor = connection.cursor()
        cursor.execute("""
            SELECT CURRENT_USER(), CURRENT_DATABASE(),
                   CURRENT_WAREHOUSE(), CURRENT_ROLE()
        """)
        print("Snowflake connection successful:", cursor.fetchone())
    except Exception as error:
        print("Snowflake connection failed:", error)
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()
