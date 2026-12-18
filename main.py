from datetime import datetime
import math
import json
import sys

from models import Exercise, Workout

WORKOUT_FILE = "workouts.json"

def show_menu():
    print("Main Menu\n")
    print("1. Log a Workout\n")
    print("2. View Workouts\n")
    print("3. Exit\n")

def get_valid_number(user_input, data_type, min_value):
    while True:
        try:
            value = data_type(input(user_input))

            if value < min_value or not math.isfinite(value):
                raise ValueError
            return value
        except ValueError:
            print("Invalid input.")

def get_valid_string(user_input):
    while True:
        user_string = input(user_input).strip()

        if user_string:
            return user_string
        print("Invalid input. Please enter a valid string.")

        
def log_workout(workout_history):
    now = datetime.now().strftime("%Y-%m-%d @ %H:%M:%S")
    print(f"\nWorkout: {now}")
    workout = Workout(now)
    cond = 'y'
    while True:
        if cond == 'y':
            exercise = get_valid_string("Exercise: ")
            sets = get_valid_number("Sets: ", int, 1)
            reps = get_valid_number("Reps: ", float, 0.5)
            weight = get_valid_number("Weight: ", float, 0)
            workout.add_exercise(Exercise(exercise, sets, reps, weight))
        elif cond == 'n':
            break
        else:
            print("Enter a valid character")
        cond = input("Add an Exercise? (y/n): ").strip().lower()

        workout_history.append(workout)

def view_workouts(workout_history):
    if workout_history:
        for workout in workout_history:
            print(f"Workout on {workout.date}")
            for exercise in workout.exercises:
                print(f"Exercise: {exercise.name}")
                print(f"Sets: {exercise.sets}")
                print(f"Reps: {exercise.reps}")
                print(f"Weight: {exercise.weight}")
            print(f"\nTotal Training Volume:{workout.calculate_volume(): .1f} lbs")
            print("\n")
    else:
        print("No workouts logged yet.")

def load_workouts():
    try:
        with open(WORKOUT_FILE, "r", encoding="utf-8") as file:
            workout_history = json.load(file)
    except FileNotFoundError:
        workout_history = []
    if not isinstance(workout_history, list):
        raise ValueError("Saved workout history must be a list.")
    workout_history = [
                    Workout.from_dict(workout)
                    for workout in workout_history
                ]

    return workout_history

def save_workouts(workout_history):
    workout_history = [
        Workout.to_dict(workout)
        for workout in workout_history
    ]
    with open(WORKOUT_FILE, "w", encoding="utf-8") as file:
        json.dump(workout_history, file, indent=4)

def main():
    try: 
        workout_history = load_workouts()
    except json.JSONDecodeError:
        print("Error: The saved data is malformed")
        return 1
    except ValueError as error:
        print(f"Error: {error}")
        return 1
    except OSError as error:
        print(f"Unable to load workout history: {error}")
        return 1


    while True:
        show_menu()

        choice = input("Select One: ").strip()
        print("\n")

        if choice == '1':
            log_workout(workout_history)
            try:
                save_workouts(workout_history)
            except OSError as error:
                print(f"Unable to save workout: {error}")
                print("Your changes have not been saved to disk.")
        elif choice == '2':
            view_workouts(workout_history)
        elif choice == '3':
            break
        else:
            print("Please enter a valid option")
        
        print("\n")
        return 0

if __name__ == "__main__":
    sys.exit(main())