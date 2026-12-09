from abc import ABC, abstractmethod
from datetime import datetime
from dataclasses import dataclass
@dataclass
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""
    def __post_init__(self):
        if not self.student_id.strip():
            raise ValueError("ID студента не может быть пустым")
        if not self.laboratory_id.strip():
            raise ValueError("ID лабораторной не может быть пустым")
        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным")
        if not 0 <= self.score <= 100:
            raise ValueError("Оценка должна быть от 0 до 100")
# Общий абстрактный класс событий
class CourseEvent(ABC):
    def __init__(self, created_at=None):
        self._created_at = created_at or datetime.now()
    @property
    def created_at(self):
        return self._created_at
    @property
    @abstractmethod
    def student_id(self):
        pass
    @abstractmethod
    def describe(self) -> str:
        pass
# Событие сдачи лабораторной
class SubmissionEvent(CourseEvent):
    def __init__(self, submission: Submission, created_at=None):
        super().__init__(created_at)
        self.submission = submission
    @property
    def student_id(self):
        return self.submission.student_id
    def describe(self):
        return (f"Студент {self.student_id} сдал {self.submission.laboratory_id}, попытка №{self.submission.attempt}, оценка: {self.submission.score}")
# Событие посещения занятия
class AttendanceEvent(CourseEvent):
    def __init__(self, student_id, lesson, present=True, created_at=None):
        super().__init__(created_at)
        self._student_id = student_id
        self.lesson = lesson
        self.present = present
    @property
    def student_id(self):
        return self._student_id
    def describe(self):
        status = "присутствовал" if self.present else "отсутствовал"
        return f"Студент {self.student_id} {status} на занятии {self.lesson}"
# Событие текстового комментария
class CommentEvent(CourseEvent):
    def __init__(self, student_id, text, created_at=None):
        super().__init__(created_at)
        self._student_id = student_id
        self.text = text
    @property
    def student_id(self):
        return self._student_id
    def describe(self):
        return f"Комментарий студенту {self.student_id}: {self.text}"
# Новое событие — срок сдачи
class DeadlineEvent(CourseEvent):
    def __init__(self, student_id, title, deadline, created_at=None):
        super().__init__(created_at)
        self._student_id = student_id
        self.title = title
        self.deadline = deadline
    @property
    def student_id(self):
        return self._student_id
    def describe(self):
        return (f"Студенту {self.student_id} назначен срок сдачи {self.title}: {self.deadline}")
# Журнал событий
class CourseJournal:
    def __init__(self):
        self.__events = []
    def add_event(self, event):
        if not isinstance(event, CourseEvent):
            raise TypeError("Ожидается объект CourseEvent")
        self.__events.append(event)
    def __len__(self):
        return len(self.__events)
    def __iter__(self):
        return iter(tuple(self.__events))
    def __getitem__(self, index):
        if isinstance(index, slice):
            return tuple(self.__events[index])
        return self.__events[index]
    def __str__(self):
        return f"Журнал курса: {len(self)} событий"
    def __repr__(self):
        return f"CourseJournal(events={self.__events!r})"
    def events_for_student(self, student_id):
        for event in self.__events:
            if event.student_id == student_id:
                yield event
    def events_by_type(self, event_type):
        if not isinstance(event_type, type) or not issubclass(event_type, CourseEvent):
            raise TypeError("Нужен класс события, наследующий CourseEvent")
        for event in self.__events:
            if isinstance(event, event_type):
                yield event
    def summary(self):
        result = {}
        for event in self.__events:
            name = type(event).__name__
            result[name] = result.get(name, 0) + 1
        return {
            "total": len(self.__events),
            "by_type": result
        }
# Полиморфная временная шкала
def render_timeline(events) -> str:
    lines = []
    for event in events:
        time = event.created_at.strftime("%d.%m.%Y %H:%M:%S")
        lines.append(f"[{time}] {event.describe()}")
    return "\n".join(lines)
# Отдельный итерируемый объект оценок
class ScoreView:
    def __init__(self, journal):
        self.journal = journal
    def __iter__(self):
        for event in self.journal:
            if isinstance(event, SubmissionEvent):
                yield event.submission.score
# Ленивое представление с фильтром
class FilteredJournalView:
    def __init__(self, journal, predicate):
        self.journal = journal
        self.predicate = predicate
    def __iter__(self):
        for event in self.journal:
            if self.predicate(event):
                yield event
# Именованная функция для фильтрации
def is_attendance(event):
    return isinstance(event, AttendanceEvent)
journal = CourseJournal()
# Создаём события для трёх студентов
journal.add_event(SubmissionEvent(Submission("S001", "LAB1", 1, 70.0)))
journal.add_event(AttendanceEvent("S001", "Математика"))
journal.add_event(CommentEvent("S001", "Хорошая работа"))
journal.add_event(SubmissionEvent(Submission("S001", "LAB1", 2, 90.0)))
journal.add_event(AttendanceEvent("S002", "Программирование"))
journal.add_event(SubmissionEvent(Submission("S002", "LAB2", 1, 85.0)))
journal.add_event(CommentEvent("S002", "Нужно исправить ошибки"))
journal.add_event(AttendanceEvent("S003", "Математика", False))
journal.add_event(SubmissionEvent(Submission("S003", "LAB1", 1, 95.0)))
journal.add_event(CommentEvent("S003", "Отличный результат"))
# Дополнительное событие — срок сдачи
journal.add_event(DeadlineEvent("S001", "LAB3", "20.12.2026"))
# 1. Информация о журнале
print(journal)
print("Количество событий:", len(journal))
# 2. Обход всех событий
print("\nВсе события:")
for event in journal:
    print(event.describe())
# 3. События конкретного студента
print("\nСобытия студента S001:")
for event in journal.events_for_student("S001"):
    print(event.describe())
# 4. События конкретного типа
print("\nПосещения:")
for event in journal.events_by_type(AttendanceEvent):
    print(event.describe())
# 5. Срез журнала
print("\nПервые три события:")
for event in journal[:3]:
    print(event.describe())
# 6. Временная шкала
print("\nВременная шкала:")
print(render_timeline(journal))
# 7. Статистика оценок
scores = ScoreView(journal)
score_values = list(scores)
if score_values:
    print("\nОценки:", score_values)
    print("Количество оценок:", len(score_values))
    print("Средняя оценка:", sum(score_values) / len(score_values))
    print("Максимальная оценка:", max(score_values))
# Повторный обход ScoreView
print("Повторный обход:", list(scores))
# 8. Фильтрация именованной функцией
attendance_view = FilteredJournalView(journal, is_attendance)
print("\nФильтрация именованной функцией:")
for event in attendance_view:
    print(event.describe())
# 9. Фильтрация через lambda
high_score_view = FilteredJournalView(journal, lambda event: (isinstance(event, SubmissionEvent) and event.submission.score >= 90))
print("\nОценки от 90:")
for event in high_score_view:
    print(event.describe())
# 10. Повторный обход FilteredJournalView
print("\nПовторный обход представления:")
for event in attendance_view:
    print(event.describe())
# 11. Сводка
print("\nСтатистика журнала:")
print(journal.summary())

