import mysql.connector
from .config import DB_CONFIG

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def fetch_all_vehicles():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM vehicles")
    rows = cursor.fetchall()

    cursor.close()
    conn.close()
    return rows


def fetch_vehicle_by_id(vehicle_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM vehicles WHERE id = %s", (vehicle_id,))
    row = cursor.fetchone()

    cursor.close()
    conn.close()
    return row


def search_by_plate(plate: str):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM vehicles WHERE license_number LIKE %s",
        (f"%{plate}%",)
    )
    rows = cursor.fetchall()

    cursor.close()
    conn.close()
    return rows
