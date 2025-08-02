import sqlite3

conn = sqlite3.connect('patients.db')
cursor = conn.cursor()

# Users table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
       password TEXT NOT NULL,
        mobile TEXT NOT NULL  
     )
''')
# cursor.execute(''' ALTER TABLE users ADD COLUMN mobile TEXT''')
cursor.execute("UPDATE users SET mobile = ? WHERE username = ?", ('+9********', '*******'))
# cursor.execute("SELECT username, mobile,password FROM users")
print(cursor.fetchall())
conn.commit()
conn = sqlite3.connect('patients.db')
cursor = conn.cursor()
cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            dob TEXT,
            gender TEXT,
            phone TEXT,
            email TEXT,
            address TEXT,
            diabetes_type TEXT,
            diagnosis_date TEXT,
            comorbidities TEXT,
            medications TEXT,
            allergies TEXT,
            height REAL,
            weight REAL,
            bp TEXT,
            hbA1c REAL,
            fbg REAL,
            ppbg REAL,
            rbs REAL,
            creatinine REAL,
            diet TEXT,
            activity TEXT,
            smoking TEXT,
            alcohol TEXT
        )
    ''')
conn.commit()

cursor.execute("SELECT * FROM patients")
print(cursor.fetchall())
conn = sqlite3.connect('patients.db')
cursor = conn.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS health_trends (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    date TEXT,
    bp TEXT,
    fbg REAL,
    ppbg REAL,
    rbs REAL,
    hbA1c REAL,
    creatinine REAL,
    weight REAL,
    height REAL,
    FOREIGN KEY(patient_id) REFERENCES patients(id)
)
''')
#cursor.execute("ALTER TABLE health_trends ADD COLUMN fbg REAL")
#cursor.execute("ALTER TABLE health_trends ADD COLUMN ppbg REAL")
#cursor.execute("ALTER TABLE health_trends ADD COLUMN rbs REAL")
#cursor.execute("ALTER TABLE health_trends ADD COLUMN hbA1c REAL")
#cursor.execute("ALTER TABLE health_trends ADD COLUMN creatinine REAL")
#cursor.execute("ALTER TABLE health_trends ADD COLUMN weight REAL")
#cursor.execute("ALTER TABLE health_trends ADD COLUMN bp TEXT")
#cursor.execute("ALTER TABLE health_trends ADD COLUMN height REAL")


#cursor.execute("ALTER TABLE health_trends ADD COLUMN bp_systolic INTEGER")
#cursor.execute("ALTER TABLE health_trends ADD COLUMN bp_diastolic INTEGER")
#cursor.execute("SELECT * FROM health_trends")
print(cursor.fetchall())
conn.commit()
conn.close()




