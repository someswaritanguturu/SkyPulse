
import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

# Load .env from the main SkyPulse project folder
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT")
    )


if __name__ == "__main__":
    try:
        connection = get_connection()
        print("SkyPulse connected to PostgreSQL successfully!")
        connection.close()
    except Exception as error:
        print("Database connection failed:", error)
