import os
import time
import logging
import psycopg2

from dotenv import load_dotenv
from pathlib import Path

project_root = Path(__file__).resolve().parents[1]
load_dotenv(project_root / ".env")


def get_source_connection():
    """Connect to Supabase with up to three attempts."""

    for attempt in range(1, 4):
        try:
            connection = psycopg2.connect(
                host=os.getenv("SOURCE_DB_HOST"),
                port=os.getenv("SOURCE_DB_PORT"),
                database=os.getenv("SOURCE_DB_NAME"),
                user=os.getenv("SOURCE_DB_USER"),
                password=os.getenv("SOURCE_DB_PASSWORD")
            )

            logging.info("Source database connection successful.")
            return connection

        except psycopg2.OperationalError:
            logging.exception(
                "Source connection attempt %s/3 failed.",
                attempt
            )

            if attempt == 3:
                raise

            time.sleep(5)