from flask import Flask, request, redirect, render_template_string
import mysql.connector

app = Flask(__name__)


db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'abisheik',
    'database': 'BigBasket'
}


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Student Management</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
<div class="container mt-5">
    <h1 class="text-center mb-4">Student Management</h1>

    <!-- Add / Update Form -->
    <div class="card shadow mb-4">
        <div class="card-body">
            <form method="POST" action="{{ url_for('add_or_update') }}">
                <input type="hidden" name="id" value="{{ student.id if student else '' }}">
                <div class="mb-3">
                    <input type="text" name="name" placeholder="Name" class="form-control" required value="{{ student.name if student else '' }}">
                </div>
                <div class="mb-3">
                    <input type="email" name="email" placeholder="Email" class="form-control" required value="{{ student.email if student else '' }}">
                </div>
                <div class="mb-3">
                    <input type="text" name="phone" placeholder="Phone" class="form-control" required value="{{ student.phone if student else '' }}">
                </div>
                <div class="mb-3">
                    <input type="number" name="mark" placeholder="Mark" class="form-control" required value="{{ student.mark if student else '' }}">
                </div>
                <button type="submit" class="btn btn-primary">{{ 'Update Student' if student else 'Add Student' }}</button>
                {% if student %}
                <a href="/" class="btn btn-secondary">Cancel</a>
                {% endif %}
            </form>
        </div>
    </div>

    <!-- Students Table -->
    <h2 class="text-center mb-3">All Students</h2>
    <table class="table table-hover table-striped">
        <thead class="table-dark">
            <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Email</th>
                <th>Phone</th>
                <th>Mark</th>
                <th>Actions</th>
            </tr>
        </thead>
        <tbody>
            {% for s in students %}
            <tr>
                <td>{{ s[0] }}</td>
                <td>{{ s[1] }}</td>
                <td>{{ s[2] }}</td>
                <td>{{ s[3] }}</td>
                <td>{{ s[4] }}</td>
                <td>
                    <a href="/edit/{{ s[0] }}" class="btn btn-sm btn-warning">Edit</a>
                    <a href="/delete/{{ s[0] }}" class="btn btn-sm btn-danger" onclick="return confirm('Are you sure?');">Delete</a>
                </td>
            </tr>
            {% endfor %}
            {% if not students %}
            <tr>
                <td colspan="6" class="text-center text-muted">No students found</td>
            </tr>
            {% endif %}
        </tbody>
    </table>
</div>
</body>
</html>
"""


def get_connection():
    return mysql.connector.connect(**db_config)

def create_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100),
            email VARCHAR(100),
            phone VARCHAR(15),
            mark INT
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()

def get_all_students():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students ORDER BY id")
    students = cursor.fetchall()
    cursor.close()
    conn.close()
    return students

def get_student(student_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students WHERE id=%s", (student_id,))
    student = cursor.fetchone()
    cursor.close()
    conn.close()
    return student

def insert_student(name, email, phone, mark):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO students (name, email, phone, mark) VALUES (%s, %s, %s, %s)", (name, email, phone, mark))
    conn.commit()
    cursor.close()
    conn.close()

def update_student(student_id, name, email, phone, mark):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE students SET name=%s, email=%s, phone=%s, mark=%s WHERE id=%s", (name, email, phone, mark, student_id))
    conn.commit()
    cursor.close()
    conn.close()

def delete_student(student_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id=%s", (student_id,))
    conn.commit()
    cursor.close()
    conn.close()

@app.route('/')
def home():
    create_table()
    students = get_all_students()
    return render_template_string(HTML_TEMPLATE, students=students, student=None)

@app.route('/add_or_update', methods=['POST'])
def add_or_update():
    student_id = request.form.get('id')
    name = request.form['name']
    email = request.form['email']
    phone = request.form['phone']
    mark = request.form['mark']

    if student_id:
        update_student(student_id, name, email, phone, mark)
    else:
        insert_student(name, email, phone, mark)
    return redirect('/')

@app.route('/edit/<int:student_id>')
def edit(student_id):
    student = get_student(student_id)
    students = get_all_students()
    return render_template_string(HTML_TEMPLATE, students=students, student=student)

@app.route('/delete/<int:student_id>')
def delete(student_id):
    delete_student(student_id)
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
