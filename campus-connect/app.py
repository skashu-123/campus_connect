from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    send_from_directory
)

import os
import sqlite3

from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
print("Running app.py from:", __file__)
DATABASE = "database.db"

# ==========================================
# Secret Key
# ==========================================

app.secret_key = "campus_connect_secret_key"

# ==========================================
# Upload Folder
# ==========================================

UPLOAD_FOLDER = "departments"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

import sqlite3

# ==========================================
# Database
# ==========================================

DATABASE = "database.db"

def init_db():

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    # ==========================================
    # Students Table
    # ==========================================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        roll TEXT UNIQUE NOT NULL,
        department TEXT NOT NULL,
        parent_mobile TEXT NOT NULL
    )
    """)

    # ==========================================
    # Attendance Table
    # ==========================================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roll TEXT NOT NULL,
        name TEXT NOT NULL,
        department TEXT NOT NULL,
        regulation TEXT NOT NULL,
        semester TEXT NOT NULL,
        date TEXT NOT NULL,
        status TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ==========================================
# Notification Folder
# ==========================================

NOTIFICATION_FOLDER = "notifications"
os.makedirs(NOTIFICATION_FOLDER, exist_ok=True)

# ==========================================
# PDF Validation
# ==========================================

ALLOWED_EXTENSIONS = {"pdf"}

def allowed_file(filename):
    return "." in filename and \
        filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# ==========================================
# Faculty Login IDs
# ==========================================

faculty_users = {
    "24C41A05C0": "24C41A05C0",
    "24C41A05C01": "24C41A05C01",
    "24C41A05C02": "24C41A05C02",
    "24C41A05C03": "24C41A05C03",
    "24C41A05C04": "24C41A05C04",
    "24C41A05C05": "24C41A05C05"
}

# ==========================================
# CR Login IDs
# ==========================================

cr_users = {
    "24C41A05C0": "24C41A05C0",
    "24C41A05C01": "24C41A05C01",
    "24C41A05C02": "24C41A05C02",
    "24C41A05C03": "24C41A05C03",
    "24C41A05C04": "24C41A05C04",
    "24C41A05C05": "24C41A05C05"
}

# ==========================================
# Home
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")

# ==========================================
# Logout
# ==========================================

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# ==========================================
# Student Portal
# ==========================================

@app.route("/student_portal")
def student_portal():
    return render_template("student_portal.html")

# ==========================================
# Department
# ==========================================

@app.route("/department/<department>")
def department(department):
    return render_template(
        "department.html",
        department=department.upper()
    )

# ==========================================
# Regulation
# ==========================================

@app.route("/regulation/<department>")
def regulation(department):
    return render_template(
        "regulation.html",
        department=department.upper()
    )

# ==========================================
# Semester
# ==========================================

@app.route("/semester/<department>/<regulation>")
def semester(department, regulation):
    return render_template(
        "semester.html",
        department=department.upper(),
        regulation=regulation
    )

# ==========================================
# Subjects Data
# ==========================================

subjects_data = {

    "CSE": {
        "R22": {
            "1-1": [
                "Matrices & Calculus",
                "Engineering Chemistry",
                "Programming for Problem Solving",
                "Basic Electrical Engineering",
                "Computer Aided Engineering Graphics"
            ],
            "1-2": [],
            "2-1": [],
            "2-2": ["Discrete Mathematics",],
            "3-1": [],
            "3-2": [],
            "4-1": [],
            "4-2": []
        },
        "R18": {
            "1-1": [],
            "1-2": [],
            "2-1": [],
            "2-2": [],
            "3-1": [],
            "3-2": [],
            "4-1": [],
            "4-2": []
        }
    },

    "CSM": {"R22": {}, "R18": {}},
    "CSD": {"R22": {}, "R18": {}},
    "CSIT": {"R22": {}, "R18": {}},
    "ECE": {"R22": {}, "R18": {}},
    "EEE": {"R22": {}, "R18": {}},
    "CIVIL": {"R22": {}, "R18": {}},
    "MECH": {"R22": {}, "R18": {}}
}
# ==========================================
# Subjects
# ==========================================

@app.route("/subjects/<department>/<regulation>/<semester>")
def subjects(department, regulation, semester):

    subjects = subjects_data.get(
        department.upper(), {}
    ).get(
        regulation, {}
    ).get(
        semester, []
    )

    return render_template(
        "subjects.html",
        department=department.upper(),
        regulation=regulation,
        semester=semester,
        subjects=subjects
    )


# ==========================================
# Resources
# ==========================================

@app.route("/resources/<department>/<regulation>/<semester>/<subject>")
def resources(department, regulation, semester, subject):

    return render_template(
        "resources.html",
        department=department,
        regulation=regulation,
        semester=semester,
        subject=subject
    )


# ==========================================
# Faculty Login
# ==========================================

@app.route("/faculty_login", methods=["GET", "POST"])
def faculty_login():

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"].strip()

        if username in faculty_users and faculty_users[username] == password:

            session["faculty"] = username
            return redirect(url_for("faculty_dashboard"))

        return render_template(
            "faculty_login.html",
            error="Invalid Faculty ID or Password"
        )

    return render_template("faculty_login.html")


# ==========================================
# Faculty Dashboard
# ==========================================

@app.route("/faculty_dashboard")
def faculty_dashboard():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    return render_template(
        "faculty_dashboard.html",
        username=session["faculty"]
    )


# ==========================================
# CR Login
# ==========================================

@app.route("/cr_login", methods=["GET", "POST"])
def cr_login():

    if request.method == "POST":

        roll = request.form["roll"].strip()
        password = request.form["password"].strip()

        if roll in cr_users and cr_users[roll] == password:

            session["cr"] = roll
            return redirect(url_for("cr_dashboard"))

        return render_template(
            "cr_login.html",
            error="Invalid Roll Number or Password"
        )

    return render_template("cr_login.html")


# ==========================================
# CR Dashboard
# ==========================================

@app.route("/cr_dashboard")
def cr_dashboard():

    if "cr" not in session:
        return redirect(url_for("cr_login"))

    return render_template(
        "cr_dashboard.html",
        username=session["cr"]
    )
# ==========================================
# Upload Notes Page
# ==========================================

@app.route("/upload_notes")
def upload_notes():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    return render_template(
        "upload_notes.html",
        username=session["faculty"]
    )

# ==========================================
# Attendance Page
# ==========================================

@app.route("/attendance")
def attendance():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    return render_template(
        "attendance.html",
        username=session["faculty"],
        students=[]
    )

# ==========================================
# Load Students
# ==========================================

@app.route("/load_students", methods=["POST"])
def load_students():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    department = request.form["department"]
    regulation = request.form["regulation"]
    semester = request.form["semester"]
    date = request.form["date"]

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM students
        WHERE department=?
        ORDER BY roll
        """,
        (department,)
    )

    students = cursor.fetchall()

    conn.close()

    return render_template(
        "attendance.html",
        username=session["faculty"],
        students=students,
        department=department,
        regulation=regulation,
        semester=semester,
        date=date
    )

# ==========================================
# Save Attendance
# ==========================================

@app.route("/save_attendance", methods=["POST"])
def save_attendance():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    department = request.form["department"]
    regulation = request.form["regulation"]
    semester = request.form["semester"]
    date = request.form["date"]

    rolls = request.form.getlist("roll")
    names = request.form.getlist("name")

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    for i in range(len(rolls)):

        status = request.form.get(
            "status_" + rolls[i],
            "Present"
        )

        # ==========================================
        # Check Duplicate Attendance
        # ==========================================

        cursor.execute(
            """
            SELECT id
            FROM attendance
            WHERE roll=? AND date=?
            """,
            (rolls[i], date)
        )

        exists = cursor.fetchone()

        if exists:
            continue

        # ==========================================
        # Save Attendance
        # ==========================================

        cursor.execute(
            """
            INSERT INTO attendance
            (
                roll,
                name,
                department,
                regulation,
                semester,
                date,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                rolls[i],
                names[i],
                department,
                regulation,
                semester,
                date,
                status
            )
        )

        # ==========================================
        # Parent Notification
        # ==========================================

        if status == "Absent":

            cursor.execute(
                """
                SELECT parent_mobile
                FROM students
                WHERE roll=?
                """,
                (rolls[i],)
            )

            parent = cursor.fetchone()

            if parent:

                message = (
                    f"Dear Parent,\n\n"
                    f"Your child {names[i]} ({rolls[i]}) "
                    f"was marked Absent on {date}.\n\n"
                    f"Please contact your child or the college.\n\n"
                    f"Campus Connect"
                )

                cursor.execute(
                    """
                    INSERT INTO notifications
                    (
                        student_name,
                        roll,
                        parent_mobile,
                        date,
                        message
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        names[i],
                        rolls[i],
                        parent[0],
                        date,
                        message
                    )
                )

    conn.commit()
    conn.close()

    return redirect(url_for("view_attendance"))

# ==========================================
# View Attendance
# ==========================================

@app.route("/view_attendance")
def view_attendance():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM attendance
        ORDER BY date DESC, roll ASC
    """)

    records = cursor.fetchall()

    conn.close()

    return render_template(
        "view_attendance.html",
        username=session["faculty"],
        records=records
    )

# ==========================================
# Delete Attendance
# ==========================================

@app.route("/delete_attendance/<int:id>")
def delete_attendance(id):

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM attendance WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("view_attendance"))

# ==========================================
# Attendance Percentage
# ==========================================

@app.route("/attendance_percentage")
def attendance_percentage():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""

    SELECT

    roll,
    name,
    department,

    SUM(CASE
        WHEN status='Present'
        THEN 1
        ELSE 0
    END) AS present,

    SUM(CASE
        WHEN status='Absent'
        THEN 1
        ELSE 0
    END) AS absent,

    COUNT(*) AS total

    FROM attendance

    GROUP BY roll,name,department

    ORDER BY roll

    """)

    students = cursor.fetchall()

    conn.close()

    return render_template(

        "attendance_percentage.html",

        username=session["faculty"],

        students=students

    )

# ==========================================
# Student Attendance Search
# ==========================================

@app.route("/student_attendance")
def student_attendance():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    return render_template(
        "student_attendance.html",
        username=session["faculty"]
    )


# ==========================================
# Search Student Attendance
# ==========================================

@app.route("/search_student_attendance", methods=["POST"])
def search_student_attendance():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    roll = request.form["roll"].strip()

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM attendance

        WHERE roll=?

        ORDER BY date DESC

    """, (roll,))

    records = cursor.fetchall()

    present = 0
    absent = 0

    for record in records:

        if record["status"] == "Present":
            present += 1
        else:
            absent += 1

    total = present + absent

    percentage = 0

    if total > 0:
        percentage = round((present / total) * 100, 2)

    conn.close()

    return render_template(

        "student_attendance.html",

        username=session["faculty"],

        records=records,

        roll=roll,

        present=present,

        absent=absent,

        total=total,

        percentage=percentage

    )

# ==========================================
# Student Database
# ==========================================

@app.route("/student_database")
def student_database():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM students
        ORDER BY id DESC
    """)

    students = cursor.fetchall()

    conn.close()

    return render_template(
        "student_database.html",
        username=session["faculty"],
        students=students
    )

# ==========================================
# Save Student
# ==========================================

@app.route("/save_student", methods=["POST"])
def save_student():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    name = request.form["name"]
    roll = request.form["roll"]
    department = request.form["department"]
    parent_mobile = request.form["parent_mobile"]

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO students
        (name, roll, department, parent_mobile)
        VALUES (?, ?, ?, ?)
        """,
        (name, roll, department, parent_mobile)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("student_database"))

# ==========================================
# Delete Student
# ==========================================

@app.route("/delete_student/<int:id>")
def delete_student(id):

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("student_database"))

# ==========================================
# Edit Student
# ==========================================

@app.route("/edit_student/<int:id>")
def edit_student(id):

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    )

    student = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_student.html",
        username=session["faculty"],
        student=student
    )

# ==========================================
# Update Student
# ==========================================

@app.route("/update_student/<int:id>", methods=["POST"])
def update_student(id):

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute("""

    UPDATE students

    SET

    name=?,
    roll=?,
    department=?,
    parent_mobile=?

    WHERE id=?

    """,(

    request.form["name"],
    request.form["roll"],
    request.form["department"],
    request.form["parent_mobile"],
    id

    ))

    conn.commit()

    conn.close()

    return redirect(url_for("student_database"))

# ==========================================
# Upload PDF
# ==========================================

@app.route("/upload_pdf", methods=["POST"])
def upload_pdf():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    if "pdf" not in request.files:
        return "<h2>No PDF Selected</h2>"

    pdf = request.files["pdf"]

    if pdf.filename == "":
        return "<h2>Please Select PDF</h2>"

    if not allowed_file(pdf.filename):
        return "<h2 style='color:red;'>Only PDF files are allowed.</h2>"

    department = request.form["department"]
    regulation = request.form["regulation"]
    semester = request.form["semester"]
    subject = request.form["subject"]
    category = request.form["category"]
    unit = request.form["unit"]

    folder = os.path.join(
        app.config["UPLOAD_FOLDER"],
        department,
        regulation,
        semester,
        subject,
        category
    )

    os.makedirs(folder, exist_ok=True)

    # Notes will be saved as Unit-1.pdf, Unit-2.pdf...
    if category == "Notes":
        filename = unit + ".pdf"
    else:
        filename = secure_filename(pdf.filename)

    pdf.save(os.path.join(folder, filename))

    return """
    <h2 style='color:green;text-align:center;margin-top:50px;'>
        ✅ PDF Uploaded Successfully
    </h2>

    <center>
        <br>
        <a href="/faculty_dashboard"
        style="
        text-decoration:none;
        background:#0d6efd;
        color:white;
        padding:12px 25px;
        border-radius:8px;">
        Upload Another PDF
        </a>
    </center>
    """
# ==========================================
# Uploaded Files
# ==========================================

@app.route("/uploaded_files")
def uploaded_files():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    files = []

    for root, dirs, filenames in os.walk(app.config["UPLOAD_FOLDER"]):

        for filename in filenames:

            if filename.endswith(".pdf"):

                relative = os.path.relpath(root, app.config["UPLOAD_FOLDER"])
                parts = relative.split(os.sep)

                if len(parts) >= 5:

                    files.append({

                        "department": parts[0],
                        "regulation": parts[1],
                        "semester": parts[2],
                        "subject": parts[3],
                        "category": parts[4],
                        "name": filename,
                        "path": os.path.join(root, filename)

                    })

    return render_template(
        "uploaded_files.html",
        files=files
    )

# ==========================================
# Delete PDF
# ==========================================

@app.route("/delete_pdf")
def delete_pdf():

    if "faculty" not in session:
        return redirect(url_for("faculty_login"))

    filepath = request.args.get("path")

    if filepath and os.path.exists(filepath):
        os.remove(filepath)

    return redirect(url_for("uploaded_files"))
# ==========================================
# Files Page
# ==========================================

@app.route("/files/<department>/<regulation>/<semester>/<subject>/<category>")
def files(department, regulation, semester, subject, category):

    folder = os.path.join(
        app.config["UPLOAD_FOLDER"],
        department,
        regulation,
        semester,
        subject,
        category
    )

    pdfs = []

    if os.path.exists(folder):
        pdfs = sorted(os.listdir(folder))

    return render_template(
        "files.html",
        department=department,
        regulation=regulation,
        semester=semester,
        subject=subject,
        category=category,
        pdfs=pdfs
    )


# ==========================================
# View / Download PDF
# ==========================================

@app.route("/download/<department>/<regulation>/<semester>/<subject>/<category>/<filename>")
def download_pdf(department, regulation, semester, subject, category, filename):

    folder = os.path.join(
        app.config["UPLOAD_FOLDER"],
        department,
        regulation,
        semester,
        subject,
        category
    )

    filepath = os.path.join(folder, filename)

    if not os.path.exists(filepath):
        return "<h2 style='text-align:center;color:red;'>File Not Found!</h2>"

    # View PDF
    if request.args.get("view"):
        return send_from_directory(
            folder,
            filename,
            as_attachment=False
        )

    # Download PDF
    return send_from_directory(
        folder,
        filename,
        as_attachment=True
    )


# ==========================================
# Custom 404 Error
# ==========================================

@app.errorhandler(404)
def page_not_found(error):

    return """
    <center style="font-family:Arial;margin-top:100px;">
        <h1>404 - Page Not Found</h1>
        <p>The page you requested does not exist.</p>
        <br>
        <a href="/" style="
            background:#0d6efd;
            color:white;
            padding:12px 25px;
            text-decoration:none;
            border-radius:8px;">
            Go Home
        </a>
    </center>
    """, 404


# ==========================================
# Run Application
# ==========================================

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)