import os

import snowflake.connector
from dotenv import load_dotenv


def get_snowflake_connection():

    load_dotenv()

    required_variables = [
        "SNOWFLAKE_ACCOUNT",
        "SNOWFLAKE_USER",
        "SNOWFLAKE_WAREHOUSE",
        "SNOWFLAKE_DATABASE",
    ]

    missing = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing:
        raise ValueError(
            f"Missing environment variables: {missing}"
        )

    connection_options = {
        "account": os.getenv("SNOWFLAKE_ACCOUNT"),
        "user": os.getenv("SNOWFLAKE_USER"),
        "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE"),
        "database": os.getenv("SNOWFLAKE_DATABASE"),
        "schema": "RAW",
        "autocommit": False,
    }

    role = os.getenv("SNOWFLAKE_ROLE")
    if role:
        connection_options["role"] = role

    password = os.getenv("SNOWFLAKE_PASSWORD")

    if password:
        connection_options["password"] = password
    else:
        connection_options["authenticator"] = "externalbrowser"

    return snowflake.connector.connect(**connection_options)
