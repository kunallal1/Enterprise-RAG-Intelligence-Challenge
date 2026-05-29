import sqlite3

# This automatically creates the enterprise.db file if it doesn't exist
conn = sqlite3.connect('enterprise.db')
cursor = conn.cursor()

# Read your SQL dump script
with open('projects.sql', 'r', encoding='utf-8') as f:
    sql_script = f.read()

# Execute the script to create tables and insert the 30 records
try:
    cursor.executescript(sql_script)
    conn.commit()
    print("Success! enterprise.db has been created with your 30 records.")
except sqlite3.Error as e:
    print(f"An error occurred: {e}")
finally:
    conn.close()