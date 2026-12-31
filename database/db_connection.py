
import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

# Load local environment variables
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def get_connection():
    database_url = os.getenv("DATABASE_URL")

    # Cloud PostgreSQL connection
    if database_url:
        return psycopg2.connect(
            database_url,
            sslmode=os.getenv("DB_SSLMODE", "require"),
            connect_timeout=10
        )

    # Local PostgreSQL connection
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT", "5432"),
        connect_timeout=10
    )


if __name__ == "__main__":
    try:
        connection = get_connection()
        print("SkyPulse connected to PostgreSQL successfully!")
        connection.close()

    except Exception as error:
        print("Database connection failed:", error)
