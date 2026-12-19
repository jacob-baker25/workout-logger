import  pytest
from models import Exercise, Workout

# Test that all four instance attributes are assigned correctly
def test_exercise_initialization():
    exercise = Exercise("bench", 3, 10, 135)

    assert exercise.name == "bench" 
    assert exercise.sets == 3 
    assert exercise.reps == 10 
    assert exercise.weight == 135

# Check exercise volume calculation (An exercise with 3 sets, 2.5 reps, and 135.5 lbs returns 1016.25)
def test_exercise_volume():
    exercise = Exercise("squat", 3, 2.5, 135.5)

    assert exercise.calculate_volume() == 1016.25

# Test that to_dict produces a dictionary matching the existing JSON format
def test_exercise_to_dict():
    expected = {"exercise": "bench", "sets": 3, "reps": 10, "weight": 135}
    exercise = Exercise("bench", 3, 10, 135)

    assert exercise.to_dict() == expected

# Test that from_dict constructs an Exercise with the correct attributes
def test_exercise_from_dict():
    data = {"exercise": "bench", "sets": 3, "reps": 10, "weight": 135}
    exercise = Exercise.from_dict(data)

    assert isinstance(exercise, Exercise)
    assert exercise.name == data["exercise"]
    assert exercise.sets == data["sets"]
    assert exercise.reps == data["reps"]
    assert exercise.weight == data["weight"]

# Test that correct data and an empty exercise list are initialized for Workout class
def test_workout_initialization():
    workout = Workout("2026-12-15 @ 22:48:47")

    assert workout.date == "2026-12-15 @ 22:48:47"
    assert workout.exercises == []

# Test that add_exercise successfully adds an Exercise object
def test_add_exercise():
    workout = Workout("2026-12-15 @ 22:48:47")
    exercise = Exercise("bench", 3, 10, 135)

    workout.add_exercise(exercise)

    assert isinstance(workout.exercises[-1], Exercise)
    assert workout.exercises[-1] == exercise

# Test that calculate_volume correctly combines the volumes of multiple exercises
def test_workout_volume():
    workout = Workout("2026-12-15 @ 22:48:47")
    exercise1 = Exercise("bench", 3, 10, 135.5)
    exercise2 = Exercise("squat", 2, 11.5, 235)

    workout.add_exercise(exercise1)
    workout.add_exercise(exercise2)

    assert workout.calculate_volume() == 9470.0

# Test that empty workout volume returns zero
def test_empty_workout_volume():
    workout = Workout("2026-12-15 @ 22:48:47")

    assert workout.calculate_volume() == 0

# Test that adding an exercise to one workout doesn't affect another
def test_independent_workouts():
    workout1 = Workout("2026-12-15 @ 22:48:47")
    workout2 = Workout("2026-12-17 @ 12:32:53")

    exercise1 = Exercise("bench", 3, 10, 135.5)
    exercise2 = Exercise("squat", 4, 8, 225)

    workout1.add_exercise(exercise1)
    workout2.add_exercise(exercise2)

    assert workout1.exercises == [exercise1]
    assert workout2.exercises == [exercise2]

# Test that to_dict in Workout class correctly serializes nested exercises
def test_workout_to_dict():
    workout = Workout("2026-12-15 @ 22:48:47")
    exercise = Exercise("bench", 3, 10, 135.5)

    workout.add_exercise(exercise)

    expected = {"date": "2026-12-15 @ 22:48:47",
        "exercises": [
            {
                "exercise": "bench",
                "sets": 3,
                "reps": 10,
                "weight": 135.5
            }
        ]}

    assert workout.to_dict() == expected

# Test that from_dict in Workout class reconstructs a Workout containing actual Exercise objects
def test_workout_from_dict():
    workout_dict = {"date": "2026-12-15 @ 22:48:47",
        "exercises": [
            {
                "exercise": "bench",
                "sets": 3,
                "reps": 10,
                "weight": 135.5
            }
        ]}

    workout = Workout.from_dict(workout_dict)

    assert isinstance(workout, Workout)
    assert workout.date == workout_dict["date"]
    assert len(workout.exercises) == 1

    exercise = workout.exercises[0]

    assert isinstance(exercise, Exercise)
    assert exercise.name == "bench"
    assert exercise.sets == 3
    assert exercise.reps == 10
    assert exercise.weight == 135.5