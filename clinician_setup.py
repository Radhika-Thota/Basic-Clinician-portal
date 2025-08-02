import sqlite3

conn = sqlite3.connect('patients.db')
cursor = conn.cursor()
# users table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        mobile TEXT NOT NULL
    )
''')
#cursor.execute('''
    #INSERT OR IGNORE INTO users (username, password, mobile)
    #VALUES (?, ?, ?)
#''', ('*******', 'r123', '+91***********'))
cursor.execute("UPDATE users SET mobile = ? WHERE username = ?", ('+91*********', '********'))

cursor.execute("SELECT * FROM users")
print("📋 Users in DB:", cursor.fetchall())

#cursor.execute("DROP TABLE IF EXISTS patients")

print(cursor.fetchall())
conn.commit()
conn.close()
print("✅ Database setup complete.")
