import logging
from typing import List, Set
from models.workout_model import Workout
from controllers.user_controller import UserController, ActiveUserManager

logger = logging.getLogger(__name__)

class WorkoutController:

    @staticmethod
    def log_workout(workout: Workout) -> bool:
        try:
            user = ActiveUserManager.get_user()
            if user:
                user.workouts.append(workout.to_dict())
                success = UserController.save_user(user)
                if success:
                    logger.info(f"Workout '{workout.name}' logged successfully for user '{user.name}'.")
                return success
            logger.warning("Attempted to log workout but no active user found.")
            return False
        except Exception as e:
            logger.error(f"Error logging workout: {e}")
            return False

    @staticmethod
    def get_user_workouts() -> List[Workout]:
        try:
            user = ActiveUserManager.get_user()
            if user:
                return [Workout.from_dict(w) for w in user.workouts]
            return []
        except Exception as e:
            logger.error(f"Error retrieving user workouts: {e}")
            return []

    @staticmethod
    def get_unique_exercises() -> List[str]:
        """Returns a sorted list of all unique exercise names ever logged by the user."""
        try:
            workouts = WorkoutController.get_user_workouts()
            exercises = set()
            for w in workouts:
                for ex in w.exercises:
                    exercises.add(ex.name.strip().title())
            return sorted(list(exercises))
        except Exception as e:
            logger.error(f"Error fetching unique exercises: {e}")
            return []
