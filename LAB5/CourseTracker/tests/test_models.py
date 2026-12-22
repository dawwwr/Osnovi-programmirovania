import pytest
from course_tracker.models import Student, Laboratory, Submission
from course_tracker.exceptions import ValidationError
def test_student_is_created():
    student = Student("s001", "Анна Смирнова", "P3120")
    assert student.student_id == "s001"
    assert student.full_name == "Анна Смирнова"
    assert student.group == "P3120"
def test_student_rejects_empty_id():
    with pytest.raises(ValidationError):
        Student("", "Анна Смирнова", "P3120")
def test_student_rejects_empty_name():
    with pytest.raises(ValidationError):
        Student("s001", "", "P3120")
def test_laboratory_is_created():
    lab = Laboratory(
        "lab_01",
        "Базовые типы",
        max_score=100,
        tags={"Python", "Types"}
    )
    assert lab.laboratory_id == "lab_01"
    assert lab.max_score == 100
    assert lab.tags == {"python", "types"}
def test_laboratory_rejects_invalid_score():
    with pytest.raises(ValidationError):
        Laboratory("lab_01", "Базовые типы", max_score=0)
def test_submission_is_created():
    submission = Submission("s001", "lab_01", 1, 85)
    assert submission.student_id == "s001"
    assert submission.score == 85
    assert submission.status == "submitted"
def test_submission_rejects_invalid_score():
    with pytest.raises(ValidationError):
        Submission("s001", "lab_01", 1, 101)