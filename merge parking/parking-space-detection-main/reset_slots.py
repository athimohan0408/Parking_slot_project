import os
import mysql.connector
from db_config import get_connection

def reset_all():
    # 1. Delete the pickle file
    if os.path.exists('CarParkPos'):
        os.remove('CarParkPos')
        print("✅ Deleted 'CarParkPos' file.")
    else:
        print("ℹ️ 'CarParkPos' file already empty or does not exist.")

    # 2. Reset the database tables
    try:
        conn = get_connection()
        cursor = conn.cursor()

        print("🧹 Clearing database tables...")
        # Order matters because of foreign keys
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("TRUNCATE TABLE detection_history")
        cursor.execute("TRUNCATE TABLE slot_status")
        cursor.execute("TRUNCATE TABLE parking_slots")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        
        conn.commit()
        print("✅ Database tables cleared successfully!")
        
        cursor.close()
        conn.close()

    except mysql.connector.Error as err:
        print(f"❌ Database Error: {err}")

if __name__ == "__main__":
    reset_all()
