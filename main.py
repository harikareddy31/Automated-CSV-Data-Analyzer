import sqlite3
import json
import pandas as pd


DB_NAME = "analytics.db"


def connect_database():
    return sqlite3.connect(DB_NAME)


# 1. CREATE - Save CSV records
def save_to_database(df):

    conn = connect_database()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL
        )
    """)

    # Replace previous imported dataset
    cursor.execute("DELETE FROM records")

    records = df.astype(object).where(pd.notna(df), None)
    data_list = records.to_dict(orient="records")

    for record in data_list:
        cursor.execute(
            "INSERT INTO records (data) VALUES (?)",
            (json.dumps(record, default=str),)
        )

    conn.commit()
    conn.close()

    print("\nDataset saved to SQLite database!")


# 2. READ - Display records
def view_records():

    conn = connect_database()
    cursor = conn.cursor()

    cursor.execute("SELECT id, data FROM records")
    records = cursor.fetchall()

    print("\n========== DATABASE RECORDS ==========")

    for record_id, data in records[:10]:
        print("ID:", record_id)
        print("Data:", data)
        print("----------------------------")

    print("Total records:", len(records))

    conn.close()


# 3. UPDATE - Modify a record
def update_record(record_id, updated_data):

    conn = connect_database()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE records SET data = ? WHERE id = ?",
        (json.dumps(updated_data, default=str), record_id)
    )

    conn.commit()

    if cursor.rowcount > 0:
        print("Record updated successfully!")
    else:
        print("Record ID not found.")

    conn.close()


# 4. DELETE - Remove a record
def delete_record(record_id):

    conn = connect_database()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM records WHERE id = ?",
        (record_id,)
    )

    conn.commit()

    if cursor.rowcount > 0:
        print("Record deleted successfully!")
    else:
        print("Record ID not found.")

    conn.close()