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
