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
# 5. Практическое расширение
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

