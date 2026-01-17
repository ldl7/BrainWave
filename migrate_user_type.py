#!/usr/bin/env python3
"""Migration script to add user_type column to users table."""
import sqlite3
import os

DATABASE = os.getenv('DATABASE', 'chat_app.db')

def migrate():
    """Add user_type column if it doesn't exist."""
    try:
        with sqlite3.connect(DATABASE) as conn:
            conn.execute("ALTER TABLE users ADD COLUMN user_type TEXT DEFAULT 'student'")
            conn.commit()
            print("✅ Added user_type column to users table")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e).lower():
            print("✅ user_type column already exists")
        else:
            print(f"Error: {e}")

if __name__ == "__main__":
    migrate()
