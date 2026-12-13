import os
import psycopg2
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from the project root
project_root = Path(__file__).resolve().parents[1]
load_dotenv(project_root / ".env")

try:
    # Connect to the local warehouse
    connection = psycopg2.connect(
        host=os.getenv("LOCAL_DB_HOST"),
        port=os.getenv("LOCAL_DB_PORT"),
        database=os.getenv("LOCAL_DB_NAME"),
        user=os.getenv("LOCAL_DB_USER"),
        password=os.getenv("LOCAL_DB_PASSWORD")
    )

    print("Connection successful!")
    print("Connected to:", connection.info.dbname)

    connection.close()
    print("Database connection closed.")

except Exception as error:
    print("Connection failed.")
    print("Error:", error)