from db_config import get_connection

def initialize_parking_slots(posList, width, height):
    """
    Automatically insert parking slots into DB if not already present
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM parking_slots")
    count = cursor.fetchone()[0]

    if count == 0:
        print("Initializing parking slots in database...")

        for i, (x, y) in enumerate(posList, start=1):
            cursor.execute(
                """
                INSERT INTO parking_slots (slot_name, x_position, y_position, width, height)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (f"A{i}", x, y, width, height)
            )

        cursor.execute("""
            INSERT INTO slot_status (slot_id, is_occupied)
            SELECT slot_id, 0 FROM parking_slots
        """)

        conn.commit()
        print("Parking slots initialized successfully.")

    cursor.close()
    conn.close()


def update_slot_status(slot_id, is_occupied):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE slot_status SET is_occupied=%s WHERE slot_id=%s",
        (is_occupied, slot_id)
    )

    conn.commit()
    cursor.close()
    conn.close()


def insert_detection_history(slot_id, status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO detection_history (slot_id, detected_status) VALUES (%s, %s)",
        (slot_id, status)
    )

    conn.commit()
    cursor.close()
    conn.close()
