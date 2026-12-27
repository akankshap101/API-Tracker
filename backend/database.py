import os
import psycopg

def connection():
    return psycopg.connect(
        host="localhost",
        port=5432,
        dbname="api_tracker",
        user="tracker",
        password=os.environ["DB_PASSWORD"]
    )