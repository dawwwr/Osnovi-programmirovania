# Лабораторная работа № 4. Итераторы, генераторы и объектная модель Python
## Задание 1. Протокол итерации
Запускаем код:
```python
values = [10, 20, 30]
iterator = iter(values)

print(iterator is values)
print(iter(iterator) is iterator)
print(next(iterator))
print(next(iterator))
print(next(iterator))
print(next(iterator))
```
Результат:
```text
Traceback (most recent call last):
  File "/Users/dashastrepetkova/values = [10, 20, 30].py", line 9, in <module>
    print(next(iterator))
StopIteration
```
- `values` — обычный список.
- `iter(values)` создаёт итератор для списка.
- `iterator is values` проверяет, являются ли список и итератор одним объектом.
- `iter(iterator) is iterator` проверяет, возвращает ли итератор сам себя.

Каждый `next()` извлекает следующий элемент.
В списке только три элемента. После трёх вызовов `next()` итератор исчерпан. Четвёртый вызов вызывает исключение StopIteration.
Запускаем код:
```python
def consume(iterable) -> list:
    """Собирает элементы iterable, вручную используя iter() и next()."""
    iterator = iter(iterable)
    result = []
    while True:
        try:
            item = next(iterator)
            result.append(item)
        except StopIteration:
            break
    return result
```
- `iter(iterable)` — получаем итератор.
- `result = []` — создаём пустой список.
- `next(iterator)` — получаем очередной элемент.
- `append()` — добавляем элемент в результат.
- `StopIteration` — сигнализирует, что элементы закончились.
- `return result` — возвращаем собранный список.

Запускаем примеры:
```python
print(consume([1, 2, 3]))
print(consume((4, 5, 6)))
print(consume('hello'))
print(consume(range(5)))
# частичный итератор
iterator = iter([10, 20, 30, 40])
print(next(iterator))
print(next(iterator))
print(consume(iterator))
#повторный обход
values = [1, 2, 3]
print(consume(values))
print(consume(values))
iterator = iter(values)
print(consume(iterator))
print(consume(iterator))
```
Результат:
```text
[1, 2, 3]
[4, 5, 6]
['h', 'e', 'l', 'l', 'o']
[0, 1, 2, 3, 4]
10
20
[30, 40]
[1, 2, 3]
[1, 2, 3]
[1, 2, 3]
[]
```
Итератор уже прошёл два элемента. Функция `consume()` продолжает чтение с текущей позиции, а не начинает сначала.
Список — итерируемый объект. При каждом вызове `iter(values)` создаётся новый итератор с самого начала. Итератор хранит своё текущее состояние. После первого полного обхода он исчерпывается, поэтому повторный обход возвращает пустой список.
### Практическое расширение
Запускаем код:
```python
def my_enumerate(iterable, start=0):
    iterator = iter(iterable)
    index = start
    while True:
        try:
            item = next(iterator)
        except StopIteration:
            break
        yield index, item
        index += 1
print(list(my_enumerate(["apple", "banana", "orange"])))
print(list(my_enumerate("cat", start=1)))
def my_zip(first, second):
    iterator1 = iter(first)
    iterator2 = iter(second)
    while True:
        try:
            item1 = next(iterator1)
            item2 = next(iterator2)
        except StopIteration:
            break
        yield item1, item2
print(list(my_zip([1, 2, 3], ["a", "b", "c"])))
print(list(my_zip("cat", "dog")))
print(list(my_zip([1, 2, 3, 4], ["a", "b"])))
#Проверка генераторов
def generator():
    yield 10
    yield 20
    yield 30
print(consume(generator()))
print(list(my_enumerate(generator(), start=1)))
print(list(my_zip(generator(), "abc")))
```
Результат:
```text
[(0, 'apple'), (1, 'banana'), (2, 'orange')]
[(1, 'c'), (2, 'a'), (3, 't')]
[(1, 'a'), (2, 'b'), (3, 'c')]
[('c', 'd'), ('a', 'o'), ('t', 'g')]
[(1, 'a'), (2, 'b')]
[10, 20, 30]
[(1, 10), (2, 20), (3, 30)]
[(10, 'a'), (20, 'b'), (30, 'c')]
```
- `yield` — возвращает очередной результат генератора, не завершая работу функции.

Функция my_enumerate() принимает любой итерируемый объект и возвращает пары, состоящие из индекса и соответствующего элемента. Предусмотрена возможность указать начальное значение индекса с помощью параметра start.
Функция my_zip() принимает два итерируемых объекта и объединяет их элементы в пары. Работа функции завершается, когда заканчиваются элементы самого короткого источника.
Обе функции реализованы с использованием iter(), next() и yield, поэтому могут работать не только со списками, но и со строками, генераторами и пользовательскими итераторами, например StepRange.

### Вопросы для анализа
1. Что должен возвращать iter() для итерируемого объекта?
   - Он должен возвращать итератор, который позволяет последовательно получать элементы объекта.
2. Что должен делать next() после исчерпания данных?
   - Вызывать исключение StopIteration, которое сообщает, что элементы закончились.
3. Почему итератор обычно возвращает себя при вызове iter(iterator)?
   - Потому что итератор уже является объектом, который умеет перебирать элементы и хранит своё текущее состояние. Ему не нужно создавать новый итератор.

## Задание 2. Собственный итератор
Запускаем код:
```python
class StepRange:
    def __init__(self, start, stop, step):
        if step == 0:
            raise ValueError("Шаг не может быть равен нулю")
        self.start = start
        self.stop = stop
        self.step = step
    def __iter__(self):
        return StepRangeIterator(self.start, self.stop, self.step)
    def __len__(self):
        if self.step > 0:
            return max(0, (self.stop - self.start + self.step - 1) // self.step)
        else:
            return max(0, (self.start - self.stop - self.step - 1) // (-self.step))
    def __contains__(self, value):
        if not isinstance(value, int):
            return False

        if self.step > 0:
            if value < self.start or value >= self.stop:
                return False
        else:
            if value > self.start or value <= self.stop:
                return False
        return (value - self.start) % self.step == 0
    def __repr__(self):
        return f"StepRange({self.start}, {self.stop}, {self.step})"
class StepRangeIterator:
    def __init__(self, start, stop, step):
        self.current = start
        self.stop = stop
        self.step = step
    def __iter__(self):
        return self
    def __next__(self):
        if self.step > 0:
            if self.current >= self.stop:
                raise StopIteration
        else:
            if self.current <= self.stop:
                raise StopIteration
        result = self.current
        self.current += self.step
        return result
#Проверка основных случаев
print(list(StepRange(2, 11, 3)))
print(list(StepRange(0, 5, 1)))
print(list(StepRange(5, 0, -1)))
print(list(StepRange(0, 0, 1)))
print(list(StepRange(0, 5, -1)))
#Проверка повторного обхода
numbers = StepRange(2, 11, 3)
print(list(numbers))
print(list(numbers))
#Проверка двух независимых итераторов
numbers = StepRange(0, 6, 2)
it1 = iter(numbers)
it2 = iter(numbers)
print(next(it1))
print(next(it2))
print(next(it1))
print(next(it2))
#Практическое расширение
print(len(numbers))
print(4 in numbers)
print(5 in numbers)
print(repr(numbers))
```
Результат:
```text
[2, 5, 8]
[0, 1, 2, 3, 4]
[5, 4, 3, 2, 1]
[]
[]
[2, 5, 8]
[2, 5, 8]
0
0
2
2
3
True
False
StepRange(0, 6, 2)
```
Класс `StepRange` - хранит параметры последовательности:
- `start` — начало;
- `stop` — граница;
- `step` — шаг.

Он не хранит сами числа. Класс `StepRangeIterator` — отвечает непосредственно за перебор элементов. В нём хранятся:
- `current` — текущее число;
- `stop` — граница;
- `step` — шаг.

Главная функция - `__next__()`:
- Проверяет, не достигли ли мы границы.
- Если достигли — вызывает `StopIteration`.
- Если нет — сохраняет текущее значение.
- Увеличивает или уменьшает `current` на шаг.
- Возвращает сохранённое значение.

Состояние обоих итераторов после каждого шага:
<table>
    <tr>
        <th>Действие</th>
        <th>it1.current</th>
        <th>it2.current</th>
    </tr>
    <tr>
        <td>Начало</td>
        <td>0</td>
        <td>0</td>
    </tr>
    <tr>
        <td>next(it1)</td>
        <td>2 </td>
        <td>0 </td>
    </tr>
    <tr>
        <td>next(it2)</td>
        <td>2</td>
        <td>2</td>
    </tr>
    <tr>
        <td>next(it1)</td>
        <td>4 </td>
        <td>2 </td>
    </tr>
    <tr>
        <td>next(it2)</td>
        <td>4 </td>
        <td>4 </td>
    </tr>
</table>
Была реализована поддержка положительных и отрицательных шагов, проверка нулевого шага и возможность повторного обхода одного объекта. Для каждого нового обхода создаётся отдельный итератор, поэтому несколько итераторов могут работать независимо друг от друга.

### Практическое расширение
В коде уже реализованы три метода:
- `__len__()` вычисляет количество элементов без перебора
- `__contains__()` проверяет принадлежность числа диапозону, Проверка происходит математически: Число должно находиться внутри границ диапазона. Разница между числом и началом должна делиться на шаг без остатка.
- `__repr__()` возвращает текстовое представление объекта.

### Ответы на вопросы 
1. Почему состояние обхода лучше хранить в отдельном объекте?
- Потому что каждый итератор должен иметь собственное состояние. Благодаря этому можно одновременно перебирать один объект независимо друг от друга, а также повторно обходить последовательность.
2. Что произойдёт, если __iter__() всегда будет возвращать один и тот же изменяемый итератор?
- Все циклы и операции перебора будут использовать одно состояние. Если один итератор изменит текущую позицию, это повлияет на остальные. Независимый обход станет невозможным.
3. Сколько памяти относительно числа элементов требует StepRange?
- O(1) — постоянное количество памяти, потому что объект хранит только три параметра: начало, конец и шаг. Он не создаёт и не хранит список всех элементов.

## Задание 3. Генераторы и ленивый конвейер
Запускаем код:
```python

from collections import deque
import tracemalloc
# 1. Основные генераторы
def read_measurements(lines):
    """Преобразует непустые строки в вещественные числа."""
    for line in lines:
        if line.strip():
            yield float(line)
def filter_range(values, minimum: float, maximum: float):
    """Пропускает значения из закрытого диапазона."""
    for value in values:
        if minimum <= value <= maximum:
            yield value
def moving_average(values, window_size: int):
    """Вычисляет скользящее среднее."""
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным")
    window = deque()
    total = 0
    for value in values:
        if len(window) == window_size:
            total -= window.popleft()
        window.append(value)
        total += value
        if len(window) == window_size:
            yield total / window_size
# 2. Исходные данные
raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]
# 3. Создание конвейера
def create_pipeline(lines):
    numbers = read_measurements(lines)
    filtered = filter_range(numbers, 9, 15)
    return moving_average(filtered, 3)
pipeline = create_pipeline(raw_lines)
print("Первые два значения:")
print(next(pipeline))
print(next(pipeline))
print("Оставшиеся значения:")
remaining = list(pipeline)
print(remaining)
print("Повторный обход:")
print(list(pipeline))
print("Новый конвейер:")
new_pipeline = create_pipeline(raw_lines)
print(list(new_pipeline))
# 4. Дополнительные включения
squares_even = [x ** 2 for x in range(1, 21) if x % 2 == 0]
print("Квадраты четных чисел:", squares_even)
lengths = {
    len(line) for line in raw_lines if line.strip()
}
print("Длины непустых строк:", lengths)
squares_dict = {
    x: x ** 2 for x in range(1, 11)
}
print("Словарь квадратов:", squares_dict)
squares_generator = (
    x ** 2 for x in range(1, 1_000_001)
)
print("Сумма квадратов:", sum(squares_generator))
```
Результат:
```text
Первые два значения:
11.333333333333334
12.333333333333334
Оставшиеся значения:
[11.333333333333334]
Повторный обход:
[]
Новый конвейер:
[11.333333333333334, 12.333333333333334, 11.333333333333334]
Квадраты четных чисел: [4, 16, 36, 64, 100, 144, 196, 256, 324, 400]
Длины непустых строк: {3, 4, 5}
Словарь квадратов: {1: 1, 2: 4, 3: 9, 4: 16, 5: 25, 6: 36, 7: 49, 8: 64, 9: 81, 10: 100}
Сумма квадратов: 333333833333500000
```
В ходе выполнения задания были реализованы генераторы для чтения измерений, фильтрации значений и вычисления скользящего среднего. На основе этих функций был создан ленивый конвейер обработки данных. Промежуточные результаты не преобразуются в списки, что позволяет обрабатывать данные постепенно. Была проверена работа генераторов с помощью `next()`, а также поведение после исчерпания генератора и при создании нового конвейера. Дополнительно были реализованы списковое, множественное и словарное включения, а также генераторное выражение.
### Практическое расширение
Запускаем код:
```python
def take(n, iterable):
    """Возвращает первые n элементов."""
    if n < 0:
        raise ValueError("n не может быть отрицательным")
    iterator = iter(iterable)
    for _ in range(n):
        try:
            yield next(iterator)
        except StopIteration:
            return
def drop(n, iterable):
    """Пропускает первые n элементов."""
    if n < 0:
        raise ValueError("n не может быть отрицательным")
    iterator = iter(iterable)
    for _ in range(n):
        try:
            next(iterator)
        except StopIteration:
            return
    for value in iterator:
        yield value
def batch(iterable, size):
    """Разбивает последовательность на пакеты."""
    if size <= 0:
        raise ValueError("Размер пакета должен быть положительным")
    iterator = iter(iterable)
    while True:
        current_batch = []
        for _ in range(size):
            try:
                current_batch.append(next(iterator))
            except StopIteration:
                break
        if not current_batch:
            return
        yield current_batch
# 6. Проверка take, drop и batch
numbers = [1, 2, 3, 4, 5, 6, 7]
print("take:", list(take(3, numbers)))
print("drop:", list(drop(3, numbers)))
print("batch:", list(batch(numbers, 2)))
# 7. Объединение batch с конвейером
pipeline = create_pipeline(raw_lines)
batches = batch(pipeline, 2)
print("Пакеты измерений:")
for item in batches:
    print(item)
# 8. Сравнение памяти через tracemalloc
def lazy_processing(n):
    source = range(n)
    pipeline = moving_average(filter_range(source, 0, n), 10)
    return sum(pipeline)
def list_processing(n):
    source = list(range(n))
    filtered = [value for value in source if 0 <= value <= n]
    averages = list(moving_average(filtered, 10))
    return sum(averages)
def measure_memory(function, n):
    tracemalloc.start()
    function(n)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / 1024
n = 100_000
lazy_memory = measure_memory(lazy_processing, n)
list_memory = measure_memory(list_processing, n)
print("Память ленивого конвейера:",
      round(lazy_memory, 2), "KB")
print("Память списочного варианта:",
      round(list_memory, 2), "KB")
print("Разница:",
      round(list_memory / lazy_memory, 2), "раз")
```
Результат:
```text
take: [1, 2, 3]
drop: [4, 5, 6, 7]
batch: [[1, 2], [3, 4], [5, 6], [7]]
Пакеты измерений:
[11.333333333333334, 12.333333333333334]
[11.333333333333334]
Память ленивого конвейера: 1.38 KB
Память списочного варианта: 7417.6 KB
Разница: 5375.53 раз
```
В практическом расширении созданы генераторы `take()`, `drop()` и `batch()`, которые позволяют выбирать, пропускать и группировать элементы без загрузки всего источника в память. Для сравнения эффективности использовалась библиотека `tracemalloc`. С её помощью были измерены пиковые затраты памяти ленивого конвейера и варианта с созданием промежуточных списков из 100 000 элементов. В результате было установлено, что генераторы позволяют уменьшить потребление памяти при обработке больших последовательностей, поскольку данные вычисляются постепенно.
## Задание 4. Модель предметной области
Запускаем код:
```python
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
```
Результат:
```text
Студент Анна Иванова, ID: S001
Student(student_id='S001', name='Анна Иванова', submissions=[Submission(student_id='S001', laboratory_id='LAB1', attempt=1, score=75.0, comment='Есть ошибки'), Submission(student_id='S001', laboratory_id='LAB1', attempt=2, score=90.0, comment='Исправлено')])
Попыток: 2
Средний балл: 82.5
Лучший результат: 90.0
Студентов на курсе: 2
Есть ли S001: True

Работы студента:
Submission(student_id='S001', laboratory_id='LAB1', attempt=1, score=75.0, comment='Есть ошибки')
Submission(student_id='S001', laboratory_id='LAB1', attempt=2, score=90.0, comment='Исправлено')

Отсортированные работы:
Submission(student_id='S001', laboratory_id='LAB1', attempt=1, score=75.0, comment='Есть ошибки')
Submission(student_id='S001', laboratory_id='LAB1', attempt=2, score=90.0, comment='Исправлено')

Топ студентов:
Иван Петров 85.0
Анна Иванова 82.5
```
### Класс Submission
Представляет одну попытку сдачи лабораторной работы. Содержит следующие поля:
- student_id — идентификатор студента;
- laboratory_id — идентификатор лабораторной работы;
- attempt — номер попытки;
- score — полученная оценка;
- comment — комментарий к работе.

Класс оформлен с помощью `@dataclass`. В методе `__post_init__()` проверяются основные условия: идентификаторы не должны быть пустыми, номер попытки должен быть положительным, а оценка должна находиться в диапазоне от 0 до 100.

### Класс Student
Представляет студента и хранит его идентификатор, имя и список сданных работ.

Реализованы следующие возможности:
- добавление новой работы;
- получение списка работ через свойство submissions;
- вычисление среднего балла;
- поиск лучшей оценки за конкретную лабораторную;
- сортировка работ по номеру попытки и оценке;
- подсчёт количества попыток;
- перебор работ с помощью цикла.

Также реализованы методы `__str__()` и `__repr__()` для представления объекта, альтернативный конструктор `from_full_name()` и статический метод проверки идентификатора.

### Класс Course
Представляет учебный курс и хранит зарегистрированных студентов в словаре, где ключом является идентификатор студента. Реализованы методы добавления и поиска студентов, отправки лабораторных работ, формирования списка лучших студентов, проверки наличия студента и перебора всех зарегистрированных студентов.

### Анализ архитектуры
1. Диаграмма классов
   
classDiagram
    class Submission {
        +student_id: str
        +laboratory_id: str
        +attempt: int
        +score: float
        +comment: str
        +post_init()
    }

    class Student {
        +student_id: str
        +name: str
        -submissions: list
        +add_submission()
        +average_score
        +best_score(laboratory_id)
        +sorted_submissions()
        +from_full_name(student_id, full_name)
        +is_valid_id(student_id)
        +len()
        +iter()
    }

    class Course {
        -students: dict
        +add_student()
        +get_student(student_id)
        +submit(submission)
        +top_students(limit)
        +contains(student_id)
        +len()
        +iter()
    }

    Course "1" *-- "0..*" Student : contains
    Student "1" *-- "0..*" Submission : contains
