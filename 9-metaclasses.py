# Метакласс — класс, экземплярами которого являются другие классы.
# При объявлении class Foo: ... Python вызывает метакласс, чтобы создать объект класса Foo.

print("=== type — метакласс по умолчанию ===")
print(type(42))           # <class 'int'>
print(type(int))          # <class 'type'>
print(type(type))         # <class 'type'> — type является своим метаклассом
print(type.__mro__)       # MRO самого метакласса


# --- Как создаётся класс (упрощённо) ---
# class Dog: name = "Rex"
# эквивалентно (без декораторов и метакласса):
Dog = type("Dog", (), {"name": "Rex"})
print("\n=== динамическое создание через type() ===")
print(Dog, Dog.name)


print("\n=== что происходит при class User: ... ===")
# 1. Python собирает namespace тела класса
# 2. Вызывает User = MetaClass("User", bases, namespace)
# 3. MetaClass — это type или указанный metaclass=...


# --- Метакласс с __new__ и __init__ ---
print("\n=== MetaLogger: логирование создания класса ===")


class MetaLogger(type):
    def __new__(mcs, name, bases, namespace, **kwargs):
        print(f"  __new__: создаём класс {name!r}, bases={bases}")
        return super().__new__(mcs, name, bases, namespace)

    def __init__(cls, name, bases, namespace, **kwargs):
        super().__init__(name, bases, namespace)
        print(f"  __init__: класс {name!r} готов, attrs={list(namespace)}")


class Product(metaclass=MetaLogger):
    price: float = 0.0

    def total(self, qty: int) -> float:
        return self.price * qty


# --- __call__ — контроль создания экземпляров ---
print("\n=== SingletonMeta: один экземпляр на класс ===")


class SingletonMeta(type):
    _instances: dict[type, object] = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            print(f"  первый вызов {cls.__name__}() — создаём объект")
            cls._instances[cls] = super().__call__(*args, **kwargs)
        else:
            print(f"  повторный вызов {cls.__name__}() — возвращаем существующий")
        return cls._instances[cls]


class Database(metaclass=SingletonMeta):
    def __init__(self, dsn: str) -> None:
        self.dsn = dsn


db1 = Database("postgres://localhost")
db2 = Database("другой dsn игнорируется")
print(db1 is db2, db1.dsn)


# --- Реестр классов (паттерн плагинов) ---
print("\n=== PluginMeta: автоматическая регистрация подклассов ===")


class PluginMeta(type):
    registry: dict[str, type] = {}

    def __new__(mcs, name, bases, namespace, **kwargs):
        cls = super().__new__(mcs, name, bases, namespace)
        # не регистрируем абстрактный базовый класс
        if name != "Plugin":
            mcs.registry[name.lower()] = cls
            print(f"  зарегистрирован плагин: {name!r} -> {name.lower()!r}")
        return cls


class Plugin(metaclass=PluginMeta):
    def run(self) -> str:
        raise NotImplementedError


class EmailPlugin(Plugin):
    def run(self) -> str:
        return "отправка email"


class SmsPlugin(Plugin):
    def run(self) -> str:
        return "отправка sms"


for key in ("emailplugin", "smsplugin"):
    plugin_cls = PluginMeta.registry[key]
    print(f"  {key}: {plugin_cls().run()}")


# --- Валидация при создании класса ---
print("\n=== ValidatedMeta: обязательные методы у подклассов ===")


class ValidatedMeta(type):
    # задаётся на метаклассе — наследуется всеми классами с metaclass=ValidatedMeta
    required_methods: tuple[str, ...] = ("save", "delete")

    def __new__(mcs, name, bases, namespace, **kwargs):
        cls = super().__new__(mcs, name, bases, namespace)
        if name == "Model":
            return cls
        for method in mcs.required_methods:
            if method not in namespace:
                raise TypeError(
                    f"класс {name!r} должен реализовать метод {method!r}"
                )
        return cls


class Model(metaclass=ValidatedMeta):
    pass


class UserModel(Model):
    def save(self) -> None:
        print("  UserModel.save()")

    def delete(self) -> None:
        print("  UserModel.delete()")


UserModel().save()


try:
    class BrokenModel(Model):
        pass
except TypeError as e:
    print("  ожидаемая ошибка:", e)


# --- __prepare__ — namespace до выполнения тела класса ---
print("\n=== OrderedFieldsMeta: порядок объявленных полей ===")


class OrderedFieldsMeta(type):
    @classmethod
    def __prepare__(mcs, name, bases, **kwargs):
        from collections import OrderedDict
        return OrderedDict()

    def __new__(mcs, name, bases, namespace, **kwargs):
        fields = [
            key for key in namespace
            if not key.startswith("_") and not callable(namespace[key])
        ]
        cls = super().__new__(mcs, name, bases, dict(namespace))
        cls._field_order = fields
        return cls


class Schema(metaclass=OrderedFieldsMeta):
    id = 1
    name = "test"
    active = True


print("  порядок полей Schema:", Schema._field_order)


# --- ПОО: взаимодействие классов через метакласс ---
print("\n=== EntityMeta: связь моделей и «репозитория» ===")


class EntityMeta(type):
    _entities: dict[str, type] = {}

    def __new__(mcs, name, bases, namespace, **kwargs):
        cls = super().__new__(mcs, name, bases, namespace)
        if name != "Entity":
            mcs._entities[name] = cls
        return cls

    @classmethod
    def create(mcs, class_name: str, **kwargs):
        entity_cls = mcs._entities[class_name]
        return entity_cls(**kwargs)


class Entity(metaclass=EntityMeta):
    def __init__(self, **fields) -> None:
        for key, value in fields.items():
            setattr(self, key, value)

    def describe(self) -> str:
        attrs = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items())
        return f"{type(self).__name__}({attrs})"


class Order(Entity):
    pass


class Customer(Entity):
    pass


order = EntityMeta.create("Order", id=1, total=99.5)
customer = EntityMeta.create("Customer", id=10, name="Анна")
print(" ", order.describe())
print(" ", customer.describe())
print("  известные сущности:", list(EntityMeta._entities))


# --- Метакласс vs декоратор класса ---
print("\n=== когда что использовать ===")
print("  декоратор @register — проще, если нужно изменить уже готовый класс")
print("  метакласс — когда логика нужна ДО/ВО ВРЕМЯ сборки класса (MRO, поля, API)")


def register_plugin(cls: type) -> type:
    PluginMeta.registry[cls.__name__.lower()] = cls
    return cls


@register_plugin
class LogPlugin(Plugin):
    def run(self) -> str:
        return "запись в лог"


print("  LogPlugin через декоратор:", PluginMeta.registry["logplugin"]().run())
