# Structural Pattern Matching (PEP 634) — Python 3.10+
# match subject: case pattern: ... — сопоставление структуры данных, не только значений.

from dataclasses import dataclass
from enum import Enum, auto
from typing import Any


print("=== литералы и захват переменных ===")


def http_status_line(code: int) -> str:
    match code:
        case 200:
            return "OK"
        case 404:
            return "Not Found"
        case 500:
            return "Internal Server Error"
        case other:  # захват в переменную (не _)
            return f"код {other}"


for code in (200, 418, 500):
    print(f"  {code} -> {http_status_line(code)}")


print("\n=== OR-паттерны (|) и guard (if) ===")


def classify_number(n: int) -> str:
    match n:
        case 0:
            return "ноль"
        case 1 | 2 | 3:
            return "малое"
        case x if x < 0:
            return "отрицательное"
        case x if x % 2 == 0:
            return "чётное"
        case _:
            return "нечётное"


print(" ", classify_number(0), classify_number(2), classify_number(-5), classify_number(7))


print("\n=== последовательности: списки и кортежи ===")


def describe_pair(seq: list | tuple) -> str:
    match seq:
        case []:
            return "пусто"
        case [x]:
            return f"один элемент: {x}"
        case [first, second]:
            return f"пара: {first}, {second}"
        case [head, *tail]:
            return f"голова {head}, хвост {tail}"
        case _:
            return "не список"


print(" ", describe_pair([]))
print(" ", describe_pair([1]))
print(" ", describe_pair([1, 2]))
print(" ", describe_pair([1, 2, 3, 4]))


print("\n=== распаковка кортежей (координаты, RGB) ===")


def point_quadrant(point: tuple[float, float]) -> str:
    match point:
        case (0, 0):
            return "начало координат"
        case (_, 0) | (0, _):
            return "на оси"
        case (x, y) if x > 0 and y > 0:
            return "I четверть"
        case (x, y) if x < 0 and y > 0:
            return "II четверть"
        case _:
            return "другая четверть"


print(" ", point_quadrant((0, 0)), point_quadrant((3, 4)))


print("\n=== словари (mapping patterns) ===")


def handle_command(msg: dict[str, Any]) -> str:
    match msg:
        case {"action": "quit"}:
            return "выход"
        case {"action": "greet", "name": name}:
            return f"привет, {name}"
        case {"action": "sum", "values": list() as vals} if vals:
            return f"сумма = {sum(vals)}"
        case {"action": action, **rest}:
            return f"неизвестная команда {action!r}, поля: {list(rest)}"
        case _:
            return "неверный формат"


cmds = [
    {"action": "greet", "name": "Анна"},
    {"action": "sum", "values": [1, 2, 3]},
    {"action": "ping", "id": 42},
]
for cmd in cmds:
    print(f"  {cmd} -> {handle_command(cmd)}")


print("\n=== классы и dataclass ===")


@dataclass
class Point:
    x: float
    y: float


@dataclass
class Circle:
    center: Point
    radius: float


@dataclass
class Rect:
    width: float
    height: float


def shape_area(shape: Point | Circle | Rect) -> float:
    match shape:
        case Point(0, 0):
            return 0.0
        case Point(x, y):
            return abs(x) + abs(y)  # упрощённо — «манхэттен»
        case Circle(Point(x, y), r):
            return 3.14159 * r * r
        case Rect(w, h):
            return w * h
        case _:
            raise TypeError(shape)


shapes = [Point(3, 4), Circle(Point(0, 0), 2), Rect(10, 5)]
for s in shapes:
    print(f"  {s} -> площадь/метрика: {shape_area(s):.2f}")


print("\n=== вложенные паттерны ===")


def parse_event(data: dict[str, Any]) -> str:
    match data:
        case {"type": "click", "target": {"id": tid, "tag": "button"}}:
            return f"клик по кнопке #{tid}"
        case {"type": "click", "target": {"id": tid}}:
            return f"клик по элементу #{tid}"
        case {"type": "key", "key": key} if len(key) == 1:
            return f"символ {key!r}"
        case {"type": "key", "key": key}:
            return f"спецклавиша {key!r}"
        case {"type": typ}:
            return f"событие {typ}"
        case _:
            return "не событие"


events = [
    {"type": "click", "target": {"id": 1, "tag": "button"}},
    {"type": "key", "key": "Enter"},
    {"type": "scroll"},
]
for ev in events:
    print(f"  {parse_event(ev)}")


print("\n=== Enum ===")


class Status(Enum):
    PENDING = auto()
    OK = auto()
    FAILED = auto()


def status_message(status: Status) -> str:
    match status:
        case Status.PENDING:
            return "ожидание"
        case Status.OK:
            return "успех"
        case Status.FAILED:
            return "ошибка"


print(" ", status_message(Status.OK))


print("\n=== ПОО: иерархия исключений и доменных событий ===")


class DomainError(Exception):
    pass


class NotFoundError(DomainError):
    __match_args__ = ("entity", "id")

    def __init__(self, entity: str, id: int) -> None:
        self.entity = entity
        self.id = id


class ValidationError(DomainError):
    __match_args__ = ("field", "reason")

    def __init__(self, field: str, reason: str) -> None:
        self.field = field
        self.reason = reason


def error_to_http(exc: Exception) -> tuple[int, str]:
    match exc:
        case NotFoundError(entity, id):
            return 404, f"{entity} {id} не найден"
        case ValidationError(field, reason):
            return 400, f"поле {field}: {reason}"
        case DomainError():
            return 400, "ошибка домена"
        case _:
            return 500, "внутренняя ошибка"


for err in (
    NotFoundError("User", 42),
    ValidationError("email", "неверный формат"),
    ValueError("oops"),
):
    code, body = error_to_http(err)
    print(f"  {type(err).__name__} -> {code} {body}")


@dataclass
class OrderCreated:
    order_id: int
    total: float


@dataclass
class OrderPaid:
    order_id: int
    amount: float


@dataclass
class OrderCancelled:
    order_id: int
    reason: str


Message = OrderCreated | OrderPaid | OrderCancelled


def handle_order_event(event: Message) -> str:
    match event:
        case OrderCreated(order_id=id, total=total) if total > 0:
            return f"создан заказ #{id} на {total:.2f}"
        case OrderCreated():
            return "пустой заказ отклонён"
        case OrderPaid(order_id=id, amount=amount):
            return f"оплачен заказ #{id}: {amount:.2f}"
        case OrderCancelled(order_id=id, reason=reason):
            return f"отменён #{id}: {reason}"
        case _:
            return "неизвестное событие"


order_flow: list[Message] = [
    OrderCreated(1, 1500.0),
    OrderPaid(1, 1500.0),
    OrderCancelled(2, "клиент передумал"),
]
for ev in order_flow:
    print(f"  {handle_order_event(ev)}")


print("\n=== match vs if/elif (когда что) ===")
print("  match — структура и форма данных (вложенность, классы, dict)")
print("  if/elif — простые условия и произвольная логика без распаковки")
