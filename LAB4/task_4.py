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
class Student:
    def __init__(self, student_id: str, name: str):
        if not self.is_valid_id(student_id):
            raise ValueError("Некорректный ID студента")
        if not name.strip():
            raise ValueError("Имя студента не может быть пустым")
        self.student_id = student_id
        self.name = name
        self.__submissions = []
    @staticmethod
    def is_valid_id(student_id: str) -> bool:
        return isinstance(student_id, str) and bool(student_id.strip())
    @classmethod
    def from_full_name(cls, student_id: str, full_name: str):
        return cls(student_id, full_name.strip())
    def add_submission(self, submission: Submission):
        if not isinstance(submission, Submission):
            raise TypeError("Ожидается объект Submission")
        if submission.student_id != self.student_id:
            raise ValueError("Работа принадлежит другому студенту")
        self.__submissions.append(submission)
    @property
    def submissions(self):
        return tuple(self.__submissions)
    @property
    def average_score(self):
        if not self.__submissions:
            return 0.0
        return sum(s.score for s in self.__submissions) / len(self.__submissions)
    def best_score(self, laboratory_id):
        scores = [s.score for s in self.__submissions if s.laboratory_id == laboratory_id]
        return max(scores) if scores else None
    def sorted_submissions(self):
        return sorted(self.__submissions, key=lambda s: (s.attempt, s.score))
    def __len__(self):
        return len(self.__submissions)
    def __iter__(self):
        return iter(self.submissions)
    def __str__(self):
        return f"Студент {self.name}, ID: {self.student_id}"
    def __repr__(self):
        return (f"Student(student_id={self.student_id!r}, name={self.name!r}, submissions={self.__submissions!r})")
class Course:
    def __init__(self):
        self.__students = {}
    def add_student(self, student: Student):
        if not isinstance(student, Student):
            raise TypeError("Ожидается объект Student")
        if student.student_id in self.__students:
            raise ValueError("Студент уже зарегистрирован")
        self.__students[student.student_id] = student
    def get_student(self, student_id):
        if student_id not in self.__students:
            raise KeyError("Студент не найден")
        return self.__students[student_id]
    def submit(self, submission: Submission):
        student = self.get_student(submission.student_id)
        student.add_submission(submission)
    def top_students(self, limit=3):
        if limit < 0:
            raise ValueError("Количество студентов не может быть отрицательным")
        return sorted(self.__students.values(), key=lambda student: student.average_score, reverse=True)[:limit]
    def __contains__(self, student_id):
        return student_id in self.__students
    def __len__(self):
        return len(self.__students)
    def __iter__(self):
        return iter(self.__students.values())
course = Course()
student1 = Student.from_full_name("S001", "Анна Иванова")
student2 = Student("S002", "Иван Петров")
course.add_student(student1)
course.add_student(student2)
course.submit(Submission("S001", "LAB1", 1, 75.0, "Есть ошибки"))
course.submit(Submission("S001", "LAB1", 2, 90.0, "Исправлено"))
course.submit(Submission("S002", "LAB1", 1, 85.0))
print(student1)
print(repr(student1))
print("Попыток:", len(student1))
print("Средний балл:", student1.average_score)
print("Лучший результат:", student1.best_score("LAB1"))
print("Студентов на курсе:", len(course))
print("Есть ли S001:", "S001" in course)
print("\nРаботы студента:")
for submission in student1:
    print(submission)
print("\nОтсортированные работы:")
for submission in student1.sorted_submissions():
    print(submission)
print("\nТоп студентов:")
for student in course.top_students():
    print(student.name, student.average_score)
