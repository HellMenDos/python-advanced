# LEGB - Local, Enclosing, Global, Built-in

# Local - переменные, объявленные в текущей функции
# Enclosing - переменные, объявленные в родительской функции
# Global - переменные, объявленные в модуле
# Built-in - встроенные переменные

def test_local():
    local_var = "local_var"
    print(local_var)
    
test_local() # Выведет: local_var

# Замкнутая область видимости - область видимости, в которой объявлена родительская функцияы

def test_enclosing():
    enclosing_var = "enclosing_var"
    print(enclosing_var)
    
    def test_local():
        local_var = "local_var"
        print(local_var)
        
    test_local() # Выведет: local_var
    print(enclosing_var) # Выведет: enclosing_var
    
# Глобальные переменные - переменные объявленные в модуле

def test_global():
    global global_var
    global_var = "global_var"
    print(global_var)
    
test_global() # Выведет: global_var
print(global_var) # Выведет: global_var


# Built-in - встроенные переменные
# Встроенные переменные - это переменные, которые доступны в любой области видимости
# Например: len, print, range, etc.

def test_built_in():
    print(len("Hello")) # Выведет: 5
    print(len([1, 2, 3])) # Выведет: 3
    print(len((1, 2, 3))) # Выведет: 3
    print(len({1, 2, 3})) # Выведет: 3
    print(len(range(10))) # Выведет: 10
    print(len(range(10))) # Выведет: 10



# nonlocal - переменные, объявленные в родительской функции. Суть в 
# том что внутренние переменные замкнуты в 
# области видимости родительской функции

def test_nonlocal():
    nonlocal_var = "nonlocal_var"
    
    def inner():
        nonlocal nonlocal_var
        nonlocal_var = "inner_nonlocal_var"
        print(nonlocal_var)
        
    inner() # Выведет: inner_nonlocal_var
    print(nonlocal_var) # Выведет: nonlocal_var
    
    
test_nonlocal() # Выведет: nonlocal_var


    