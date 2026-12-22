import json
from pathlib import Path
from dataclasses import asdict
from datetime import date, datetime
from .models import Student, Laboratory, Submission
from .exceptions import StorageError
class JsonStorage:
    def __init__(self, filename):
        self.filename = Path(filename)
    def save(self, service):
        data = {
            "students": [asdict(s) for s in service.students.values()],
            "laboratories": [asdict(lab) for lab in service.laboratories.values()],
            "submissions": [asdict(s) for s in service.submissions]
        }
        for students in data["students"]:
            students["registration_date"] = students["registration_date"].isoformat()
        for lab in data["laboratories"]:
            if lab["deadline"] is not None:
                lab["deadline"] = lab["deadline"].isoformat()
            lab["tags"] = list(lab["tags"])
        for submission in data["submissions"]:
            submission["submitted_at"] = submission["submitted_at"].isoformat()
        temp_file = self.filename.with_suffix(".tmp")
        try:
            self.filename.parent.mkdir(parents=True, exist_ok=True)
            with open(temp_file, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
            temp_file.replace(self.filename)
        except OSError as error:
            raise StorageError(f"Ошибка сохранения: {error}") from error
    def load(self, service):
        if not self.filename.exists():
            return
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                data = json.load(file)
            service.students.clear()
            service.laboratories.clear()
            service.submissions.clear()
            for item in data["students"]:
                item["registration_date"] = date.fromisoformat(item["registration_date"])
                student = Student(**item)
                service.students[student.student_id] = student
            for item in data["laboratories"]:
                if item["deadline"] is not None:
                    item["deadline"] = date.fromisoformat(item["deadline"])
                item["tags"] = set(item["tags"])
                lab = Laboratory(**item)
                service.laboratories[lab.laboratory_id] = lab
            for item in data["submissions"]:
                item["submitted_at"] = datetime.fromisoformat(item["submitted_at"])
                service.submissions.append(Submission(**item))
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise StorageError(f"Ошибка загрузки: {error}") from error
