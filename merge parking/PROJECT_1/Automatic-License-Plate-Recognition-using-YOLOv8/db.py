import mysql.connector
from config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def insert_vehicle(car_id, vehicle_type, license_number,
                   confidence, first_seen, last_seen, source):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO vehicles (
        car_id,
        vehicle_type,
        license_number,
        confidence,
        first_seen,
        last_seen,
        source
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    values = (
        car_id,
        vehicle_type,
        license_number,
        confidence,
        first_seen,
        last_seen,
        source
    )

    cursor.execute(query, values)
    conn.commit()

    cursor.close()
    conn.close()
