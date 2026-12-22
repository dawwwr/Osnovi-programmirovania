from dataclasses import dataclass, field
from datetime import date, datetime
from .exceptions import ValidationError
@dataclass
class Student:
    student_id: str
    full_name: str
    group: str
    registration_date: date = field(default_factory=date.today)
    is_active: bool = True
    def __post_init__(self):
        if not self.student_id or " " in self.student_id:
            raise ValidationError("Некорректный ID студента")
        if not self.full_name.strip():
            raise ValidationError("Имя не может быть пустым")
        if not self.group.strip():
            raise ValidationError("Группа не может быть пустой")
@dataclass
class Laboratory:
    laboratory_id: str
    title: str
    description: str = ""
    max_score: float = 100
    deadline: date | None = None
    tags: set[str] = field(default_factory=set)
    def __post_init__(self):
        if not self.laboratory_id.strip():
            raise ValidationError("Некорректный ID лабораторной")
        if not self.title.strip():
            raise ValidationError("Название не может быть пустым")
        if self.max_score <= 0:
            raise ValidationError("Максимальный балл должен быть положительным")
        self.tags = {tag.strip().lower() for tag in self.tags}
        if "" in self.tags:
            raise ValidationError("Теги не могут быть пустыми")
@dataclass
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    submitted_at: datetime = field(default_factory=datetime.now)
    comment: str = ""
    status: str = "submitted"
    def __post_init__(self):
        if self.attempt <= 0:
            raise ValidationError("Номер попытки должен быть положительным")
        if not 0 <= self.score <= 100:
            raise ValidationError("Результат должен быть от 0 до 100")
        if self.status not in {"submitted", "accepted", "rejected"}:
            raise ValidationError("Некорректный статус")