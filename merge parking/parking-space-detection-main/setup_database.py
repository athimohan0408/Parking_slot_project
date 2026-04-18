import mysql.connector
from db_config import get_connection

def setup_database():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        print("Dropping existing tables if they exist...")
        cursor.execute("DROP TABLE IF EXISTS detection_history")
        cursor.execute("DROP TABLE IF EXISTS slot_status")
        cursor.execute("DROP TABLE IF EXISTS parking_slots")

        print("Creating table 'parking_slots'...")
        cursor.execute("""
            CREATE TABLE parking_slots (
                slot_id INT AUTO_INCREMENT PRIMARY KEY,
                slot_name VARCHAR(50),
                x_position INT,
                y_position INT,
                width INT,
                height INT
            )
        """)

        print("Creating table 'slot_status'...")
        cursor.execute("""
            CREATE TABLE slot_status (
                slot_id INT PRIMARY KEY,
                is_occupied TINYINT DEFAULT 0,
                FOREIGN KEY (slot_id) REFERENCES parking_slots(slot_id)
            )
        """)

        print("Creating table 'detection_history'...")
        cursor.execute("""
            CREATE TABLE detection_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                slot_id INT,
                detected_status VARCHAR(50),
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (slot_id) REFERENCES parking_slots(slot_id)
            )
        """)

        conn.commit()
        print("Database schema created successfully!")
        
        cursor.close()
        conn.close()

    except mysql.connector.Error as err:
        print(f"Error: {err}")

if __name__ == "__main__":
    setup_database()
