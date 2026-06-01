# __future__ — механизм включения возможностей языка до их «обязательного» статуса.
# Импорты из __future__ должны быть в начале файла (после docstring), до любого другого кода.

from __future__ import (
    nested_scopes,      # PEP 227 — вложенные области видимости (LEGB)
    generators,         # PEP 255 — yield в функциях
    division,           # PEP 238 — деление / всегда даёт float (в Py3 уже по умолчанию)
    absolute_import,    # PEP 328 — импорты по умолчанию абсолютные
    with_statement,     # PEP 343 — оператор with
    print_function,     # PEP 3105 — print() как функция
    unicode_literals,   # PEP 3112 — литералы '...' как str (unicode)
    barry_as_FLUFL,     # шутка 1 апреля: оператор <>
    generator_stop,     # PEP 479 — StopIteration внутри генератора → RuntimeError
    annotations,        # PEP 563 — отложенная оценка аннотаций (строки вместо объектов)
)

import __future__


print("=== Список всех future-фич в модуле __future__ ===")
print(__future__.all_feature_names)
# ['nested_scopes', 'generators', 'division', 'absolute_import',
#  'with_statement', 'print_function', 'unicode_literals',
#  'barry_as_FLUFL', 'generator_stop', 'annotations']


# --- nested_scopes (обязательно с Python 2.2) ---
print("\n=== nested_scopes ===")

def outer():
    x = "из enclosing"
    def inner():
        print(x)  # видит переменную родительской функции
    inner()

outer()


# --- generators (обязательно с Python 2.3) ---
print("\n=== generators ===")

def countdown(n: int):
    while n > 0:
        yield n
        n -= 1

print(list(countdown(3)))


# --- division (обязательно с Python 3.0) ---
print("\n=== division ===")
print("5 / 2 =", 5 / 2)       # 2.5, не целочисленное деление как в Python 2 без future
print("5 // 2 =", 5 // 2)     # 2 — целочисленное деление по-прежнему через //


# --- absolute_import (обязательно с Python 3.0) ---
print("\n=== absolute_import ===")
print("import os ищет модуль в sys.path, а не «os.py» в текущем пакете")
print("относительный импорт: from . import submodule")


# --- with_statement (обязательно с Python 2.6) ---
print("\n=== with_statement ===")
with open("file.txt", encoding="utf-8") as f:
    content = f.read().strip()
print(f"прочитано из file.txt: {content!r}")


# --- print_function (обязательно с Python 3.0) ---
print("\n=== print_function ===")
print("аргументы", "через", "запятую", sep=" | ", end=" <<<\n")
print("file=", __import__("sys").stdout)


# --- unicode_literals (обязательно с Python 3.0) ---
print("\n=== unicode_literals ===")
s = "привет"
print(type(s).__name__, repr(s))  # в Py3 литералы и так str (Unicode)


# --- barry_as_FLUFL (пасхалка 1 апреля; в современных версиях не меняет синтаксис) ---
print("\n=== barry_as_FLUFL ===")
print("шуточный future: в старых альфа-версиях включал оператор <> вместо !=")
print(__future__.barry_as_FLUFL)


# --- generator_stop (обязательно с Python 3.7) ---
print("\n=== generator_stop ===")

def gen_raises_stopiteration():
    yield 1
    raise StopIteration

try:
    list(gen_raises_stopiteration())
except RuntimeError as e:
    print("поймано:", e)


# --- ПОО: классы и __future__ ---
print("\n=== ПОО: взаимодействие классов ===")


class Session:
    """with_statement — класс как контекстный менеджер."""

    def __init__(self, user: str) -> None:
        self.user = user
        self.active = False

    def __enter__(self) -> Session:
        self.active = True
        print(f"сессия {self.user!r} открыта")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        self.active = False
        print(f"сессия {self.user!r} закрыта")
        return False  # не подавляем исключения


class Page:
    """annotations — forward reference и методы с аннотациями."""

    title: str
    next_page: Page | None  # имя Page ещё создаётся — без future был бы NameError

    def __init__(self, title: str, next_page: Page | None = None) -> None:
        self.title = title
        self.next_page = next_page

    def link_to(self, other: Page) -> Page:
        self.next_page = other
        return other

    def walk_titles(self) -> list[str]:
        result: list[str] = []
        current: Page | None = self
        while current is not None:
            result.append(current.title)
            current = current.next_page
        return result


class Batch:
    """generators + division — генератор внутри класса, / для среднего."""

    def __init__(self, values: list[int]) -> None:
        self._values = values

    def __iter__(self):
        for value in self._values:
            yield value

    def mean(self) -> float:
        return sum(self._values) / len(self._values)


class BrokenIterator:
    """generator_stop — генератор-метод класса не должен пробрасывать StopIteration."""

    def items(self):
        yield "a"
        raise StopIteration


def make_counter_factory(start: int):
    """nested_scopes — фабрика возвращает класс с доступом к enclosing."""

    class Counter:
        def __init__(self) -> None:
            self.value = start

        def tick(self) -> int:
            self.value += 1
            return self.value

    return Counter


# --- демонстрация взаимодействия классов ---
with Session("admin") as session:
    print("внутри with:", session.active)

home = Page("Главная")
about = Page("О нас")
docs = Page("Документация")
home.link_to(about).link_to(docs)
print("цепочка страниц:", home.walk_titles())
print("аннотации Page:", Page.__annotations__)

batch = Batch([10, 20, 30])
print("итератор Batch:", list(batch))
print("среднее (division):", batch.mean())

try:
    list(BrokenIterator().items())
except RuntimeError as e:
    print("BrokenIterator:", e)

Counter = make_counter_factory(100)
c1, c2 = Counter(), Counter()
print("счётчики из фабрики:", c1.tick(), c2.tick(), c1.tick())


if __name__ == "__main__":
    print("\n--- метаданные _Feature для division ---")
    feat = __future__.division
    print("getOptionalRelease:", feat.getOptionalRelease())
    print("getMandatoryRelease:", feat.getMandatoryRelease())
    print("compiler_flag:", feat.compiler_flag)
