from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import os


app = Flask(__name__)
CORS(app)


DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", "Nikhitha@1314"),
    "database": os.getenv("MYSQL_DATABASE", "student_registration_db"),
}


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


def init_db():
    connection = None
    cursor = None
    try:
        temp_connection = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
        )
        temp_cursor = temp_connection.cursor()
        temp_cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}"
        )
        temp_cursor.close()
        temp_connection.close()

        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                email VARCHAR(120) NOT NULL UNIQUE,
                phone VARCHAR(20) NOT NULL,
                course VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.commit()
    except Error as error:
        print(f"Database initialization error: {error}")
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok"}), 200


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/api/students", methods=["GET"])
def get_students():
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, full_name, email, phone, course, created_at FROM students ORDER BY id DESC"
        )
        students = cursor.fetchall()
        return jsonify(students), 200
    except Error as error:
        return jsonify({"message": f"Failed to fetch students: {error}"}), 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/api/students", methods=["POST"])
def register_student():
    connection = None
    cursor = None
    try:
        data = request.get_json()
        if not data:
            return jsonify({"message": "Request body must be JSON"}), 400

        full_name = str(data.get("full_name", "")).strip()
        email = str(data.get("email", "")).strip().lower()
        phone = str(data.get("phone", "")).strip()
        course = str(data.get("course", "")).strip()

        if not full_name or not email or not phone or not course:
            return jsonify({"message": "All fields are required"}), 400

        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO students (full_name, email, phone, course)
            VALUES (%s, %s, %s, %s)
            """,
            (full_name, email, phone, course),
        )
        connection.commit()

        return (
            jsonify(
                {
                    "message": "Student registered successfully",
                    "student_id": cursor.lastrowid,
                }
            ),
            201,
        )
    except Error as error:
        if error.errno == 1062:
            return jsonify({"message": "Email already exists"}), 409
        return jsonify({"message": f"Registration failed: {error}"}), 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM students WHERE id = %s", (student_id,))
        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({"message": "Student not found"}), 404

        return jsonify({"message": "Student deleted successfully"}), 200
    except Error as error:
        return jsonify({"message": f"Delete failed: {error}"}), 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
