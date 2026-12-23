import sqlite3
from datetime import datetime

DB_NAME = "interview_history.db"


# Create database and table
def create_database():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interviews (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            candidate TEXT,

            category TEXT,

            difficulty TEXT,

            transcript TEXT,

            report TEXT,

            date TEXT

        )
    """)

    conn.commit()
    conn.close()


# Save interview details
def save_interview(
    candidate,
    category,
    difficulty,
    transcript,
    report
):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO interviews
        (
            candidate,
            category,
            difficulty,
            transcript,
            report,
            date
        )

        VALUES (?, ?, ?, ?, ?, ?)

    """, (
        candidate,
        category,
        difficulty,
        transcript,
        report,
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))

    conn.commit()
    conn.close()


# Retrieve interview history
def get_interviews():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            candidate,
            category,
            difficulty,
            date

        FROM interviews

        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    conn.close()

    return records