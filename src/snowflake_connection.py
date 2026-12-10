"""Create a Snowflake connection from local environment configuration."""

import os

import snowflake.connector
from dotenv import load_dotenv


def get_snowflake_connection():
    load_dotenv()
    required = [
        "SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER",
        "SNOWFLAKE_WAREHOUSE", "SNOWFLAKE_DATABASE",
    ]
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise ValueError(f"Missing environment variables: {', '.join(missing)}")

    options = {
        "account": os.getenv("SNOWFLAKE_ACCOUNT"),
        "user": os.getenv("SNOWFLAKE_USER"),
        "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE"),
        "database": os.getenv("SNOWFLAKE_DATABASE"),
        "schema": "RAW",
        "autocommit": False,
        "enable_server_session_keep_alive_auto_detection": True,
    }
    role = os.getenv("SNOWFLAKE_ROLE")
    if role:
        options["role"] = role

    password = os.getenv("SNOWFLAKE_PASSWORD")
    if password:
        options["password"] = password
    else:
        options["authenticator"] = "externalbrowser"

    return snowflake.connector.connect(**options)
