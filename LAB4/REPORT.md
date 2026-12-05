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

### Задание 3. Генераторы и ленивый конвейер
