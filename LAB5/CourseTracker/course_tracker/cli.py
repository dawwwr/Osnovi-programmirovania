import tracemalloc
import logging
import shlex
from .services import CourseService
from .models import Student, Laboratory
from .storage import JsonStorage
from .csv_storage import CsvStorage
from .iterators import get_missing_for_student
logging.basicConfig(
    filename="course_tracker.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8",
    force=True
)
class CourseTrackerCLI:
    def __init__(self):
        logging.basicConfig(filename="course_tracker.log", level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s", encoding="utf-8")
        self.service = CourseService()
        self.json_storage = JsonStorage("data/course_tracker.json")
        self.csv_storage = CsvStorage()
        self.snapshots = {}
        self.json_storage.load(self.service)
    def run(self):
        print("CourseTracker. Введите help для списка команд.")
        while True:
            try:
                command = input("CourseTracker> ").strip()
                if not command:
                    continue
                parts = shlex.split(command)
                logging.info("Выполнена команда: %s", command)
                action = parts[0].lower()
                args = parts[1:]
                if action in ("exit", "quit"):
                    self.json_storage.save(self.service)
                    print("Данные сохранены. Выход.")
                    break
                elif action == "help":
                    self.show_help()
                elif action == "student":
                    self.handle_student(args)
                elif action == "lab":
                    self.handle_lab(args)
                elif action == "submit":
                    self.handle_submit(args)
                elif action == "history":
                    self.handle_history(args)
                elif action == "report":
                    self.handle_report(args)
                elif action == "missing":
                    self.handle_missing(args)
                elif action == "snapshot":
                    self.handle_snapshot(args)
                elif action == "undo":
                    if self.service.undo():
                        print("Последнее изменение отменено.")
                    else:
                        print("Нет изменений для отмены.")
                elif action == "accept":
                    submission = self.service.accept_submission(args[0], args[1], int(args[2]))
                    print("Работа принята.")
                elif action == "reject":
                    submission = self.service.reject_submission(args[0], args[1], int(args[2]))
                    print("Работа отклонена.")
                elif action == "list":
                    self.handle_list(args)
                elif action == "export":
                    self.handle_export(args)
                elif action == "import":
                    self.handle_import(args)
                elif action == "memory":
                    self.handle_memory()
                elif action == "save":
                    self.json_storage.save(self.service)
                    print("Данные сохранены.")
                else:
                    print("Неизвестная команда. Введите help.")
            except Exception as error:
                logging.exception("Ошибка выполнения команды")
                print(f"Ошибка: {error}")
    def show_help(self):
        print("""Команды: help, exit, save, student add ID "ФИО" GROUP, student list, lab add ID "Название" MAX_SCORE, lab list, submit STUDENT_ID LAB_ID SCORE, list submissions, export FILE.csv, history STUDENT_ID/LAB_ID, report student STUDENT_ID, missing STUDENT_ID, snapshot  createv NAME, snapshot restore NAME, undo,   import FILE.csv, memory""")
    def handle_student(self, args):
        if not args:
            print("Укажите действие.")
            return
        if args[0] == "add" and len(args) == 4:
            student = Student(args[1], args[2], args[3])
            self.service.save_history()
            self.service.add_student(student)
            print("Студент добавлен.")
        elif args[0] == "list":
            for student in self.service.students.values():
                print(student.student_id, student.full_name, student.group)
        elif args[0] == "search" and len(args) >= 2:
            query = " ".join(args[1:]).lower()
            for student in self.service.students.values():
                if query in student.full_name.lower() or query in student.student_id.lower():
                    print(student.student_id, student.full_name, student.group)
        elif args[0] == "show":
            self.handle_student_show(args[1:])
        elif args[0] == "deactivate" and len(args) == 2:
            self.service.deactivate_student(args[1])
            print("Студент деактивирован.")
        elif args[0] == "activate" and len(args) == 2:
            self.service.activate_student(args[1])
            print("Студент активирован.")
        else:
            print("Неверная команда student.")
    def handle_lab(self, args):
        if not args:
            print("Укажите действие.")
            return
        if args[0] == "add" and len(args) == 4:
            lab = Laboratory(args[1], args[2], max_score=float(args[3]))
            self.service.add_laboratory(lab)
            self.service.save_history()
            print("Лабораторная добавлена.")
        elif args[0] == "list":
            for lab in self.service.laboratories.values():
                print(lab.laboratory_id, lab.title, lab.max_score)
        elif args[0] == "show":
            self.handle_lab_show(args[1:])
        elif args[0] == "search" and len(args) >= 2:
            query = " ".join(args[1:]).lower()
            for lab in self.service.laboratories.values():
                if query in lab.title.lower() or query in lab.laboratory_id.lower():
                    print(lab.laboratory_id, lab.title, lab.max_score)
        else:
            print("Неверная команда lab.")
    def handle_submit(self, args):
        if len(args) != 3:
            print("Формат: submit STUDENT_ID LAB_ID SCORE")
            return
        self.service.save_history()
        submission = self.service.submit_work(args[0], args[1], float(args[2]))
        print(f"Работа отправлена. Попытка №{submission.attempt}")
    def handle_history(self, args):
        if len(args) != 2:
            print("Формат: history STUDENT_ID LAB_ID")
            return
        found = False
        for submission in self.service.submissions:
            if (submission.student_id == args[0] and submission.laboratory_id == args[1]):
                print(f"Попытка №{submission.attempt} | Балл: {submission.score} | Статус: {submission.status} | Дата: {submission.submitted_at}")
                found = True
        if not found:
            print("История попыток не найдена.")
    def handle_student_show(self, args):
        if len(args) != 1:
            print("Формат: student show ID")
            return
        student = self.service.students.get(args[0])
        if student is None:
            print("Студент не найден.")
            return
        print("ID:", student.student_id)
        print("ФИО:", student.full_name)
        print("Группа:", student.group)
        print("Дата регистрации:", student.registration_date)
        print("Активен:", student.is_active)
    def handle_lab_show(self, args):
        if len(args) != 1:
            print("Формат: lab show ID")
            return
        lab = self.service.laboratories.get(args[0])
        if lab is None:
            print("Лабораторная не найдена.")
            return
        print("ID:", lab.laboratory_id)
        print("Название:", lab.title)
        print("Описание:", lab.description)
        print("Максимальный балл:", lab.max_score)
        print("Срок сдачи:", lab.deadline)
        print("Теги:", ", ".join(sorted(lab.tags)))
    def handle_list(self, args):
        if args == ["submissions"]:
            for submission in self.service.submissions:
                print(submission.student_id, submission.laboratory_id, submission.attempt, submission.score, submission.status)
        else:
            print("Формат: list submissions")
    def handle_export(self, args):
        if len(args) != 1:
            print("Формат: export FILE.csv")
            return
        self.csv_storage.export_submissions(self.service, args[0])
        print("Экспорт завершён.")
    def handle_import(self, args):
        if len(args) != 1:
            print("Формат: import FILE.csv")
            return
        self.csv_storage.import_submissions(self.service, args[0])
        self.json_storage.save(self.service)
        print("Импорт завершён. Данные сохранены.")
    def handle_report(self, args):
        if len(args) != 2:
            print("Формат: report student ID, report lab ID или report group NAME")
            return
        if args[0] == "student":
            report = self.service.get_student_report(args[1])
            print("Студент:", report["student"])
            print("Группа:", report["group"])
            print("Количество попыток:", report["attempts"])
            print("Средний балл:", round(report["average_score"], 2))
            print("Лучший балл:", report["best_score"])
        elif args[0] == "lab":
            report = self.service.get_laboratory_report(args[1])
            print("Лабораторная:", report["laboratory"])
            print("Количество попыток:", report["attempts"])
            print("Средний балл:", round(report["average_score"], 2))
            print("Лучший балл:", report["best_score"])
        elif args[0] == "group":
            report = self.service.get_group_report(args[1])
            print("Группа:", report["group"])
            print("Количество студентов:", report["students"])
            print("Количество попыток:", report["attempts"])
            print("Средний балл:", round(report["average_score"], 2))
        else:
            print("Неизвестный тип отчёта.")
    def handle_missing(self, args):
        if len(args) != 1:
            print("Формат: missing STUDENT_ID")
            return

        student_id = args[0]
        if student_id not in self.service.students:
            print("Студент не найден.")
            return
        missing = list(get_missing_for_student(student_id, self.service.laboratories.values(), self.service.submissions))
        if not missing:
            print("Все лабораторные работы сданы.")
            return
        print("Несданные лабораторные:")
        for lab in missing:
            print(lab.laboratory_id, lab.title)
    def handle_snapshot(self, args):
        if len(args) != 2:
            print("Формат: snapshot create NAME или snapshot restore NAME")
            return
        action, name = args
        if action == "create":
            self.snapshots[name] = self.service.create_snapshot()
            print("Снимок создан.")
        elif action == "restore":
            if name not in self.snapshots:
                print("Снимок не найден.")
                return
            self.service.restore_snapshot(self.snapshots[name])
            print("Состояние восстановлено.")
        else:
            print("Неизвестное действие snapshot.")
    def handle_memory(self):
        tracemalloc.start()
        submissions_list = list(self.service.submissions)
        list_size = tracemalloc.get_traced_memory()[1]
        del submissions_list
        tracemalloc.stop()
        tracemalloc.start()
        submissions_generator = (
            submission for submission in self.service.submissions
        )
        generator_size = tracemalloc.get_traced_memory()[1]
        del submissions_generator
        tracemalloc.stop()
        print("Анализ использования памяти:")
        print("Список:", list_size, "байт")
        print("Генератор:", generator_size, "байт")