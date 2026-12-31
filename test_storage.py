import sqlite3
from types import SimpleNamespace
import pytest

from storage import initialize_database, save_workout, load_workouts
from models import Workout, Exercise

# Tests save_workout - save a workout to a database and query it to see if they saved correctly
def test_save_workout_with_two_exercises(tmp_path):
    db_path = tmp_path / "test_workouts.db"
    initialize_database(db_path)

    workout = SimpleNamespace(
        date="2026-12-27 @ 10:00:00",
        exercises=[
            SimpleNamespace(name="Squat", sets=3, reps=8.0, weight=135.0),
            SimpleNamespace(name="Row", sets=2, reps=10.0, weight=70.0),
        ],
    )

    save_workout(workout, db_path)

    connection = sqlite3.connect(db_path)
    try:
        workouts = connection.execute(
            "SELECT id, date FROM workouts"
        ).fetchall()
        exercises = connection.execute(
            "SELECT workout_id, name, sets, reps, weight "
            "FROM exercises ORDER BY id"
        ).fetchall()
    finally:
        connection.close()

    assert len(workouts) == 1
    workout_id, date = workouts[0]
    assert date == workout.date
    assert exercises == [
        (workout_id, "Squat", 3, 8.0, 135.0),
        (workout_id, "Row", 2, 10.0, 70.0),
    ]

# Test load_workout with an empty database, should return an empty list
def test_load_workout_empty_db(tmp_path):
    db_path = tmp_path / "test_workouts.db"
    initialize_database(db_path)

    result = load_workouts(db_path)
    assert result == []


# Tests load_workouts - insert data into a database and load it to check if it loaded correctly
def test_load_workout_with_two_exercises(tmp_path):
    db_path = tmp_path / "test_workouts.db"
    initialize_database(db_path)
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    cursor = connection.cursor()

    test_workout = Workout("2026-12-27 @ 10:00:00")
    exercise1 = Exercise(name="Squat", sets=3, reps=8.0, weight=135.0)
    exercise2 = Exercise(name="Row", sets=2, reps=10.0, weight=70.0)
    test_workout.add_exercise(exercise1)
    test_workout.add_exercise(exercise2)

    cursor.execute(
        "INSERT INTO workouts (date) VALUES (?)",
        (test_workout.date,)
        )
    workout_id = cursor.lastrowid
    for exercise in test_workout.exercises:
        cursor.execute(
            "INSERT INTO exercises (workout_id, name, sets, reps, weight) VALUES (?, ?, ?, ?, ?)",
            (workout_id, exercise.name, exercise.sets, exercise.reps, exercise.weight)
        )

    connection.commit()

    result = load_workouts(db_path)

    assert result[0].date == test_workout.date
    assert result[0].exercises[0].name == test_workout.exercises[0].name
    assert result[0].exercises[0].sets == test_workout.exercises[0].sets
    assert result[0].exercises[0].reps == test_workout.exercises[0].reps
    assert result[0].exercises[0].weight == test_workout.exercises[0].weight
    assert len(result[0].exercises) == len(test_workout.exercises)

    assert result[0].exercises[1].name == test_workout.exercises[1].name
    assert result[0].exercises[1].sets == test_workout.exercises[1].sets
    assert result[0].exercises[1].reps == test_workout.exercises[1].reps
    assert result[0].exercises[1].weight == test_workout.exercises[1].weight
    assert len(result[0].exercises) == len(test_workout.exercises)

    assert len(result) ==  1

    connection.close()

# Test load_workout with multiple workouts
# Check that each exercise belongs to the correct workout, in the order inteded
def test_load_two_workouts(tmp_path):
    db_path = tmp_path / "test_workouts.db"
    initialize_database(db_path)
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    cursor = connection.cursor()

    test_workout1 = Workout("2026-12-27 @ 10:00:00")
    exercise1 = Exercise(name="Squat", sets=3, reps=8.0, weight=135.0)
    exercise2 = Exercise(name="Row", sets=2, reps=10.0, weight=70.0)
    test_workout1.add_exercise(exercise1)
    test_workout1.add_exercise(exercise2)

    test_workout2 = Workout("2026-12-28 @ 04:33:00")
    exercise3 = Exercise(name="Bench", sets=3, reps=12.0, weight=225.0)
    exercise4 = Exercise(name="Curls", sets=4, reps=6.0, weight=45.0)
    test_workout2.add_exercise(exercise3)
    test_workout2.add_exercise(exercise4)

    # Add first workout
    cursor.execute(
        "INSERT INTO workouts (date) VALUES (?)",
        (test_workout1.date,)
        )
    workout_id = cursor.lastrowid
    for exercise in test_workout1.exercises:
        cursor.execute(
            "INSERT INTO exercises (workout_id, name, sets, reps, weight) VALUES (?, ?, ?, ?, ?)",
            (workout_id, exercise.name, exercise.sets, exercise.reps, exercise.weight)
        )
    # Add second workout
    cursor.execute(
        "INSERT INTO workouts (date) VALUES (?)",
        (test_workout2.date,)
        )
    workout_id = cursor.lastrowid
    for exercise in test_workout2.exercises:
        cursor.execute(
            "INSERT INTO exercises (workout_id, name, sets, reps, weight) VALUES (?, ?, ?, ?, ?)",
            (workout_id, exercise.name, exercise.sets, exercise.reps, exercise.weight)
        )
    connection.commit()

    result = load_workouts(db_path)

    assert result[0].date == test_workout1.date
    assert result[0].exercises[0].name == test_workout1.exercises[0].name
    assert result[0].exercises[0].sets == test_workout1.exercises[0].sets
    assert result[0].exercises[0].reps == test_workout1.exercises[0].reps
    assert result[0].exercises[0].weight == test_workout1.exercises[0].weight
    assert len(result[0].exercises) == len(test_workout1.exercises)

    assert result[0].exercises[1].name == test_workout1.exercises[1].name
    assert result[0].exercises[1].sets == test_workout1.exercises[1].sets
    assert result[0].exercises[1].reps == test_workout1.exercises[1].reps
    assert result[0].exercises[1].weight == test_workout1.exercises[1].weight
    assert len(result[0].exercises) == len(test_workout1.exercises)

    assert result[1].date == test_workout2.date
    assert result[1].exercises[0].name == test_workout2.exercises[0].name
    assert result[1].exercises[0].sets == test_workout2.exercises[0].sets
    assert result[1].exercises[0].reps == test_workout2.exercises[0].reps
    assert result[1].exercises[0].weight == test_workout2.exercises[0].weight
    assert len(result[1].exercises) == len(test_workout2.exercises)

    assert result[1].exercises[1].name == test_workout2.exercises[1].name
    assert result[1].exercises[1].sets == test_workout2.exercises[1].sets
    assert result[1].exercises[1].reps == test_workout2.exercises[1].reps
    assert result[1].exercises[1].weight == test_workout2.exercises[1].weight
    assert len(result[0].exercises) == len(test_workout2.exercises)

    assert len(result) ==  2

    connection.close()


# Tests both save_workout and load_workouts together to see if a workout can be saved and loaded back correctly
def test_end_to_end(tmp_path):
    db_path = tmp_path / "test_workouts.db"
    initialize_database(db_path)
    workout = SimpleNamespace(
            date="2026-12-27 @ 10:00:00",
            exercises=[
                SimpleNamespace(name="Squat", sets=3, reps=8.0, weight=135.0),
                SimpleNamespace(name="Row", sets=2, reps=10.0, weight=70.0),
            ],
        )
    
    save_workout(workout, db_path)

    result = load_workouts(db_path)

    assert result[0].date == workout.date
    assert result[0].exercises[0].name == workout.exercises[0].name
    assert result[0].exercises[0].sets == workout.exercises[0].sets
    assert result[0].exercises[0].reps == workout.exercises[0].reps
    assert result[0].exercises[0].weight == workout.exercises[0].weight

# Test both - workout with no exercises, saving and loading preserve the empty list
def test_workout_no_exercises(tmp_path):
    db_path = tmp_path / "test_workouts.db"
    initialize_database(db_path)
    workout = SimpleNamespace(
            date="2026-12-27 @ 10:00:00",
            exercises=[],
        )
    
    save_workout(workout, db_path)

    result = load_workouts(db_path)

    assert result[0].date == workout.date
    assert result[0].exercises == []

# Test failed exercise insert
# Saving raises an error and leaves neither the workout nor partial exercises behind
def test_failed_exercise_insert(tmp_path):
    db_path = tmp_path / "test_workouts.db"
    initialize_database(db_path)
    workout = SimpleNamespace(
            date="2026-12-27 @ 10:00:00",
            exercises=[
                SimpleNamespace(name="Squat", sets=3, reps=8.0, weight=135.0),
                SimpleNamespace(name=None, sets=2, reps=10.0, weight=70.0),
            ],
        )

    with pytest.raises(sqlite3.IntegrityError):
        save_workout(workout, db_path)

    connection = sqlite3.connect(db_path)

    try:
        workout_count = connection.execute(
            "SELECT COUNT(*) FROM exercises"
        ).fetchone()[0]
        exercise_count = connection.execute(
            "SELECT COUNT(*) FROM exercises"
        ).fetchone()[0]
    finally:
        connection.close()

    assert workout_count == 0
    assert exercise_count == 0


# Test initialize twice - repeated setup succeeds and existing data remains
def test_initialize_twice(tmp_path):
    db_path = tmp_path / "test_workouts.db"
    initialize_database(db_path)
    workout = SimpleNamespace(
            date="2026-12-27 @ 10:00:00",
            exercises=[
                SimpleNamespace(name="Squat", sets=3, reps=8.0, weight=135.0),
                SimpleNamespace(name="Row", sets=2, reps=10.0, weight=70.0),
            ],
        )
    
    save_workout(workout, db_path)

    initialize_database(db_path)
    
    result = load_workouts(db_path)

    assert result[0].date == workout.date
    assert result[0].exercises[0].name == workout.exercises[0].name
    assert result[0].exercises[0].sets == workout.exercises[0].sets
    assert result[0].exercises[0].reps == workout.exercises[0].reps
    assert result[0].exercises[0].weight == workout.exercises[0].weight