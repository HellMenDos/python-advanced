import asyncio
import aiofiles
from functools import wraps
import time
# Встроенные контекстные менеджеры
with open('file.txt', 'r+') as files:
    print(files.read())
    
    
# Пользовательские контекстные менеджеры
class FilesManager:
    def __init__(self, file_name: str):
        self.file_name = file_name
        
    def __enter__(self):
        return open(self.file_name, 'r+')

    def __exit__(self, exc_type, exc_value, traceback):
        self.file.close()
        
        
# Пользовательский асинхронный контекстный менеджер
class AsyncFilesManager:
    def __init__(self, file_name: str):
        self.file_name = file_name
        
    async def __aenter__(self):
        self.file = await aiofiles.open(self.file_name, 'r+')
        return self.file
    
    async def __aexit__(self, exc_type, exc_value, traceback):
        await self.file.close()



class TimerContextManager:
    def __init__(self):
        ...
        
    def __enter__(self):
        self.start = time.perf_counter()
        return self
    
    def __exit__(self, exc_type, exc_value, traceback):
        self.end = time.perf_counter()
        print(f"Time taken: {self.end - self.start} seconds")
        
        
    def __call__(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
           self.__enter__()
           try:
               return func(*args, **kwargs)
           finally:
               self.__exit__(None, None, None)
               
        return wrapper


@TimerContextManager()
def slow_function():
    time.sleep(0.5)
    print("Функция завершена")

slow_function()


async def main():      
    async with AsyncFilesManager('text.txt') as async_files:
        print(await async_files.read())
        
        

        
        
asyncio.run(main())