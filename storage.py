import sqlite3

# Create the database and its tables if they don't already exist
def initialize_database(db_path):
    connection = sqlite3.connect(db_path)

    try:
        connection.execute("""
        CREATE TABLE IF NOT EXISTS workouts (
            id INTEGER PRIMARY KEY,
            date TEXT NOT NULL
        );
        """)

        connection.execute("""
        CREATE TABLE IF NOT EXISTS exercises (
                id INTEGER PRIMARY KEY,
                workout_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                sets INTEGER NOT NULL,
                reps REAL NOT NULL,
                weight REAL NOT NULL,
                FOREIGN KEY (workout_id) REFERENCES workouts(id)
            );
        """)
        connection.commit()
    finally:
        connection.close()

# Insert a Workout and all its associated Exercise objects into the database
def save_workout(workout, db_path):
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    cursor = connection.cursor()

    try:
        cursor.execute(
            "INSERT INTO workouts (date) VALUES (?)",
            (workout.date,)
            )
        workout_id = cursor.lastrowid
        for exercise in workout.exercises:
            cursor.execute(
                "INSERT INTO exercises (workout_id, name, sets, reps, weight) VALUES (?, ?, ?, ?, ?)",
                (workout_id, exercise.name, exercise.sets, exercise.reps, exercise.weight)
            )


        connection.commit()
    except:
        connection.rollback()
        raise
    finally:
        connection.close()


# Retrieve database records and reconstruct your Python objects
def load_workouts(db_path):
    ...