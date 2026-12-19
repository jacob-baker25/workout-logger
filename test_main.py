import main as workout_app
import json
import pytest

from models import Workout, Exercise

# Test with:  python -m pytest -v

# Test fixture declarations
@pytest.fixture
def sample_workouts():
    return [
        {
            "date": "2026-12-15 @ 22:48:47",
            "exercises": [
                {
                    "exercise": "bench",
                    "sets": 3,
                    "reps": 3.0,
                    "weight": 100.0
                },
                {
                    "exercise": "squat",
                    "sets": 3,
                    "reps": 3.0,
                    "weight": 200.0
                }
            ]
        }
    ]

@pytest.fixture
def added_workout():
    return {
        "date": "2026-12-15 @ 23:40:03",
        "exercises": [
            {
                "exercise": "bench",
                "sets": 3,
                "reps": 3.0,
                "weight": 4.0
            },
            {
                "exercise": "2",
                "sets": 3,
                "reps": 3.0,
                "weight": 3.0
            }
        ]
    }

@pytest.fixture
def malformed_sample_workouts():
    return """
    [
        {
            "exercise": "bench",,
            "sets": 3,
            "weight": 100.0
        }
    ]
    """

@pytest.fixture
def fractional_sample_workouts():
    return [
        {
            "date": "2026-12-15 @ 22:48:47",
            "exercises": [
                {
                    "exercise": "bench",
                    "sets": 3,
                    "reps": 2.5,
                    "weight": 135.5
                },
                {
                    "exercise": "squat",
                    "sets": 2,
                    "reps": 4,
                    "weight": 200
                }
            ]
        }
    ]

@pytest.fixture
def temporary_workouts_file(tmp_path, monkeypatch):
    test_file = tmp_path / "workouts.json"
    
    monkeypatch.setattr(workout_app, "WORKOUT_FILE", test_file)
    return test_file

# Testing load_workouts with a non-existent workouts.json, expected return is an empty list
def test_load_missing_file(temporary_workouts_file):

    result = workout_app.load_workouts()

    assert result == []

# Testing load_workouts with an empty file, expected to raise JSONDecodeError
def test_load_empty_file(temporary_workouts_file):
    with open(temporary_workouts_file, "w", encoding="utf-8") as file:
        file.write("")

    with pytest.raises(json.JSONDecodeError):
            workout_app.load_workouts()
    
# Testing load_workouts if file contains [], expected to return []
def test_load_file_with_brackets(temporary_workouts_file):
    with open(temporary_workouts_file, "w", encoding="utf-8") as file:
        file.write("[]")

    assert workout_app.load_workouts() == []

# testing load_workouts with a valid history in workouts.json
def test_load_valid_history(sample_workouts, temporary_workouts_file):

    with open(temporary_workouts_file, "w", encoding="utf-8") as file:
        json.dump(sample_workouts, file)

    result = workout_app.load_workouts()

    assert all(isinstance(workout, Workout) for workout in result)
    assert [workout.to_dict() for workout in result] == sample_workouts

# testing save_workouts
def test_save_workouts(added_workout, sample_workouts, temporary_workouts_file):

    sample_workouts.append(added_workout)

    workout_object = [
        Workout.from_dict(workout)
        for workout in sample_workouts
    ]

    workout_app.save_workouts(workout_object)
    
    with open(temporary_workouts_file, "r", encoding="utf-8") as file:
        saved_workouts = json.load(file)

    assert saved_workouts == sample_workouts

# testing both save_workouts and load_workouts together
def test_save_and_load(added_workout, sample_workouts, temporary_workouts_file):

    sample_workouts.append(added_workout)

    workout_object = [
        Workout.from_dict(workout)
        for workout in sample_workouts
    ]

    workout_app.save_workouts(workout_object)

    result = workout_app.load_workouts()

    assert all(isinstance(workout, Workout) for workout in result)
    assert [workout.to_dict() for workout in result] == sample_workouts

# Testing load_workouts with malformed json, expected return is a json.JSONDecodeError
def test_load_malformed_json(malformed_sample_workouts, temporary_workouts_file):
    with open(temporary_workouts_file, "w", encoding="utf-8") as file:
        file.write(malformed_sample_workouts)

    with pytest.raises(json.JSONDecodeError):
        workout_app.load_workouts()

# Testing load_workouts with a non-list output structure, expected to raise ValueError
def test_load_invalid_structure(temporary_workouts_file):

    with open(temporary_workouts_file, "w", encoding="utf-8") as file:
        file.write('{"exercise": "bench"}')

    with pytest.raises(ValueError):
        workout_app.load_workouts()

# Testing get_valid_number returning an integer
def test_get_valid_int(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt: "2")

    result = workout_app.get_valid_number("", int, 0)
    assert result == 2
    assert isinstance(result, int)

# Testing get_valid_number returning a float
def test_get_valid_float(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt: "2.5")

    result = workout_app.get_valid_number("", float, 0)
    assert result == 2.5
    assert isinstance(result, float)

# Testing non-numeric input followed by valid input
def test_non_numeric_then_valid(monkeypatch, capsys):
    responses = iter(["invalid", "5"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(responses))

    assert workout_app.get_valid_number("", int, 0) == 5

    captured = capsys.readouterr()

    assert "Invalid input." in captured.out

# Testing negative number followed by valid input
def test_neg_then_valid(monkeypatch, capsys):
    responses = iter(["-2", "5"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(responses))

    assert workout_app.get_valid_number("", int, 0) == 5

    captured = capsys.readouterr()

    assert "Invalid input." in captured.out

# Testing nan and inf followed by a valid input
def test_nan_inf_then_valid(monkeypatch, capsys):
    responses = iter(["nan", "inf", "5"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(responses))

    assert workout_app.get_valid_number("", float, 0) == 5

    captured = capsys.readouterr()

    assert "Invalid input." in captured.out
    assert captured.out.count("Invalid input.") == 2

# Testing get_valid_string with empty string followed by valid string
def test_empty_then_valid_string(monkeypatch, capsys):
    responses = iter(["", "valid"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(responses))

    assert workout_app.get_valid_string("") == "valid"

    captured = capsys.readouterr()

    assert "Invalid input." in captured.out

# Testing get_valid_string with string containing surrounding whitespace
def test_string_with_whitespace(monkeypatch):
    responses = iter(["    valid        "])
    monkeypatch.setattr("builtins.input", lambda prompt: next(responses))

    assert workout_app.get_valid_string("") == "valid"

# Test workout total volume calculation in view_workouts()
def test_total_volume_calc(capsys, sample_workouts, fractional_sample_workouts):

    workout_objects = [
        Workout.from_dict(workout)
        for workout in sample_workouts
    ]

    workout_app.view_workouts(workout_objects)
    captured = capsys.readouterr()

    assert "Total Training Volume: 2700.0" in captured.out

    fractional_workout_objects = [
        Workout.from_dict(workout)
        for workout in fractional_sample_workouts
    ]

    workout_app.view_workouts(fractional_workout_objects)
    captured = capsys.readouterr()

    assert "Total Training Volume: 2616.2" in captured.out

# Regression test: testing log_workout on a full input stream
def test_logging_multiple_exercises(monkeypatch):
    responses = iter(["Bench", "3", "8", "185", 
                      "y", "Squat", "3", "5", "225", 
                      "n"
                      ])
    monkeypatch.setattr("builtins.input", lambda prompt: (next(responses)))

    workout_history = []
    workout_app.log_workout(workout_history)

    workout = workout_history[0]

    assert isinstance(workout, Workout)
    assert len(workout_history) == 1
    assert isinstance(workout.exercises[0], Exercise)
    assert isinstance(workout.exercises[1], Exercise)
    assert workout.exercises[0].name == "Bench"
    assert workout.exercises[1].name == "Squat"
    assert len(workout.exercises) == 2
    assert workout.calculate_volume() == 7815

# Regression test: testing main() on a full input stream
def test_main_menu(monkeypatch, capsys, temporary_workouts_file):
    responses = iter(["2", "2", "3"])

    monkeypatch.setattr("builtins.input", lambda prompt: next(responses))

    returned = workout_app.main()
    captured = capsys.readouterr()

    assert captured.out.count("No workouts logged yet") == 2
    assert captured.out.count("Main Menu") == 3
    assert returned == 0



    
