import mysql.connector

def create_database_if_not_exists():
    try:
        # Connect without database first
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Adi@2003"
        )
        cursor = conn.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS parking_detection")
        cursor.close()
        conn.close()
        print("Database 'parking_detection' checked/created.")
    except Exception as e:
        print(f"Error creating database: {e}")

def setup_unified_database():
    create_database_if_not_exists()
    
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Adi@2003",
            database="parking_detection"
        )
        cursor = conn.cursor()

        print("Dropping existing tables if they exist...")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("DROP TABLE IF EXISTS detection_history")
        cursor.execute("DROP TABLE IF EXISTS vehicles")
        cursor.execute("DROP TABLE IF EXISTS slot_status")
        cursor.execute("DROP TABLE IF EXISTS parking_slots")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

        print("Creating table 'parking_slots'...")
        cursor.execute("""
            CREATE TABLE parking_slots (
                slot_id INT AUTO_INCREMENT PRIMARY KEY,
                slot_name VARCHAR(50),
                x_position INT,
                y_position INT,
                width INT,
                height INT,
                lane_number INT DEFAULT 1,
                is_occupied TINYINT DEFAULT 0,
                assigned_plate VARCHAR(20) DEFAULT NULL
            )
        """)

        print("Creating table 'vehicles'...")
        cursor.execute("""
            CREATE TABLE vehicles (
                id INT AUTO_INCREMENT PRIMARY KEY,
                plate_number VARCHAR(20),
                vehicle_type VARCHAR(20),
                entry_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                exit_time TIMESTAMP NULL,
                status ENUM('Entered', 'Parked', 'Exited') DEFAULT 'Entered',
                slot_id INT,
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
        print("Unified Database schema created successfully!")

        # Populate slots if CarParkPos exists
        import pickle
        import os
        pos_file = 'CarParkPos'
        if os.path.exists(pos_file):
            print(f"Populating slots from {pos_file}...")
            with open(pos_file, 'rb') as f:
                posList = pickle.load(f)
            
            for i, pos in enumerate(posList):
                x, y = pos
                cursor.execute("""
                    INSERT INTO parking_slots (slot_name, x_position, y_position, width, height)
                    VALUES (%s, %s, %s, %s, %s)
                """, (f"Slot {i+1}", x, y, 107, 48))
            conn.commit()
            print(f"Successfully inserted {len(posList)} slots.")
        
        cursor.close()
        conn.close()

    except mysql.connector.Error as err:
        print(f"Error: {err}")

if __name__ == "__main__":
    setup_unified_database()
