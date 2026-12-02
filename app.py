from flask import Flask, render_template,request,redirect,session,flash
import mysql.connector
import os

from dotenv import load_dotenv

load_dotenv()

app=Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.getenv("DB_PASSWORD"),
    database="student_management"
)

def login_required():
    if not session.get("admin_logged_in"):
        return redirect("/admin_login")
    return None

@app.after_request
def add_no_cache(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"

    return response

@app.route("/admin")
def admin():

    check = login_required()

    if check:
        return check

    cursor = db.cursor()

    # Total Students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Total Batches
    cursor.execute("SELECT COUNT(*) FROM batches")
    total_batches = cursor.fetchone()[0]

    # Total Tests
    cursor.execute("SELECT COUNT(*) FROM grades")
    total_tests = cursor.fetchone()[0]

    # Total Projects
    cursor.execute("SELECT COUNT(*) FROM projects")
    total_projects = cursor.fetchone()[0]

    # Total Certifications
    cursor.execute("SELECT COUNT(*) FROM certifications")
    total_certifications = cursor.fetchone()[0]

    # Recent Students
    cursor.execute("""
        SELECT *
        FROM students
        ORDER BY id DESC
        LIMIT 5
    """)

    recent_students = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/home.html",
        total_students=total_students,
        total_batches=total_batches,
        total_tests=total_tests,
        total_projects=total_projects,
        total_certifications=total_certifications,
        recent_students=recent_students
    )



@app.route("/student_login", methods=["GET", "POST"])
def student_login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        cursor = db.cursor()

        sql = """
        SELECT * FROM students
        WHERE email = %s AND password = %s
        """

        cursor.execute(sql, (email, password))
        student = cursor.fetchone()

        cursor.close()

        if student:
            session["student_logged_in"] = True
            session["student_id"] = student[0]
            return redirect("/student_dashboard")

        flash("Invalid email or password!", "danger")
        return redirect("/student_login")

    return render_template("student/student_login.html")



@app.route("/")
def website_home():
    return render_template("website/website.html")


@app.route("/about")
def about():
    return render_template("website/about.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        subject = request.form["subject"]
        message = request.form["message"]

        cursor = db.cursor()

        sql = """
        INSERT INTO messages (name, email, subject, message)
        VALUES (%s, %s, %s, %s)
        """

        values = (name, email, subject, message)

        cursor.execute(sql, values)
        db.commit()

        cursor.close()

        flash("Message sent successfully!", "success")
        return redirect("/contact")

    return render_template("website/contact.html")


@app.route("/students")
def students():

    check = login_required()

    if check:
        return check

    search = request.args.get("search", "")

    cursor = db.cursor()

    if search:
        sql = """
        SELECT * FROM students
        WHERE name LIKE %s
        OR email LIKE %s
        OR phone LIKE %s
        OR course LIKE %s
        """

        value = "%" + search + "%"

        cursor.execute(sql, (value, value, value, value))

    else:
        cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/students.html",
        students=students,
        search=search
    )

@app.route("/add_student", methods=["GET", "POST"])
def add_student():

    check = login_required()

    if check:
        return check

    cursor = db.cursor()

    if request.method == "POST":

        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        course = request.form.get("course")
        password = request.form.get("password")
        dob = request.form.get("dob")
        gender = request.form.get("gender")
        bio = request.form.get("bio")
        batch_id = request.form.get("batch_id")

        if dob == "":
            dob = None

        cursor.execute("""
            INSERT INTO students
            (name, email, phone, course, password, dob, gender, bio, batch_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            name,
            email,
            phone,
            course,
            password,
            dob,
            gender,
            bio,
            batch_id
        ))

        db.commit()
        cursor.close()

        # Student add kelyanantar tyach batch details var redirect
        if batch_id:
            return redirect("/batch_details/" + str(batch_id))

        return redirect("/students")

    # URL madhun batch_id gheto
    selected_batch_id = request.args.get("batch_id")

    cursor.execute("""
        SELECT id, batch_name
        FROM batches
        ORDER BY batch_name
    """)

    batches = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/add_student.html",
        batches=batches,
        selected_batch_id=selected_batch_id
    )


@app.route("/edit_student/<int:id>",methods=["GET", "POST"])
def edit_student(id):

    check = login_required()

    if check:
        return check

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        course = request.form["course"]
        
        cursor = db.cursor()

        sql = """ 
        UPDATE students SET name = %s, email = %s, phone = %s, course = %s
        WHERE id = %s
        """
        values = (name, email, phone, course, id)

        cursor.execute(sql, values)

        db.commit()

        cursor.close()

        return redirect("/students")

    cursor = db.cursor()

    cursor.execute("SELECT * FROM students WHERE id = %s", (id,))

    student = cursor.fetchone()

    cursor.close()

    return render_template("admin/edit_student.html", student=student)


@app.route("/delete_student/<int:id>")
def delete_student(id):

    check = login_required()

    if check:
        return check

    cursor = db.cursor()

    cursor.execute("DELETE FROM students WHERE id = %s", (id,))

    db.commit()

    cursor.close()

    return redirect("/students")


@app.route("/courses")
def courses():
    check = login_required()
    if check:
        return check

    cursor = db.cursor()
    cursor.execute("SELECT * FROM courses ORDER BY id DESC")
    courses = cursor.fetchall()
    cursor.close()

    return render_template("admin/courses.html", courses=courses)


@app.route("/add_course", methods=["GET", "POST"])
def add_course():
    check = login_required()
    if check:
        return check

    if request.method == "POST":
        course_name = request.form["course_name"]
        duration = request.form["duration"]
        description = request.form["description"]

        cursor = db.cursor()

        sql = """
        INSERT INTO courses (course_name, duration, description)
        VALUES (%s, %s, %s)
        """

        values = (course_name, duration, description)

        cursor.execute(sql, values)
        db.commit()
        cursor.close()

        return redirect("/courses")

    return render_template("admin/add_course.html")


@app.route("/edit_course/<int:id>", methods=["GET", "POST"])
def edit_course(id):
    check = login_required()
    if check:
        return check

    if request.method == "POST":
        course_name = request.form["course_name"]
        duration = request.form["duration"]
        description = request.form["description"]

        cursor = db.cursor()

        sql = """
        UPDATE courses
        SET course_name = %s,
            duration = %s,
            description = %s
        WHERE id = %s
        """

        values = (course_name, duration, description, id)

        cursor.execute(sql, values)
        db.commit()
        cursor.close()

        return redirect("/courses")

    cursor = db.cursor()
    cursor.execute("SELECT * FROM courses WHERE id = %s", (id,))
    course = cursor.fetchone()
    cursor.close()

    return render_template("admin/edit_course.html", course=course)


@app.route("/delete_course/<int:id>")
def delete_course(id):
    check = login_required()
    if check:
        return check

    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM courses WHERE id = %s",
        (id,)
    )

    db.commit()
    cursor.close()

    return redirect("/courses")


@app.route("/messages")
def messages():
    check = login_required()
    if check:
        return check

    cursor = db.cursor()

    cursor.execute("""
        SELECT * FROM messages
        ORDER BY id DESC
    """)

    messages = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/messages.html",
        messages=messages
    )



# python
@app.route("/update_message_status/<int:id>/<status>")
def update_message_status(id, status):

    check = login_required()

    if check:
        return check

    if status not in ["Confirmed", "Rejected"]:
        return redirect("/messages")

    cursor = db.cursor()

    cursor.execute("""
        UPDATE messages
        SET status = %s
        WHERE id = %s
    """, (status, id))

    db.commit()
    cursor.close()

    return redirect("/messages")




@app.route("/projects")
def projects():
    check = login_required()
    if check:
        return check

    cursor = db.cursor()

    cursor.execute("""
        SELECT projects.id,
               students.name,
               projects.project_name,
               projects.technology,
               projects.description,
               projects.deadline,
               projects.score,
               projects.submission
        FROM projects
        LEFT JOIN students
        ON projects.student_id = students.id
        ORDER BY projects.id DESC
    """)

    projects = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/projects.html",
        projects=projects
    )


@app.route("/certifications")
def certifications():
    check = login_required()
    if check:
        return check

    cursor = db.cursor()

    cursor.execute("""
        SELECT certifications.id,
               certifications.student_id,
               certifications.certificate_name,
               certifications.technology,
               certifications.issue_date,
               certifications.certificate_link
        FROM certifications
        ORDER BY certifications.id DESC
    """)

    certifications = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/certifications.html",
        certifications=certifications
    )


@app.route("/add_certification", methods=["GET", "POST"])
def add_certification():
    check = login_required()
    if check:
        return check

    cursor = db.cursor()

    if request.method == "POST":
        certificate_name = request.form["certificate_name"]
        technology = request.form["technology"]
        issue_date = request.form["issue_date"]
        certificate_link = request.form["certificate_link"]

        if issue_date == "":
            issue_date = None

        sql = """
            INSERT INTO certifications
            (student_id, certificate_name, technology, issue_date, certificate_link)
            VALUES (NULL, %s, %s, %s, %s)
        """

        cursor.execute(sql, (
            certificate_name,
            technology,
            issue_date,
            certificate_link
        ))

        db.commit()
        cursor.close()

        return redirect("/certifications")

    cursor.close()

    return render_template(
        "admin/add_certification.html"
    )


@app.route("/add_grade", methods=["GET", "POST"])
def add_grade():

    check = login_required()
    if check:
        return check

    cursor = db.cursor()

    if request.method == "POST":

        student_id = request.form["student_id"]
        subject = request.form["subject"]
        exam_type = request.form["exam_type"]
        marks = float(request.form["marks"])
        total_marks = float(request.form["total_marks"])

        # Calculate percentage
        percentage = (marks / total_marks) * 100

        # Calculate grade automatically
        if percentage >= 90:
            grade = "A+"
        elif percentage >= 80:
            grade = "A"
        elif percentage >= 70:
            grade = "B+"
        elif percentage >= 60:
            grade = "B"
        elif percentage >= 50:
            grade = "C"
        elif percentage >= 40:
            grade = "D"
        else:
            grade = "F"

        sql = """
            INSERT INTO grades
            (student_id, subject, exam_type, marks, total_marks, grade)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        cursor.execute(sql, (
            student_id,
            subject,
            exam_type,
            marks,
            total_marks,
            grade
        ))

        db.commit()
        cursor.close()

        return redirect("/grades")

    cursor.execute("""
        SELECT id, name
        FROM students
        ORDER BY name
    """)

    students = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/add_grade.html",
        students=students
    )


@app.route("/grades")
def grades():

    check = login_required()
    if check:
        return check

    cursor = db.cursor()

    cursor.execute("""
        SELECT grades.id,
               students.name,
               grades.subject,
               grades.exam_type,
               grades.marks,
               grades.total_marks,
               grades.grade
        FROM grades
        JOIN students
        ON grades.student_id = students.id
        ORDER BY grades.id DESC
    """)

    grades = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/grades.html",
        grades=grades
    )


@app.route("/add_project", methods=["GET", "POST"])
def add_project():
    check = login_required()
    if check:
        return check

    cursor = db.cursor()

    if request.method == "POST":
        assign_to = request.form["assign_to"]
        project_name = request.form["project_name"]
        technology = request.form["technology"]
        description = request.form["description"]
        deadline = request.form["deadline"]
        score = request.form["score"]

        if assign_to == "all":
            student_id = None
        else:
            student_id = assign_to

        sql = """
            INSERT INTO projects
            (student_id, project_name, technology, description, deadline, score)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        cursor.execute(sql, (
            student_id,
            project_name,
            technology,
            description,
            deadline,
            score
        ))

        db.commit()
        cursor.close()

        return redirect("/projects")

    cursor.execute("""
        SELECT id, name
        FROM students
        ORDER BY name
    """)

    students = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/add_project.html",
        students=students
    )



@app.route("/reports")
def reports():

    check = login_required()

    if check:
        return check

    cursor = db.cursor()

    # Total Students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Total Batches
    cursor.execute("SELECT COUNT(*) FROM batches")
    total_batches = cursor.fetchone()[0]

    # Total Tests
    cursor.execute("SELECT COUNT(*) FROM grades")
    total_tests = cursor.fetchone()[0]

    # Total Projects
    cursor.execute("SELECT COUNT(*) FROM projects")
    total_projects = cursor.fetchone()[0]

    # Total Certifications
    cursor.execute("SELECT COUNT(*) FROM certifications")
    total_certifications = cursor.fetchone()[0]

    # Attendance
    cursor.execute("SELECT COUNT(*) FROM attendance")
    total_attendance = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE status = 'Present'
    """)
    present_attendance = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE status = 'Absent'
    """)
    absent_attendance = cursor.fetchone()[0]

    # Student-wise Attendance
    cursor.execute("""
        SELECT students.name,
               COUNT(attendance.id) AS total,
               SUM(
                   CASE
                       WHEN attendance.status = 'Present'
                       THEN 1
                       ELSE 0
                   END
               ) AS present
        FROM students
        LEFT JOIN attendance
        ON students.id = attendance.student_id
        GROUP BY students.id, students.name
        ORDER BY students.name
    """)

    student_attendance = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/reports.html",
        total_students=total_students,
        total_batches=total_batches,
        total_tests=total_tests,
        total_projects=total_projects,
        total_certifications=total_certifications,
        total_attendance=total_attendance,
        present_attendance=present_attendance,
        absent_attendance=absent_attendance,
        student_attendance=student_attendance
    )



@app.route("/settings", methods=["GET", "POST"])
def settings():
    check = login_required()
    if check:
        return check

    if request.method == "POST":
        institute_name = request.form["institute_name"]
        email = request.form["email"]
        phone = request.form["phone"]
        address = request.form["address"]

        cursor = db.cursor()

        sql = """
        UPDATE settings
        SET institute_name = %s,
            email = %s,
            phone = %s,
            address = %s
        WHERE id = 1
        """

        values = (institute_name, email, phone, address)

        cursor.execute(sql, values)
        db.commit()
        cursor.close()

        return redirect("/settings")

    cursor = db.cursor()

    cursor.execute("SELECT * FROM settings WHERE id = 1")
    setting = cursor.fetchone()

    cursor.close()

    return render_template(
        "admin/settings.html",
        setting=setting
    )


@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        cursor = db.cursor()

        sql = """
        SELECT * FROM admin
        WHERE username = %s AND password = %s
        """

        cursor.execute(sql, (username, password))

        admin = cursor.fetchone()

        cursor.close()

        if admin:
            session["admin_logged_in"] = True
            return redirect("/admin")

        flash("Invalid username or password!", "danger")
        return redirect("/admin_login")


    return render_template("admin/admin_login.html")



@app.route("/logout")
def logout():

    session.clear()

    return redirect("/admin_login")



@app.route("/attendance")
def attendance():
    check = login_required()
    if check:
        return check

    cursor = db.cursor()

    # Get students
    cursor.execute("""
        SELECT students.id, students.name
        FROM students
        ORDER BY students.name
    """)
    students = cursor.fetchall()

    # Get attendance records with student name
    cursor.execute("""
        SELECT attendance.id,
               students.name,
               attendance.attendance_date,
               attendance.status
        FROM attendance
        JOIN students
        ON attendance.student_id = students.id
        ORDER BY attendance.attendance_date DESC,
                 attendance.id DESC
    """)
    attendance_records = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/attendance.html",
        students=students,
        attendance_records=attendance_records
    )



@app.route("/attendance/mark", methods=["POST"])
def mark_attendance():
    check = login_required()
    if check:
        return check

    student_id = request.form["student_id"]
    attendance_date = request.form["attendance_date"]
    status = request.form["status"]

    cursor = db.cursor()

    sql = """
        INSERT INTO attendance (student_id, attendance_date, status)
        VALUES (%s, %s, %s)
    """

    values = (student_id, attendance_date, status)

    cursor.execute(sql, values)
    db.commit()
    cursor.close()

    return redirect("/attendance")



@app.route("/student_dashboard")
def student_dashboard():

    if not session.get("student_logged_in"):
        return redirect("/student_login")

    student_id = session.get("student_id")

    cursor = db.cursor()

    cursor.execute("""
    SELECT students.name,
           students.course,
           batches.batch_name
    FROM students
    LEFT JOIN batches
    ON students.batch_id = batches.id
    WHERE students.id = %s
    """, (student_id,))

    student = cursor.fetchone()

    # Attendance
    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE student_id = %s
    """, (student_id,))

    total_attendance = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE student_id = %s
        AND status = 'Present'
    """, (student_id,))

    present_attendance = cursor.fetchone()[0]

    if total_attendance > 0:
        attendance_percentage = round(
            (present_attendance / total_attendance) * 100, 2
        )
    else:
        attendance_percentage = 0


        # Tests
    cursor.execute("""
        SELECT COUNT(*)
        FROM grades
        WHERE student_id = %s
    """, (student_id,))

    total_tests = cursor.fetchone()[0]

    # Projects
    cursor.execute("""
        SELECT COUNT(*)
        FROM projects
        WHERE student_id = %s
    """, (student_id,))

    total_projects = cursor.fetchone()[0]

    # Projects
    cursor.execute("""
        SELECT COUNT(*)
        FROM projects
        WHERE student_id = %s
    """, (student_id,))

    total_projects = cursor.fetchone()[0]

    cursor.close()

    return render_template(
        "student/student_dashboard.html",
        student=student,
        attendance_percentage=attendance_percentage,
        total_tests=total_tests,
        total_projects=total_projects
    )


@app.route("/student_profile", methods=["GET", "POST"])
def student_profile():

    if not session.get("student_logged_in"):
        return redirect("/student_login")

    student_id = session.get("student_id")

    cursor = db.cursor()

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        course = request.form["course"]
        dob = request.form["dob"]
        gender = request.form["gender"]
        bio = request.form["bio"]

        if dob == "":
            dob = None

        sql = """
            UPDATE students
            SET name = %s,
                email = %s,
                phone = %s,
                course = %s,
                dob = %s,
                gender = %s,
                bio = %s
            WHERE id = %s
        """

        cursor.execute(
            sql,
            (name, email, phone, course, dob, gender, bio, student_id)
        )

        db.commit()

    cursor.execute(
        "SELECT * FROM students WHERE id = %s",
        (student_id,)
    )

    student = cursor.fetchone()

    cursor.close()

    return render_template(
        "student/student_profile.html",
        student=student
    )


@app.route("/change_password", methods=["POST"])
def change_password():

    if not session.get("student_logged_in"):
        return redirect("/student_login")

    student_id = session.get("student_id")

    current_password = request.form["current_password"]
    new_password = request.form["new_password"]
    confirm_password = request.form["confirm_password"]

    # Check new password and confirm password
    if new_password != confirm_password:
        return """
        <script>
            alert("New password and confirm password do not match!");
            window.location.href = "/student_profile";
        </script>
        """

    cursor = db.cursor()

    cursor.execute("""
        SELECT password
        FROM students
        WHERE id = %s
    """, (student_id,))

    student = cursor.fetchone()

    # Check current password
    if student and student[0] == current_password:

        cursor.execute("""
            UPDATE students
            SET password = %s
            WHERE id = %s
        """, (new_password, student_id))

        db.commit()
        cursor.close()

        return """
        <script>
            alert("Password changed successfully!");
            window.location.href = "/student_profile";
        </script>
        """

    cursor.close()

    return """
    <script>
        alert("Current password is incorrect!");
        window.location.href = "/student_profile";
    </script>
    """


@app.route("/student_attendance")
def student_attendance():
    if not session.get("student_logged_in"):
        return redirect("/student_login")

    student_id = session.get("student_id")

    cursor = db.cursor()

    # Get attendance records of logged-in student
    cursor.execute("""
        SELECT id, attendance_date, status
        FROM attendance
        WHERE student_id = %s
        ORDER BY attendance_date DESC
    """, (student_id,))

    attendance_records = cursor.fetchall()

    # Calculate attendance
    total = len(attendance_records)

    present = 0

    for record in attendance_records:
        if record[2] == "Present":
            present += 1

    if total > 0:
        percentage = round((present / total) * 100, 2)
    else:
        percentage = 0

    cursor.close()

    return render_template(
        "student/student_attendance.html",
        attendance_records=attendance_records,
        total=total,
        present=present,
        percentage=percentage
    )



@app.route("/student_projects")
def student_projects():
    if not session.get("student_logged_in"):
        return redirect("/student_login")

    student_id = session.get("student_id")

    cursor = db.cursor()

    cursor.execute("""
    SELECT project_name,
           technology,
           description,
           deadline,
           score,
           submission
    FROM projects
    WHERE student_id = %s OR student_id IS NULL
    ORDER BY id DESC
""", (student_id,))

    projects = cursor.fetchall()

    cursor.close()

    return render_template(
        "student/student_projects.html",
        projects=projects
    )


@app.route("/student_certifications")
def student_certifications():
    if not session.get("student_logged_in"):
        return redirect("/student_login")

    student_id = session.get("student_id")

    cursor = db.cursor()

    cursor.execute("""
        SELECT *
        FROM certifications
        WHERE student_id = %s OR student_id IS NULL
        ORDER BY id DESC
    """, (student_id,))

    certifications = cursor.fetchall()

    cursor.close()

    return render_template(
        "student/student_certifications.html",
        certifications=certifications
    )


@app.route("/student_grades")
def student_grades():

    if not session.get("student_logged_in"):
        return redirect("/student_login")

    student_id = session.get("student_id")

    cursor = db.cursor()

    cursor.execute("""
        SELECT subject,
               exam_type,
               marks,
               total_marks,
               grade
        FROM grades
        WHERE student_id = %s
        ORDER BY id DESC
    """, (student_id,))

    grades = cursor.fetchall()

    cursor.close()

    return render_template(
        "student/student_grades.html",
        grades=grades
    )


@app.route("/student_logout")
def student_logout():
    session.pop("student_logged_in", None)
    session.pop("student_id", None)
    return redirect("/student_login")



@app.route("/batches")
def batches():

    check = login_required()
    if check:
        return check

    cursor = db.cursor()

    cursor.execute("""
        SELECT batches.id,
               batches.batch_name,
               batches.subject,
               batches.start_time,
               batches.end_time,
               batches.description,
               COUNT(students.id) AS student_count
        FROM batches
        LEFT JOIN students
        ON batches.id = students.batch_id
        GROUP BY batches.id,
                 batches.batch_name,
                 batches.subject,
                 batches.start_time,
                 batches.end_time,
                 batches.description
        ORDER BY batches.id DESC
    """)

    batches = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/batches.html",
        batches=batches
    )



@app.route("/add_batch", methods=["GET", "POST"])
def add_batch():

    check = login_required()
    if check:
        return check

    if request.method == "POST":

        batch_name = request.form["batch_name"]
        subject = request.form["subject"]
        start_time = request.form["start_time"]
        end_time = request.form["end_time"]
        description = request.form["description"]

        cursor = db.cursor()

        sql = """
            INSERT INTO batches
            (batch_name, subject, start_time, end_time, description)
            VALUES (%s, %s, %s, %s, %s)
        """

        cursor.execute(sql, (
            batch_name,
            subject,
            start_time,
            end_time,
            description
        ))

        db.commit()
        cursor.close()

        return redirect("/batches")

    return render_template("admin/add_batch.html")



@app.route("/batch_details/<int:id>")
def batch_details(id):

    check = login_required()
    if check:
        return check

    cursor = db.cursor()

    # Batch information
    cursor.execute("""
        SELECT id,
               batch_name,
               subject,
               start_time,
               end_time,
               description
        FROM batches
        WHERE id = %s
    """, (id,))

    batch = cursor.fetchone()

    # Students in this batch
    cursor.execute("""
        SELECT id,
               name,
               email,
               phone,
               course
        FROM students
        WHERE batch_id = %s
        ORDER BY name
    """, (id,))

    students = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/batch_details.html",
        batch=batch,
        students=students
    )



@app.route("/web_courses")
def web_courses():
    return render_template("website/web_courses.html")


@app.route("/coaching-batches")
def coaching_batches():
    return render_template("website/web_batches.html")


app.run(debug=True)