import asyncio
import time
import signal
import os

async def first_task():
    await asyncio.sleep(1)
    return "first_task"

async def second_task():
    await asyncio.sleep(2)
    return "second_task"

async def async_create_task_dif():
    timer_for_create_task = time.perf_counter()
    task1 = asyncio.create_task(first_task())
    task2 = asyncio.create_task(second_task())
    await asyncio.gather(task1, task2)
    print(f"Time taken: {time.perf_counter() - timer_for_create_task} seconds with create_task")

    timer_for_await = time.perf_counter()
    asyncio.sleep(2)
    await first_task()
    await second_task()
    print(f"Time taken: {time.perf_counter() - timer_for_await} seconds without create_task")
    

async def async_to_thread():
    timer_for_async_to_thread = time.perf_counter()
    asyncio.to_thread(first_task())
    asyncio.to_thread(second_task())
    print(f"Time taken: {time.perf_counter() - timer_for_async_to_thread} seconds with async_to_thread")

    # run_in_executor - старый способ выполнение задач в отдельном потоке 
    # timer_for_run_in_executor = time.perf_counter()
    #asyncio.run_in_executor(None, first_task())
    #asyncio.run_in_executor(None, second_task())
    #print(f"Time taken: {time.perf_counter() - timer_for_run_in_executor} seconds with run_in_executor")


counter = 0
    
async def inner_increment_counter(lock: asyncio.Lock):
    global counter
    for i in range(10):
        async with lock:
            counter += 1
            print(f"Counter: {counter}")


async def signal_handler():
    loop = asyncio.get_running_loop()
    
    # Регистрируем обработчики сигналов [web:136]
    def handle_signal(signame):
        print(f"Получен сигнал {signame}: выход")
        loop.stop()
    
    for signame in ('SIGINT', 'SIGTERM'):
        loop.add_signal_handler(
            getattr(signal, signame),
            handle_signal,
            signame
        )
    
    print(f"PID {os.getpid()}: сервис запущен")
    print("Нажмите Ctrl+C для завершения")
    
    #rontend
    await asyncio.sleep(3600)  # Сервис работает 1 час

async def main():
    await async_create_task_dif()
    await async_to_thread()
    await asyncio.gather(
        asyncio.create_task(inner_increment_counter(asyncio.Lock())), 
        asyncio.create_task(inner_increment_counter(asyncio.Lock()))
    )
    await signal_handler()
if __name__ == "__main__":
    asyncio.run(main())
    
    
#| Функция                            | Описание                                                                          |
#| ---------------------------------- | --------------------------------------------------------------------------------- |
#| asyncio.run(coroutine)             | Запускает корутину как точку входа, создаёт и закрывает loop автоматически kedu+1 |
#| asyncio.get_event_loop()           | Получает текущий цикл событий                                                     |
#| asyncio.get_running_loop()         | Получает запущенный цикл событий в текущем потоке docs-python                     |
#| asyncio.set_event_loop(loop)       | Устанавливает цикл событий                                                        |
#| loop.run_until_complete(coroutine) | Запускает корутину до завершения                                                  |
#| loop.close()                       | Закрывает цикл событий docs-python                                                |

#| Функция                         | Описание                                                             |
#| ------------------------------- | -------------------------------------------------------------------- |
#| asyncio.gather(*coros)          | Ждёт завершения всех задач параллельно, возвращает результаты kedu+2 |
#| asyncio.wait(tasks)             | Ждёт завершения задач, возвращает (done, pending) kedu+1             |
#| asyncio.wait_for(coro, timeout) | Ждёт с таймаутом                                                     |
#| asyncio.shield(task)            | Защищает задачу от отмены kedu                                       |
#| asyncio.as_completed(tasks)     | Итератор завершённых задач по мере завершения                        |

#| Функция                     | Описание                                             |
#| --------------------------- | ---------------------------------------------------- |
#| asyncio.create_task(coro)   | Создаёт задачу из корутины, запускает в фоне kedu+1  |
#| asyncio.ensure_future(coro) | Преобразует корутину в Future/Task                   |
#| asyncio.current_task()      | Возвращает текущую задачу docs-python                |
#| asyncio.all_tasks()         | Возвращает множество незавершённых задач docs-python |
#| task.cancel()               | Отменяет задачу                                      |
#| task.done()                 | Проверяет завершена ли задача                        |
#| task.result()               | Получает результат задачи                            |
#| task.exception()            | Получает исключение задачи                           |


#| Функция/класс            | Описание                                             |
#| ------------------------ | ---------------------------------------------------- |
#| asyncio.Event            | Событие (включение/выключение)                       |
#| asyncio.Lock             | Блокировка (mutual exclusion)                        |
#| asyncio.RLock            | Реентерабельная блокировка                           |
#| asyncio.Semaphore        | Семафор (ограничение количества одновременных задач) |
#| asyncio.BoundedSemaphore | Семафор с ограниченным счётом                        |
#| asyncio.Condition        | Условие (для координации)                            |
#| asyncio.Queue            | Очередь FIFO                                         |
#| asyncio.PriorityQueue    | Очередь с приоритетом                                |
#| asyncio.LifoQueue        | LIFO очередь (стек)                                  |
#| asyncio.TaskGroup        | Группа задач (Python 3.11+)                          |

#| Функция                          | Описание                                    |
#| -------------------------------- | ------------------------------------------- |
#| asyncio.sleep(delay)             | Асинхронная пауза на delay секунд kedu+1    |
#| loop.call_later(delay, callback) | Вызвать callback через delay                |
#| loop.call_at(time, callback)     | Вызвать callback в указанное время          |
#| loop.call_soon(callback)         | Вызвать callback как можно скорее           |
#| loop.create_task(coro)           | Создать задачу из цикла событий docs-python |


#| Функция                                     | Описание                                                 |
#| ------------------------------------------- | -------------------------------------------------------- |
#| loop.run_in_executor(executor, func, *args) | Запустить функцию в пуле потоков/процессов docs-python+1 |
#| loop.set_default_executor(executor)         | Установить executor по умолчанию docs-python             |
#| asyncio.to_thread(func, *args)              | Запустить в потоке (Python 3.9+) asyncpyneng.readthedocs |

#| Функция                                      | Описание                                         |
#| -------------------------------------------- | ------------------------------------------------ |
#| asyncio.iscoroutine(obj)                     | Проверяет, является ли объект корутиной          |
#| asyncio.isfuture(obj)                        | Проверяет, является ли объект Future             |
#| asyncio.Future()                             | Создаёт Future объект                            |
#| asyncio.ensure_future(coro)                  | Преобразует в Future                             |
#| asyncio.run_coroutine_threadsafe(coro, loop) | Запустить корутину из другого потока docs-python |

#| Функция                   | Описание                                                   |
#| ------------------------- | ---------------------------------------------------------- |
#| @asynccontextmanager      | Декоратор для async-контекстных менеджеров (из contextlib) |
#| asyncio.timeout(seconds)  | Контекстный менеджер с таймаутом (Python 3.11+)            |
#| asyncio sumarise(timeout) | Ждёт несколько задач с таймаутом                           |