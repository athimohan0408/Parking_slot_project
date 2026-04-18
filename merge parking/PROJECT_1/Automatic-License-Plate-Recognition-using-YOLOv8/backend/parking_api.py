from fastapi import APIRouter
import mysql.connector


# Use the same config as parking-space-detection-main/db_config.py
PARKING_DB_CONFIG = {
    "host": "localhost",
    "user": "parking_user",
    "password": "parking123",
    "database": "parking_space_detection",
}


router = APIRouter(prefix="/parking", tags=["parking"])


def get_parking_connection():
    return mysql.connector.connect(**PARKING_DB_CONFIG)


@router.get("/slots")
def get_parking_slots():
    """
    Return all parking slots with their current occupancy status.
    """
    conn = get_parking_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT 
            s.slot_id,
            s.slot_name,
            s.x_position,
            s.y_position,
            s.width,
            s.height,
            st.is_occupied
        FROM parking_slots s
        JOIN slot_status st ON s.slot_id = st.slot_id
        ORDER BY s.slot_id
        """
    )

    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


@router.get("/history/{slot_id}")
def get_detection_history(slot_id: int):
    """
    Return recent detection history for a given parking slot.
    """
    conn = get_parking_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT 
            id,
            slot_id,
            detected_status,
            detected_at
        FROM detection_history
        WHERE slot_id = %s
        ORDER BY detected_at DESC
        LIMIT 50
        """,
        (slot_id,),
    )

    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


