from flask import Flask, render_template, request, redirect, url_for, flash,session
import sqlite3
from twilio.rest import Client
import random
from datetime import datetime

app = Flask(__name__)
# Twilio credentials
account_sid = '*****************************'
auth_token = '*********************************'
twilio_number = '*************'

client = Client(account_sid, auth_token)

app.secret_key = 'your_secret_key'
DATABASE = 'patients.db'

# Helper to check credentials
def check_user(username, password):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
    user = cursor.fetchone()
    conn.close()
    return user

# Helper to register user
def register_user(username, password,mobile):
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, password, mobile) VALUES (?, ?, ?)", (username, password, mobile))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False
    

    

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        print("DEBUG: Attempting login for:", username)

        user = check_user(username, password)
        if user:
            session['pre_otp_user'] = username

            # Fetch phone number
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            cursor.execute("SELECT mobile FROM users WHERE username = ?", (username,))
            phone_row = cursor.fetchone()
            conn.close()

            if not phone_row:
                flash("Phone number not found.")
                return redirect(url_for('login'))

            phone = phone_row[0]
            print("DEBUG: Phone number fetched =", phone)

            if not phone:
                flash("Phone number is empty. Contact admin.")
                return redirect(url_for('login'))

            if not phone.startswith('+'):
                flash("Phone number must include country code (e.g., +91).")
                return redirect(url_for('login'))

            # Generate and store OTP
            otp = str(random.randint(100000, 999999))
            session['otp'] = otp

            # Send OTP via Twilio
            try:
                client.messages.create(
                    body=f"Your OTP is: {otp}",
                    from_=twilio_number,
                    to=phone
                )
            
                return redirect(url_for('verify_otp'))
            except Exception as e:
                flash(f"OTP sending failed: {e}")
                print("DEBUG: Twilio Exception =", e)
                return redirect(url_for('login'))
        else:
            flash('Invalid username or password.')
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/verify_otp', methods=['GET', 'POST'])
def verify_otp():
    if 'pre_otp_user' not in session:
        flash("Session expired. Please login again.")
        return redirect(url_for('login'))

    if request.method == 'POST':
        entered_otp = request.form['otp']
        if entered_otp == session.get('otp'):
            session['username'] = session.pop('pre_otp_user')  # final login
            session.pop('otp', None)
        
            return redirect(url_for('emr'))
        else:
            flash("Invalid OTP. Try again.")
            return redirect(url_for('verify_otp'))

    return render_template('verify_otp.html')
@app.route('/resend_otp', methods=['POST'])
def resend_otp():
    if 'pre_otp_user' not in session:
        flash("Session expired. Please login again.")
        return redirect(url_for('login'))

    username = session['pre_otp_user']

    # Fetch phone number
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT mobile FROM users WHERE username = ?", (username,))
    phone_row = cursor.fetchone()
    conn.close()

    if not phone_row:
        flash("Phone number not found.")
        return redirect(url_for('login'))

    phone = phone_row[0]
    if not phone.startswith('+'):
        phone = '+91' + phone  # fallback if needed

    # Generate new OTP
    otp = str(random.randint(100000, 999999))
    session['otp'] = otp

    try:
        client.messages.create(
            body=f"Your OTP is: {otp}",
            from_=twilio_number,
            to=phone
        )
        flash("A new OTP has been sent to your phone.")
    except Exception as e:
        flash(f"Failed to resend OTP: {e}")

    return redirect(url_for('verify_otp'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        mobile = request.form['mobile']

        if password != confirm_password:
            flash('Passwords do not match. Please try again.')
            return redirect(url_for('register'))

        # Auto-fix mobile format if needed
        if not mobile.startswith('+'):
            mobile = '+91' + mobile

        if register_user(username, password, mobile):
            flash('Registration successful! Please login.')
            return redirect(url_for('login'))
        else:
            flash('Username already exists. Try another.')
            return redirect(url_for('register'))

    return render_template('register.html')

@app.route('/emr')
def emr():
    if 'username' not in session:
        flash('Please login first.')
        return redirect(url_for('login'))

    username = session['username']

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('SELECT id, name FROM patients')
    patients = cursor.fetchall()
    conn.close()

    patient_count = len(patients)

    return render_template('emr.html', username=username, patients=patients, patient_count=patient_count)


@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('You have been logged out.')
    return redirect(url_for('login'))
@app.route('/add_patient', methods=['GET', 'POST'])
def add_patient():
    if request.method == 'POST':
        # 1. Collect patient personal + clinical info
        patient_data = (
            request.form['name'],
            request.form['dob'],
            request.form['gender'],
            request.form['phone'],
            request.form['email'],
            request.form['address'],
            request.form['diabetes_type'],
            request.form['diagnosis_date'],
            request.form['comorbidities'],
            request.form['medications'],
            request.form['allergies'],
            request.form['height'],
            request.form['weight'],
            request.form['bp'],
            request.form['bp_systolic'],
            request.form['bp_diastolic'],
            request.form['hbA1c'],
            request.form['fbg'],
            request.form['ppbg'],
            request.form['rbs'],
            request.form['creatinine'],
            request.form['diet'],
            request.form['activity'],
            request.form['smoking'],
            request.form['alcohol']
        )

        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()

        # 2. Insert into patients table
        c.execute('''
            INSERT INTO patients (
                name, dob, gender, phone, email, address,
                diabetes_type, diagnosis_date, comorbidities, medications, allergies,
                height, weight, bp,bp_systolic, bp_diastolic, hbA1c, fbg, ppbg, rbs, creatinine,
                diet, activity, smoking, alcohol
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ''', patient_data)

        # 3. Get the patient_id of the newly inserted patient
        new_patient_id = c.lastrowid

        # 4. Get vitals and date from form
        date = request.form['date']  # From input[type="date"]
        bp = request.form['bp']
        fbg = request.form['fbg']
        ppbg = request.form['ppbg']
        rbs = request.form['rbs']
        hbA1c = request.form['hbA1c']
        creatinine = request.form['creatinine']
        weight = request.form['weight']
        height = request.form['height']

        # 5. Insert vitals into health_trends
        c.execute('''
            INSERT INTO health_trends (
                patient_id, date, bp_systolic, bp_diastolic, fbg, ppbg, rbs, hbA1c, creatinine, weight, height
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?,?,?)
        ''', (
            new_patient_id, date, bp_systolic, bp_diastolic, fbg, ppbg, rbs, hbA1c, creatinine, weight, height
        ))

        conn.commit()
        conn.close()
        flash("Patient and initial vitals added successfully!", "success")
        return redirect(url_for('add_patient'))

    # GET method: render form
    return render_template('add_patient.html')


@app.route('/patient_detail/<int:patient_id>')
@app.route('/patient/<int:patient_id>', methods=['GET', 'POST'])
def patient_detail(patient_id):
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # Patient info
    c.execute("SELECT * FROM patients WHERE id = ?", (patient_id,))
    patient_row = c.fetchone()
    if not patient_row:
        flash("Patient not found.")
        return redirect(url_for('emr'))
    patient = dict(patient_row)

    # Age
    dob = patient.get("dob")
    age = None
    if dob:
        try:
            birthdate = datetime.strptime(dob, "%Y-%m-%d")
            today = datetime.today()
            age = today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))
        except:
            age = "Invalid DOB"

    # Vitals
    latest_vitals = {
        "Blood Pressure": patient.get("bp", "N/A"),
        "Blood Sugar Fasting": patient.get("fbg", "N/A"),
        "Blood Sugar Postprandial": patient.get("ppbg", "N/A"),
        "Random Blood Sugar": patient.get("rbs", "N/A"),
        "HbA1c": patient.get("hbA1c", "N/A"),
        "Creatinine": patient.get("creatinine", "N/A"),
        "Weight (kg)": patient.get("weight", "N/A"),
    }

    # BMI
    try:
        h = float(patient.get("height", 0)) / 100
        w = float(patient.get("weight", 0))
        bmi = round(w / (h ** 2), 1) if h > 0 else "N/A"
    except:
        bmi = "N/A"
    latest_vitals["BMI"] = bmi

    # Filter time period
    selected_filter = request.args.get("filter", "all")
    date_limit = {
        "3m": "date >= DATE('now', '-3 months')",
        "6m": "date >= DATE('now', '-6 months')",
        "1y": "date >= DATE('now', '-1 year')",
        "all": "1=1"
    }.get(selected_filter, "1=1")

    # Health trends
    c.execute(f"SELECT * FROM health_trends WHERE patient_id = ? AND {date_limit} ORDER BY date", (patient_id,))
    trend_rows = c.fetchall()

    trends = {}
    for row in trend_rows:
        date = row["date"]

        # Add BMI calculation
        weight = row["weight"] if "weight" in row.keys() else None
        height = row["height"] if "height" in row.keys() else None
        bmi = None
        if weight and height and height > 0:
            try:
                height_m = height / 100
                bmi = round(weight / (height_m ** 2), 1)
            except:
                bmi = None

        # Initialize trends for regular fields
        for field in ["fbg", "ppbg", "rbs", "hbA1c", "creatinine"]:
            if field not in trends:
                trends[field] = {"labels": [], "values": []}
            if field in row.keys() and row[field] is not None:
                trends[field]["labels"].append(date)
                trends[field]["values"].append(row[field])

        # Combined Blood Pressure Chart
        if "Blood Pressure" not in trends:
            trends["Blood Pressure"] = {
                "labels": [],
                "values": [],
                "systolic": [],
                "diastolic": []
            }

        if row["bp_systolic"] is not None and row["bp_diastolic"] is not None:
            trends["Blood Pressure"]["labels"].append(date)
            trends["Blood Pressure"]["systolic"].append(row["bp_systolic"])
            trends["Blood Pressure"]["diastolic"].append(row["bp_diastolic"])

        # Add BMI trend
        if "BMI" not in trends:
            trends["BMI"] = {"labels": [], "values": []}
        if bmi is not None:
            trends["BMI"]["labels"].append(date)
            trends["BMI"]["values"].append(bmi)

    return render_template("patient_details.html", patient=patient, age=age, latest_vitals=latest_vitals, trends=trends, selected_filter=selected_filter)

@app.route('/update_patient/<int:patient_id>', methods=['GET', 'POST'])
def update_patient(patient_id):
    if 'username' not in session:
        flash('Please login first.')
        return redirect(url_for('login'))

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Validate patient exists
    cursor.execute("SELECT * FROM patients WHERE id = ?", (patient_id,))
    patient = cursor.fetchone()
    if not patient:
        flash("Patient not found.")
        return redirect(url_for('emr'))

    # Fetch latest vitals
    cursor.execute("SELECT * FROM health_trends WHERE patient_id = ? ORDER BY date DESC LIMIT 1", (patient_id,))
    latest = cursor.fetchone()
    latest_vitals = dict(latest) if latest else {}

    if request.method == 'POST':
        form = request.form
        date = form['date'] or datetime.today().strftime('%Y-%m-%d')

        # Get vitals from form
        bp_systolic = form.get('bp_systolic')
        bp_diastolic = form.get('bp_diastolic')
        fbg = form.get('fbg')
        ppbg = form.get('ppbg')
        rbs = form.get('rbs')
        hbA1c = form.get('hbA1c')
        creatinine = form.get('creatinine')
        weight = form.get('weight')
        height = form.get('height')

        # Insert into health_trends using column-based format
        cursor.execute('''
            INSERT INTO health_trends (
                patient_id, date, bp_systolic, bp_diastolic, fbg, ppbg, rbs, hbA1c, creatinine, weight, height
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            patient_id, date, bp_systolic, bp_diastolic, fbg, ppbg, rbs, hbA1c, creatinine, weight, height
        ))

        conn.commit()
        conn.close()
        flash("Vitals successfully updated for patient.")
        return redirect(url_for('patient_detail', patient_id=patient_id))

    conn.close()
    return render_template(
        'update_patient.html',
        patient=patient,
        latest_vitals=latest_vitals,
        today=datetime.today().date()
    )

@app.route('/add_trends', methods=['GET', 'POST'])
def add_trends():
    conn = sqlite3.connect('patients.db')
    cursor = conn.cursor()

    # Get all patients to show in dropdown
    cursor.execute("SELECT id, name FROM patients")
    patients = cursor.fetchall()

    if request.method == 'POST':
        patient_id = request.form['patient_id']
        date = request.form['date']
        measurement = request.form['measurement']
        value = request.form['value']

        cursor.execute('''
            INSERT INTO health_trends (patient_id, date, measurement, value)
            VALUES (?, ?, ?, ?)
        ''', (patient_id, date, measurement, value))
        conn.commit()
        conn.close()
        return render_template('add_trends.html', patients=patients, message="✅ Health trend added successfully.")

    conn.close()
    return render_template('add_trends.html', patients=patients)


if __name__ == '__main__':

    app.run(debug=True)
