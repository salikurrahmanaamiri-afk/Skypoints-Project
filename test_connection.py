from src.snowflake_connection import get_snowflake_connection

connection = None
cursor = None

try:
    connection = get_snowflake_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            CURRENT_USER(),
            CURRENT_DATABASE(),
            CURRENT_WAREHOUSE(),
            CURRENT_ROLE()
    """)

    print("Snowflake connection successful!")
    print(cursor.fetchone())

except Exception as error:
    print("Snowflake connection failed:")
    print(error)

finally:
    if cursor:
        cursor.close()

    if connection:
        connection.close()
