from models.workout_model import Workout
from controllers.workout_controller import WorkoutController
import pandas as pd
from datetime import datetime, timedelta

class AnalyticsController:

    @staticmethod
    def get_exercise_data(exercise_name):
        workouts = WorkoutController.get_user_workouts()
        logs = []
        for w in workouts:
            for ex in w.exercises:
                if ex.name.lower().strip() == exercise_name.lower().strip():
                    # Calculate best set and volume for this exercise in this workout
                    best_weight = 0
                    volume = 0
                    for s in ex.sets:
                        volume += s.weight * s.reps
                        if s.weight > best_weight:
                            best_weight = s.weight
                    
                    logs.append({
                        "timestamp": w.timestamp,
                        "date": datetime.strptime(w.timestamp, "%Y-%m-%d %H:%M:%S"),
                        "best_weight": best_weight,
                        "volume": volume,
                        "1rm_est": AnalyticsController.estimate_1rm(ex.sets)
                    })
        
        if not logs:
            return pd.DataFrame()
            
        df = pd.DataFrame(logs)
        df.sort_values("date", inplace=True)
        return df

    @staticmethod
    def estimate_1rm(sets):
        """Estimates 1RM using Brzycki formula: weight / (1.0278 - 0.0278 * reps)"""
        max_1rm = 0
        for s in sets:
            if s.reps == 1:
                est = s.weight
            elif s.reps > 1:
                est = s.weight / (1.0278 - 0.0278 * s.reps)
            else:
                continue
            if est > max_1rm:
                max_1rm = est
        return round(max_1rm, 2)

    @staticmethod
    def get_all_exercises():
        workouts = WorkoutController.get_user_workouts()
        exercises = set()
        for w in workouts:
            for ex in w.exercises:
                exercises.add(ex.name.lower().strip())
        return sorted(list(exercises))

    @staticmethod
    def get_bodyweight_data(user):
        if not user or not user.weight_history:
            return pd.DataFrame()
        
        df = pd.DataFrame(user.weight_history)
        df["date_obj"] = pd.to_datetime(df["date"])
        df.sort_values("date_obj", inplace=True)
        return df

    @staticmethod
    def get_workout_frequency_data():
        workouts = WorkoutController.get_user_workouts()
        if not workouts:
            return pd.Series(dtype=int)
            
        dates = [datetime.strptime(w.timestamp, "%Y-%m-%d %H:%M:%S").date() for w in workouts]
        df = pd.DataFrame(dates, columns=["date"])
        counts = df.groupby("date").size()
        return counts

    @staticmethod
    def get_performance_trends():
        """Calculates trends for the last 7 days vs previous 7 days."""
        workouts = WorkoutController.get_user_workouts()
        if not workouts:
            return {"volume_trend": None, "freq_trend": None}

        now = datetime.now()
        last_7_days = now - timedelta(days=7)
        prev_7_days = now - timedelta(days=14)

        def get_metrics_for_period(start, end):
            period_workouts = [w for w in workouts if start <= datetime.strptime(w.timestamp, "%Y-%m-%d %H:%M:%S") < end]
            volume = sum(s.weight * s.reps for w in period_workouts for ex in w.exercises for s in ex.sets)
            return {"count": len(period_workouts), "volume": volume}

        current = get_metrics_for_period(last_7_days, now)
        previous = get_metrics_for_period(prev_7_days, last_7_days)

        def calc_pct(cur, prev):
            if prev == 0: return "+100%" if cur > 0 else "0%"
            change = ((cur - prev) / prev) * 100
            return f"{'+' if change > 0 else ''}{int(change)}%"

        return {
            "volume_trend": calc_pct(current["volume"], previous["volume"]),
            "freq_trend": calc_pct(current["count"], previous["count"])
        }

    @staticmethod
    def get_current_streak():
        """Calculates the current consecutive workout streak in days."""
        workouts = WorkoutController.get_user_workouts()
        if not workouts: return 0
        
        dates = sorted({datetime.strptime(w.timestamp, "%Y-%m-%d %H:%M:%S").date() for w in workouts}, reverse=True)
        if not dates: return 0
        
        today = datetime.now().date()
        if dates[0] < today - timedelta(days=1): return 0 # Streak broken
        
        streak = 0
        current = today if dates[0] == today else dates[0]
        
        for d in dates:
            if d == current:
                streak += 1
                current -= timedelta(days=1)
            else:
                break
        return streak
