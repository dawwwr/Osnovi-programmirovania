class CourseTrackerError(Exception):
    """Базовая ошибка приложения."""
class ValidationError(CourseTrackerError):
    """Ошибка проверки данных."""
class DuplicateError(CourseTrackerError):
    """Объект уже существует."""
class NotFoundError(CourseTrackerError):
    """Объект не найден."""
class StorageError(CourseTrackerError):
    """Ошибка хранения данных."""