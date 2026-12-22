import pytest
from course_tracker.models import Student, Laboratory
from course_tracker.services import CourseService
from course_tracker.exceptions import DuplicateError, NotFoundError
def create_service():
    service = CourseService()
    service.add_student(Student("s001", "Анна Смирнова", "P3120"))
    service.add_laboratory(Laboratory("lab_01", "Базовые типы", max_score=100))
    return service
def test_add_student():
    service = CourseService()
    student = Student("s001", "Анна Смирнова", "P3120")
    service.add_student(student)
    assert "s001" in service.students
def test_duplicate_student():
    service = create_service()
    with pytest.raises(DuplicateError):
        service.add_student(Student("s001", "Пётр Иванов", "P3120"))
def test_submit_work():
    service = create_service()
    submission = service.submit_work("s001", "lab_01", 85)
    assert submission.score == 85
    assert submission.attempt == 1
def test_multiple_attempts():
    service = create_service()
    service.submit_work("s001", "lab_01", 60)
    service.submit_work("s001", "lab_01", 90)
    assert service.submissions[1].attempt == 2
    assert service.get_best_score("s001", "lab_01") == 90
def test_average_score():
    service = create_service()
    service.submit_work("s001", "lab_01", 60)
    service.submit_work("s001", "lab_01", 80)
    assert service.get_average_score("s001") == 70
def test_student_not_found():
    service = create_service()
    with pytest.raises(NotFoundError):
        service.submit_work("unknown", "lab_01", 50)
from course_tracker.iterators import (iter_submissions, get_accepted_submissions, get_missing_laboratories)
def test_iter_submissions():
    service = create_service()
    service.submit_work("s001", "lab_01", 80)
    service.submit_work("s001", "lab_01", 90)
    result = list(iter_submissions(service.submissions, student_id="s001"))
    assert len(result) == 2
def test_accepted_submissions():
    service = create_service()
    submission = service.submit_work("s001", "lab_01", 90)
    submission.status = "accepted"
    result = list(get_accepted_submissions(service.submissions))
    assert len(result) == 1
    assert result[0].status == "accepted"
def test_missing_laboratories():
    service = create_service()
    service.add_laboratory(Laboratory("lab_02", "Циклы", max_score=100))
    service.submit_work("s001", "lab_01", 80)
    result = list(get_missing_laboratories(service.students.values(), service.laboratories.values(), service.submissions))
    assert result == [("s001", "lab_02")]
from course_tracker.storage import JsonStorage
def test_storage_save_and_load(tmp_path):
    service = create_service()
    service.submit_work("s001", "lab_01", 85)
    filename = tmp_path / "course_tracker.json"
    storage = JsonStorage(filename)
    storage.save(service)
    new_service = CourseService()
    storage.load(new_service)
    assert "s001" in new_service.students
    assert "lab_01" in new_service.laboratories
    assert len(new_service.submissions) == 1
    assert new_service.submissions[0].score == 85
def test_snapshot_restore():
    service = create_service()
    snapshot = service.create_snapshot()
    service.add_student(Student("s002", "Пётр Иванов", "P3120"))
    service.restore_snapshot(snapshot)
    assert "s002" not in service.students
def test_undo():
    service = create_service()
    service.save_history()
    service.add_student(Student("s002", "Пётр Иванов", "P3120"))
    assert service.undo() is True
    assert "s002" not in service.students
from course_tracker.csv_storage import CsvStorage
def test_csv_export_and_import(tmp_path):
    service = create_service()
    service.submit_work("s001", "lab_01", 85)
    filename = tmp_path / "submissions.csv"
    storage = CsvStorage()
    storage.export_submissions(service, filename)
    new_service = create_service()
    storage.import_submissions(new_service, filename)
    assert len(new_service.submissions) == 1
    assert new_service.submissions[0].score == 85
def test_accept_submission():
    service = create_service()
    service.submit_work("s001", "lab_01", 85)
    service.accept_submission("s001", "lab_01", 1)
    assert service.submissions[0].status == "accepted"
def test_reject_submission():
    service = create_service()
    service.submit_work("s001", "lab_01", 85)
    service.reject_submission("s001", "lab_01", 1)
    assert service.submissions[0].status == "rejected"
def test_deactivate_student():
    service = create_service()
    service.deactivate_student("s001")
    assert service.students["s001"].is_active is False
def test_activate_student():
    service = create_service()
    service.deactivate_student("s001")
    service.activate_student("s001")
    assert service.students["s001"].is_active is True
def test_student_report():
    service = create_service()
    service.submit_work("s001", "lab_01", 80)
    report = service.get_student_report("s001")
    assert report["attempts"] == 1
    assert report["average_score"] == 80
    assert report["best_score"] == 80
def test_laboratory_report():
    service = create_service()
    service.submit_work("s001", "lab_01", 90)
    report = service.get_laboratory_report("lab_01")
    assert report["attempts"] == 1
    assert report["average_score"] == 90
def test_group_report():
    service = create_service()
    service.submit_work("s001", "lab_01", 80)
    report = service.get_group_report("P3120")
    assert report["students"] == 1
    assert report["attempts"] == 1
    assert report["average_score"] == 80
def test_snapshot_restore_after_new_student():
    service = create_service()
    snapshot = service.create_snapshot()
    service.add_student(Student("s002", "Пётр Иванов", "P3120"))
    service.restore_snapshot(snapshot)
    assert "s002" not in service.students