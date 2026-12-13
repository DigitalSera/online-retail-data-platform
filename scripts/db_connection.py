import os
import time
import logging
import psycopg2

from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
project_root = Path(__file__).resolve().parents[1]
load_dotenv(project_root / ".env")


def get_warehouse_connection():
    """Connect to the local retail data warehouse with retries."""

    for attempt in range(1, 4):

        try:
            connection = psycopg2.connect(
                host=os.getenv("LOCAL_DB_HOST"),
                port=os.getenv("LOCAL_DB_PORT"),
                database=os.getenv("LOCAL_DB_NAME"),
                user=os.getenv("LOCAL_DB_USER"),
                password=os.getenv("LOCAL_DB_PASSWORD")
            )

            logging.info("Warehouse database connection successful.")
            return connection

        except psycopg2.OperationalError:

            logging.exception(
                "Warehouse connection attempt %s/3 failed.",
                attempt
            )

            if attempt == 3:
                raise

            time.sleep(5)