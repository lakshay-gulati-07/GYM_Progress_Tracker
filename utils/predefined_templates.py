from typing import List
from models.template_model import Template, TemplateExercise

PREDEFINED_TEMPLATES = [
    Template(
        name="Push Day (PPL)",
        description="Focus on Chest, Shoulders, and Triceps.",
        exercises=[
            TemplateExercise(name="Bench Press", target_sets=3, target_reps="8-12"),
            TemplateExercise(name="Overhead Press", target_sets=3, target_reps="8-12"),
            TemplateExercise(name="Incline Dumbbell Press", target_sets=3, target_reps="10-15"),
            TemplateExercise(name="Lateral Raises", target_sets=4, target_reps="15-20"),
            TemplateExercise(name="Tricep Pushdowns", target_sets=3, target_reps="12-15"),
        ]
    ),
    Template(
        name="Pull Day (PPL)",
        description="Focus on Back and Biceps.",
        exercises=[
            TemplateExercise(name="Deadlifts", target_sets=3, target_reps="5-8"),
            TemplateExercise(name="Pull-ups / Lat Pulldowns", target_sets=3, target_reps="8-12"),
            TemplateExercise(name="Bent Over Rows", target_sets=3, target_reps="8-12"),
            TemplateExercise(name="Face Pulls", target_sets=3, target_reps="15-20"),
            TemplateExercise(name="Bicep Curls", target_sets=3, target_reps="10-15"),
        ]
    ),
    Template(
        name="Leg Day (PPL)",
        description="Focus on Quads, Hamstrings, and Calves.",
        exercises=[
            TemplateExercise(name="Squats", target_sets=3, target_reps="8-12"),
            TemplateExercise(name="Leg Press", target_sets=3, target_reps="10-15"),
            TemplateExercise(name="Leg Curls", target_sets=3, target_reps="12-15"),
            TemplateExercise(name="Leg Extensions", target_sets=3, target_reps="12-15"),
            TemplateExercise(name="Calf Raises", target_sets=4, target_reps="15-20"),
        ]
    ),
    Template(
        name="Bro Split - Chest",
        description="International Chest Day.",
        exercises=[
            TemplateExercise(name="Barbell Bench Press", target_sets=4, target_reps="8-10"),
            TemplateExercise(name="Incline DB Press", target_sets=3, target_reps="10-12"),
            TemplateExercise(name="Chest Flys", target_sets=3, target_reps="12-15"),
            TemplateExercise(name="Dips", target_sets=3, target_reps="Failure"),
        ]
    ),
    Template(
        name="Full Body Routine",
        description="3-day full body split for general fitness.",
        exercises=[
            TemplateExercise(name="Squats", target_sets=3, target_reps="8-12"),
            TemplateExercise(name="Bench Press", target_sets=3, target_reps="8-12"),
            TemplateExercise(name="Rows", target_sets=3, target_reps="8-12"),
            TemplateExercise(name="Overhead Press", target_sets=3, target_reps="8-12"),
            TemplateExercise(name="Plank", target_sets=3, target_reps="60s"),
        ]
    )
]
