#!/usr/bin/env python3
import sqlite3
import os

DATABASE = os.getenv('DATABASE', 'chat_app.db')

conn = sqlite3.connect(DATABASE)
cursor = conn.cursor()

# Test codes
test_code = 'iWUuwWotkjZ3'
test_code_upper = test_code.upper()

print(f"Original code: {test_code}")
print(f"Uppercase code: {test_code_upper}")

# Test exact match
cursor.execute("SELECT user_id FROM student_codes WHERE code = ?", (test_code,))
result = cursor.fetchone()
print(f"\nExact match with original: {result}")

cursor.execute("SELECT user_id FROM student_codes WHERE code = ?", (test_code_upper,))
result = cursor.fetchone()
print(f"Exact match with uppercase: {result}")

# Test case-insensitive match
cursor.execute("SELECT user_id FROM student_codes WHERE UPPER(code) = UPPER(?)", (test_code_upper,))
result = cursor.fetchone()
print(f"Case-insensitive match: {result}")

conn.close()
