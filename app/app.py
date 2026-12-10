
import os
import time

import mysql.connector
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "user": os.getenv("MYSQL_USER", "taskuser"),
    "password": os.getenv("MYSQL_PASSWORD", "taskpass"),
    "database": os.getenv("MYSQL_DATABASE", "taskflow"),
}


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


def initialize_database():
    for attempt in range(30):
        try:
            connection = get_db_connection()
            cursor = connection.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    completed BOOLEAN DEFAULT FALSE
                )
            """)
            connection.commit()
            cursor.close()
            connection.close()
            print("Database initialized successfully.")
            return
        except mysql.connector.Error as error:
            print(f"Database connection attempt {attempt + 1}: {error}")
            time.sleep(2)

    raise RuntimeError("Could not connect to MySQL.")


@app.route("/")
def index():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM tasks ORDER BY id DESC")
    tasks = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("index.html", tasks=tasks)


@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()

    if title:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "INSERT INTO tasks (title) VALUES (%s)",
            (title,)
        )

        connection.commit()
        cursor.close()
        connection.close()

    return redirect(url_for("index"))


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "UPDATE tasks SET completed = NOT completed WHERE id = %s",
        (task_id,)
    )

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM tasks WHERE id = %s",
        (task_id,)
    )

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("index"))


@app.route("/health")
def health():
    try:
        connection = get_db_connection()
        connection.close()
        return {"status": "healthy", "database": "connected"}, 200
    except mysql.connector.Error:
        return {"status": "unhealthy", "database": "disconnected"}, 503


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)

