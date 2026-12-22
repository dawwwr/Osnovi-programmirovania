import csv
from pathlib import Path
from datetime import datetime
from .models import Submission
from .exceptions import StorageError
class CsvStorage:
    def export_submissions(self, service, filename):
        fields = ["student_id", "laboratory_id", "attempt", "score", "submitted_at", "comment", "status"]
        try:
            path = Path(filename)
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.DictWriter(file, fieldnames=fields)
                writer.writeheader()
                for submission in service.submissions:
                    writer.writerow({
                        "student_id": submission.student_id,
                        "laboratory_id": submission.laboratory_id,
                        "attempt": submission.attempt,
                        "score": submission.score,
                        "submitted_at": submission.submitted_at.isoformat(),
                        "comment": submission.comment,
                        "status": submission.status
                    })
        except OSError as error:
            raise StorageError(f"Ошибка экспорта CSV: {error}") from error
    def import_submissions(self, service, filename):
        try:
            with open(filename, "r", newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                imported = []
                for row in reader:
                    submission = Submission(
                        student_id=row["student_id"],
                        laboratory_id=row["laboratory_id"],
                        attempt=int(row["attempt"]),
                        score=float(row["score"]),
                        submitted_at=datetime.fromisoformat(row["submitted_at"]),
                        comment=row["comment"],
                        status=row["status"]
                    )
                    if submission.student_id not in service.students:
                        raise ValueError("Студент не найден")
                    if submission.laboratory_id not in service.laboratories:
                        raise ValueError("Лабораторная не найдена")
                    imported.append(submission)
                service.submissions.extend(imported)
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise StorageError(f"Ошибка импорта CSV: {error}") from error
