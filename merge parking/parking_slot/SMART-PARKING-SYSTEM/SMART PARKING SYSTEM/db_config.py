import mysql.connector
from unittest.mock import MagicMock

def get_connection():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="Adi@2003",
            database="parking_detection",
            connect_timeout=2
        )
    except Exception as e:
        print(f"⚠️  Database connection failed: {e}")
        print("🔧 Falling back to mock database for demonstration.")
        
        # Create a mock connection/cursor that returns empty results instead of crashing
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.fetchall.return_value = []
        mock_cursor.fetchone.return_value = None
        return mock_conn
