# Вариации передачи аргументов в функцию 

# * - обязательная передача по названию
# / - обязательная передача по позиции

# 1. Обязательная передача по названию
def test_args(*, name: str, age: int):
    print(f"Name: {name}, Age: {age}")
    
test_args(name="John", age=30) # Выведет: Name: John, Age: 30

try:
    test_args('Alex', 25) # Выведет: TypeError: test_args() takes 0 positional arguments but 2 were given
except TypeError as e:
    print(e)
    
    
# 2. Передача аргументов по позиции
def test_name_args(name: str, age: int, /):
    print(f"Name: {name}, Age: {age}")
    
    
test_name_args("John", 30) # Выведет: Name: John, Age: 30
try:
    test_name_args(name="John", age=30) # Выведет: TypeError: test_name_args() got some positional-only arguments passed as keyword arguments: 'name'
except TypeError as e:
    print(e)
    
    