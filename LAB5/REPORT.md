# Лабораторная работа № 5. Итоговое консольное приложение «CourseTracker»
```mermaid
classDiagram
    class Student {
        +str student_id
        +str full_name
        +str group
        +date registration_date
        +bool is_active
        +__post_init__()
    }

    class Laboratory {
        +str laboratory_id
        +str title
        +str description
        +float max_score
        +date deadline
        +set tags
        +__post_init__()
    }

    class Submission {
        +str student_id
        +str laboratory_id
        +int attempt
        +float score
        +datetime submitted_at
        +str comment
        +str status
        +__post_init__()
    }

    class CourseService {
        +dict students
        +dict laboratories
        +list submissions
        +add_student()
        +add_laboratory()
        +submit_work()
        +accept_submission()
        +reject_submission()
        +get_best_score()
        +get_average_score()
        +get_student_report()
        +get_laboratory_report()
        +get_group_report()
        +create_snapshot()
        +restore_snapshot()
        +save_history()
        +undo()
    }

    class JsonStorage {
        +Path filename
        +save(service)
        +load(service)
    }

    class CsvStorage {
        +export_submissions(service, filename)
        +import_submissions(service, filename)
    }

    class CourseTrackerCLI {
        +run()
        +handle_student()
        +handle_laboratory()
        +handle_submit()
        +handle_report()
        +handle_memory()
    }

    class CourseTrackerError
    class ValidationError
    class DuplicateError
    class NotFoundError
    class StorageError

    CourseService o-- Student
    CourseService o-- Laboratory
    CourseService o-- Submission

    JsonStorage ..> CourseService
    CsvStorage ..> CourseService
    CourseTrackerCLI ..> CourseService

    CourseTrackerError <|-- ValidationError
    CourseTrackerError <|-- DuplicateError
    CourseTrackerError <|-- NotFoundError
    CourseTrackerError <|-- StorageError
```
