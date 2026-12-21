import pandas as pd
import logging
from typing import List
from models.workout_model import Workout
from controllers.workout_controller import WorkoutController
from datetime import datetime
import os

logger = logging.getLogger(__name__)

class ReportingService:
    @staticmethod
    def export_to_excel(file_path: str) -> bool:
        """Exports all workout data for the active user to an Excel file."""
        try:
            workouts = WorkoutController.get_user_workouts()
            if not workouts:
                logger.warning("No workouts found to export.")
                return False

            data = []
            for w in workouts:
                for ex in w.exercises:
                    for i, s in enumerate(ex.sets):
                        data.append({
                            "Date": w.timestamp.split(" ")[0],
                            "Workout Name": w.name,
                            "Exercise": ex.name,
                            "Set #": i + 1,
                            "Weight (kg)": s.weight,
                            "Reps": s.reps,
                            "Volume": s.weight * s.reps
                        })

            df = pd.DataFrame(data)
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Export to Excel
            df.to_excel(file_path, index=False, engine='openpyxl')
            logger.info(f"Successfully exported data to {file_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to export data to Excel: {e}")
            return False

    @staticmethod
    def get_default_export_path(username: str) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"reports/excel/{username}_progress_{timestamp}.xlsx"
