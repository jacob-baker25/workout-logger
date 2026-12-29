import sqlite3
from types import SimpleNamespace

from storage import initialize_database, save_workout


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

def test_load_workout(tmp_path):
    db_path = tmp_path / "test_workouts.db"
    initialize_database(db_path)
    
    workout = SimpleNamespace(
        date="2026-12-27 @ 10:00:00",
        exercises=[
            SimpleNamespace(name="Squat", sets=3, reps=8.0, weight=135.0),
            SimpleNamespace(name="Row", sets=2, reps=10.0, weight=70.0),
        ],
    )