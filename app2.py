from flask import Flask, render_template
import sqlite3

app = Flask(__name__)
DB_NAME = "points.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/students")
def students():
    conn = get_db_connection()
    students = conn.execute("SELECT id, name FROM student").fetchall()
    conn.close()

    return render_template("students.html.j2", students=students)


@app.route("/student/<int:student_id>")
def student_points(student_id):
    conn = get_db_connection()

    student = conn.execute(
        "SELECT name FROM student WHERE id = ?",
        (student_id,)
    ).fetchone()

    points = conn.execute("""
        SELECT 
            course.title AS course,
            course.semester AS semester,
            points.value AS value
        FROM points
        JOIN course ON points.id_course = course.id
        WHERE points.id_student = ?
    """, (student_id,)).fetchall()

    conn.close()

    return render_template(
        "student_points.html",
        student=student,
        points=points
    )


@app.after_request
def apply_csp(response):
    response.headers["Content-Security-Policy"] = "script-src 'self'"
    return response


if __name__ == "__main__":
    app.run(debug=True)
