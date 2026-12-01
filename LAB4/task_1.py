values = [10, 20, 30]
iterator = iter(values)

print(iterator is values)
print(iter(iterator) is iterator)
print(next(iterator))
print(next(iterator))
print(next(iterator))
#print(next(iterator))

# часть 2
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
# часть 3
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
#Практическое расширение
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
# Часть 8. Проверка генераторов
def generator():
    yield 10
    yield 20
    yield 30
print(consume(generator()))
print(list(my_enumerate(generator(), start=1)))
print(list(my_zip(generator(), "abc")))

