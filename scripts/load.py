import pandas as pd
import psycopg2
from psycopg2 import sql
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host":     os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "tfl_db"),
    "user":     os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres"),
    "port":     os.getenv("DB_PORT", "5432")
}

def create_table(conn):
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tube_status (
            id               SERIAL PRIMARY KEY,
            line_id          VARCHAR(50),
            line_name        VARCHAR(100),
            status           VARCHAR(100),
            disruption_reason TEXT,
            timestamp        TIMESTAMP,
            date             DATE,
            hour             INTEGER,
            day_of_week      VARCHAR(20),
            is_disrupted     INTEGER
        );
    """)
    conn.commit()
    cursor.close()
    print("Table ready.")

def load(filepath):
    print("Connecting to PostgreSQL...")
    conn = psycopg2.connect(**DB_CONFIG)
    create_table(conn)

    df = pd.read_csv(filepath)
    cursor = conn.cursor()

    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO tube_status 
            (line_id, line_name, status, disruption_reason, timestamp, date, hour, day_of_week, is_disrupted)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            row["line_id"], row["line_name"], row["status"],
            row["disruption_reason"], row["timestamp"],
            row["date"], row["hour"], row["day_of_week"], row["is_disrupted"]
        ))

    conn.commit()
    cursor.close()
    conn.close()
    print(f"✅ {len(df)} rows loaded into PostgreSQL successfully!")

if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    filepath = os.path.join(base, "data", "processed", "tube_status_clean.csv")
    load(filepath)