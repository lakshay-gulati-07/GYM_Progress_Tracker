from dataclasses import dataclass, field, asdict
from typing import List, Optional
from datetime import datetime

@dataclass
class Set:
    reps: int
    weight: float
    set_type: str = "Working" # e.g. "Working", "Warmup", "Drop Set", "Failure"
    rpe: Optional[int] = None
    rest_time: Optional[int] = None # in seconds

@dataclass
class Exercise:
    name: str
    sets: List[Set] = field(default_factory=list)
    notes: Optional[str] = None

@dataclass
class Workout:
    name: str
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    exercises: List[Exercise] = field(default_factory=list)
    duration: Optional[int] = None # in minutes
    completed: bool = True

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        # Nested deserialization
        exercises_data = data.pop("exercises", [])
        exercises = []
        for ex_data in exercises_data:
            sets_data = ex_data.pop("sets", [])
            sets = [Set(**s) for s in sets_data]
            exercises.append(Exercise(sets=sets, **ex_data))
        return cls(exercises=exercises, **data)
