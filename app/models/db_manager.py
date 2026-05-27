"""
Database Manager for managing SQLite connection and initializing schemas.
"""

import sqlite3
import os
from app.config import DB_PATH

class DatabaseManager:
    """Manages the lifecycle of the SQLite database connection and initialization."""
    
    @staticmethod
    def get_connection():
        """Returns a connection to the SQLite database."""
        conn = sqlite3.connect(DB_PATH)
        # Enable foreign key support and dictionary-like row factory
        conn.row_factory = sqlite3.Row
        return conn

    @classmethod
    def initialize_database(cls):
        """Initializes tables and default preferences if they do not exist."""
        # Ensure the directory containing DB_PATH exists
        db_dir = os.path.dirname(DB_PATH)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
            
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            
            # Create Transactions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    amount REAL NOT NULL,
                    type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
                    category TEXT NOT NULL,
                    date TEXT NOT NULL,
                    notes TEXT
                )
            """)
            
            # Create Preferences table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS preferences (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)
            
            # Insert default monthly budget ceiling if not already present
            cursor.execute("""
                INSERT OR IGNORE INTO preferences (key, value)
                VALUES ('monthly_budget', '1000.00')
            """)
            
            conn.commit()
