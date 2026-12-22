from .models import Student, Laboratory, Submission
from .exceptions import DuplicateError, NotFoundError
import copy
class CourseService:
    def __init__(self):
        self.students = {}
        self.laboratories = {}
        self.submissions = []
    def create_snapshot(self):
        return copy.deepcopy({
            "students": self.students,
            "laboratories": self.laboratories,
            "submissions": self.submissions
        })
    def restore_snapshot(self, snapshot):
        self.students = copy.deepcopy(snapshot["students"])
        self.laboratories = copy.deepcopy(snapshot["laboratories"])
        self.submissions = copy.deepcopy(snapshot["submissions"])
    def undo(self):
        if not hasattr(self, "_history") or not self._history:
            return False
        snapshot = self._history.pop()
        self.restore_snapshot(snapshot)
        return True
    def save_history(self):
        if not hasattr(self, "_history"):
            self._history = []
        self._history.append(self.create_snapshot())
    def add_student(self, student):
        if student.student_id in self.students:
            raise DuplicateError("Такой студент уже существует")
        self.students[student.student_id] = student
    def add_laboratory(self, laboratory):
        if laboratory.laboratory_id in self.laboratories:
            raise DuplicateError("Такая лабораторная уже существует")
        self.laboratories[laboratory.laboratory_id] = laboratory
    def submit_work(self, student_id, laboratory_id, score, comment=""):
        if student_id not in self.students:
            raise NotFoundError("Студент не найден")
        if laboratory_id not in self.laboratories:
            raise NotFoundError("Лабораторная не найдена")
        lab = self.laboratories[laboratory_id]
        if not 0 <= score <= lab.max_score:
            raise ValueError("Балл выходит за допустимые пределы")
        attempts = [submission for submission in self.submissions if submission.student_id == student_id and submission.laboratory_id == laboratory_id]
        attempt_number = len(attempts) + 1
        submission = Submission(student_id=student_id, laboratory_id=laboratory_id, attempt=attempt_number, score=score, comment=comment)
        self.submissions.append(submission)
        return submission
    def get_best_score(self, student_id, laboratory_id):
        attempts = [submission.score for submission in self.submissions if submission.student_id == student_id and submission.laboratory_id == laboratory_id]
        return max(attempts, default=0)
    def get_average_score(self, student_id):
        scores = [submission.score for submission in self.submissions if submission.student_id == student_id]
        if not scores:
            return 0
        return sum(scores) / len(scores)
    def accept_submission(self, student_id, laboratory_id, attempt):
        for submission in self.submissions:
            if (submission.student_id == student_id and submission.laboratory_id == laboratory_id and submission.attempt == attempt):
                submission.status = "accepted"
                return submission
        raise NotFoundError("Попытка не найдена")
    def reject_submission(self, student_id, laboratory_id, attempt):
        for submission in self.submissions:
            if (submission.student_id == student_id and submission.laboratory_id == laboratory_id and submission.attempt == attempt):
                submission.status = "rejected"
                return submission
        raise NotFoundError("Попытка не найдена")
    def deactivate_student(self, student_id):
        if student_id not in self.students:
            raise NotFoundError("Студент не найден")
        self.students[student_id].is_active = False
    def activate_student(self, student_id):
        if student_id not in self.students:
            raise NotFoundError("Студент не найден")
        self.students[student_id].is_active = True
    def get_student_report(self, student_id):
        if student_id not in self.students:
            raise NotFoundError("Студент не найден")
        student = self.students[student_id]
        submissions = [submission for submission in self.submissions if submission.student_id == student_id]
        return {
            "student": student.full_name,
            "group": student.group,
            "attempts": len(submissions),
            "average_score": self.get_average_score(student_id),
            "best_score": max((s.score for s in submissions), default=0)
        }
    def get_laboratory_report(self, laboratory_id):
        if laboratory_id not in self.laboratories:
            raise NotFoundError("Лабораторная не найдена")
        lab = self.laboratories[laboratory_id]
        submissions = [submission for submission in self.submissions if submission.laboratory_id == laboratory_id]
        scores = [submission.score for submission in submissions]
        return {
            "laboratory": lab.title,
            "attempts": len(submissions),
            "average_score": sum(scores) / len(scores) if scores else 0,
            "best_score": max(scores, default=0)
        }
    def get_group_report(self, group):
        students = [student for student in self.students.values() if student.group == group]
        if not students:
            raise NotFoundError("Группа не найдена")
        student_ids = {student.student_id for student in students}
        submissions = [submission for submission in self.submissions if submission.student_id in student_ids]
        scores = [submission.score for submission in submissions]
        return {
            "group": group,
            "students": len(students),
            "attempts": len(submissions),
            "average_score": sum(scores) / len(scores) if scores else 0
        }
    