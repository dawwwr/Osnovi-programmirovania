def iter_submissions(submissions, student_id=None, laboratory_id=None):
    """Итератор для перебора попыток с фильтрацией."""
    for submission in submissions:
        if student_id is not None and submission.student_id != student_id:
            continue
        if laboratory_id is not None and submission.laboratory_id != laboratory_id:
            continue
        yield submission
def get_accepted_submissions(submissions):
    """Генератор принятых работ."""
    for submission in submissions:
        if submission.status == "accepted":
            yield submission
def get_missing_laboratories(students, laboratories, submissions):
    """Находит лабораторные, которые студент ещё не сдавал."""
    submitted = {
        (submission.student_id, submission.laboratory_id)
        for submission in submissions
    }
    for student in students:
        for laboratory in laboratories:
            if (student.student_id, laboratory.laboratory_id) not in submitted:
                yield student.student_id, laboratory.laboratory_id
def get_missing_for_student(student_id, laboratories, submissions):
    submitted = {
        submission.laboratory_id
        for submission in submissions
        if submission.student_id == student_id
    }
    for laboratory in laboratories:
        if laboratory.laboratory_id not in submitted:
            yield laboratory
