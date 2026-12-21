from dataclasses import dataclass, field, asdict
from typing import List, Optional

@dataclass
class TemplateExercise:
    name: str
    target_sets: int
    target_reps: str # e.g. "8-12"

@dataclass
class Template:
    name: str
    description: Optional[str] = None
    exercises: List[TemplateExercise] = field(default_factory=list)

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        exercises_data = data.pop("exercises", [])
        exercises = [TemplateExercise(**ex) for ex in exercises_data]
        return cls(exercises=exercises, **data)
