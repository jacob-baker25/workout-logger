class Exercise:
    def __init__(self, name, sets, reps, weight):
        self.name = name
        self.sets = sets
        self.reps = reps
        self.weight = weight

    def calculate_volume(self):
        return self.sets * self.reps * self.weight

    def to_dict(self):
        return {
            "exercise": self.name,
            "sets": self.sets,
            "reps": self.reps,
            "weight": self.weight
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["exercise"], data["sets"], data["reps"], data["weight"])

class Workout:
    def __init__(self, date):
        self.date = date
        self.exercises = []

    def add_exercise(self, exercise):
        self.exercises.append(exercise)

    def calculate_volume(self):
        return sum(exercise.calculate_volume() for exercise in self.exercises)

    def to_dict(self):
        return {
            "date": self.date,
            "exercises": [
                exercise.to_dict()
                for exercise in self.exercises
            ]
        }

    @classmethod
    def from_dict(cls, data):
        workout = cls(data["date"])

        for exercise_data in data["exercises"]:
            exercise = Exercise.from_dict(exercise_data)
            workout.add_exercise(exercise)

        return workout
