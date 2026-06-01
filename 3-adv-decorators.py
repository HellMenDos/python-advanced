import asyncio
from functools import wraps
from typing import Callable, ParamSpec, Concatenate, \
TypeVar, Awaitable, TypeAlias


# Обычный декоратор с передачей аргументов 

def decorator(decorator_name: str):
    def decorator_inner(func):
        @wraps(func) # Нужно для передачи мета-информации о функции  
        def wrapper(*args, **kwargs):
            print(f"Calling {func.__name__} with args: {args} and kwargs: {kwargs}, decorator_name: {decorator_name}")
            return func(*args, **kwargs)
        return wrapper
    return decorator_inner

@decorator("test_func")
def test_func(a: int, b: int) -> int:
    return a + b

print(test_func(1, 2)) # Выведет: Calling test_func with args: (1, 2) and kwargs: {}


# асинхронный декоратор с передачей аргументов + Тиипизация 
T = ParamSpec('T')
R = TypeVar('R')
Decorator: TypeAlias = Callable[Concatenate[int,int, T], Awaitable[R] | R]

def decorator(decorator_name: str):
    def decorator_inner(func: Decorator) -> Decorator: 
        @wraps(func)
        async def wrapper(*args: T.args, **kwargs: T.kwargs) -> R:
            print(f"Calling {func.__name__} with args: {args} and kwargs: {kwargs}")
            return await func(*args, **kwargs)
        return wrapper
    
    return decorator_inner

@decorator("test_func")
async def test_func(a: int, b: int) -> int:
    return a + b

loop = asyncio.get_event_loop()
loop.run_until_complete(test_func(1, 2))


# Класс декоратор с передачей аргументов + Тиипизация 

