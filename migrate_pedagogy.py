#!/usr/bin/env python3
"""
Database migration script for Enhanced Pedagogy System
Adds required columns to messages table
"""

import sqlite3
import os

DATABASE = os.getenv('DATABASE', 'chat_app.db')

def migrate_database():
    """Add pedagogy columns to messages table"""
    
    if not os.path.exists(DATABASE):
        print(f"❌ Database {DATABASE} not found. Please run the main app first to create it.")
        return False
    
    try:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Check current schema
            cursor.execute("PRAGMA table_info(messages)")
            columns = [col[1] for col in cursor.fetchall()]
            print(f"Current columns: {columns}")
            
            # Add new columns if they don't exist
            new_columns = [
                ("is_welcome", "BOOLEAN DEFAULT FALSE"),
                ("hint_count", "INTEGER DEFAULT 0"),
                ("parent_message_id", "INTEGER"),
                ("message_type", "TEXT DEFAULT 'response'")
            ]
            
            for col_name, col_def in new_columns:
                if col_name not in columns:
                    try:
                        cursor.execute(f"ALTER TABLE messages ADD COLUMN {col_name} {col_def}")
                        print(f"✅ Added column: {col_name}")
                    except sqlite3.OperationalError as e:
                        if "duplicate column name" in str(e).lower():
                            print(f"⚠️  Column {col_name} already exists")
                        else:
                            raise e
                else:
                    print(f"⚠️  Column {col_name} already exists")
            
            # Create index for parent_message_id for better performance
            try:
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_parent_message_id ON messages(parent_message_id)")
                print("✅ Created index on parent_message_id")
            except sqlite3.OperationalError:
                print("⚠️  Index already exists")
            
            # Create index for session_id + message_type for faster queries
            try:
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_session_message_type ON messages(session_id, message_type)")
                print("✅ Created index on session_id + message_type")
            except sqlite3.OperationalError:
                print("⚠️  Index already exists")
            
            conn.commit()
            
            # Verify migration
            cursor.execute("PRAGMA table_info(messages)")
            final_columns = [col[1] for col in cursor.fetchall()]
            print(f"Final columns: {final_columns}")
            
            # Check if all required columns exist
            required_columns = ['is_welcome', 'hint_count', 'parent_message_id', 'message_type']
            missing_columns = [col for col in required_columns if col not in final_columns]
            
            if missing_columns:
                print(f"❌ Migration incomplete. Missing columns: {missing_columns}")
                return False
            else:
                print("🎉 Database migration completed successfully!")
                return True
                
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        return False

if __name__ == "__main__":
    success = migrate_database()
    exit(0 if success else 1)
