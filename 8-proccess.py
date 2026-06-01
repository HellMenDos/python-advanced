# multiprocessing — отдельные процессы (своя память, межпроцессная синхронизация).
# Упор: Lock, Event, Semaphore, Condition, Barrier, Queue, Pipe, Pool, Value/Array.
# Запуск: python3 8-proccess.py

import multiprocessing as mp
import time
from typing import Any


def section(title: str) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def _mp_race_worker(shared_counter: dict) -> None:
    for _ in range(50_000):
        shared_counter["value"] = shared_counter.get("value", 0) + 1


def _mp_lock_worker(shared_counter: dict, lock: mp.Lock) -> None:
    for _ in range(50_000):
        with lock:
            shared_counter["value"] = shared_counter.get("value", 0) + 1


def demo_mp_race_and_lock() -> None:
    section("multiprocessing: гонка vs Lock между процессами")
    with mp.Manager() as manager:
        counter = manager.dict(value=0)
        procs = [mp.Process(target=_mp_race_worker, args=(counter,)) for _ in range(4)]
        for p in procs:
            p.start()
        for p in procs:
            p.join()
        print(f"  без Lock (Manager.dict): ~{counter['value']} (не 200_000)")

    with mp.Manager() as manager:
        counter = manager.dict(value=0)
        lock = manager.Lock()
        procs = [
            mp.Process(target=_mp_lock_worker, args=(counter, lock))
            for _ in range(4)
        ]
        for p in procs:
            p.start()
        for p in procs:
            p.join()
        print(f"  с Manager.Lock: {counter['value']}")


def _mp_event_worker(event: mp.Event, out: mp.Queue) -> None:
    event.wait()
    out.put(f"pid={mp.current_process().pid} получил сигнал")


def demo_mp_event() -> None:
    section("multiprocessing.Event")
    event = mp.Event()
    out: mp.Queue = mp.Queue()
    p = mp.Process(target=_mp_event_worker, args=(event, out))
    p.start()
    time.sleep(0.05)
    print("  parent: event.set()")
    event.set()
    p.join(timeout=2)
    print("  ", out.get())


def _mp_semaphore_worker(sem: mp.Semaphore, slot: int, out: mp.Queue) -> None:
    sem.acquire()
    try:
        out.put(f"слот {slot}, pid={mp.current_process().pid}")
        time.sleep(0.05)
    finally:
        sem.release()


def demo_mp_semaphore() -> None:
    section("multiprocessing.Semaphore")
    sem = mp.Semaphore(2)
    out: mp.Queue = mp.Queue()
    procs = [
        mp.Process(target=_mp_semaphore_worker, args=(sem, i, out))
        for i in range(4)
    ]
    for p in procs:
        p.start()
    for p in procs:
        p.join()
    while not out.empty():
        print("  ", out.get())


def _mp_producer(q: mp.Queue) -> None:
    for i in range(4):
        q.put(i)
    q.put(None)


def _mp_consumer(q: mp.Queue) -> None:
    while True:
        item = q.get()
        if item is None:
            break
        print(f"  consumer pid={mp.current_process().pid}: {item}")


def demo_mp_queue() -> None:
    section("multiprocessing.Queue")
    q: mp.Queue = mp.Queue()
    p = mp.Process(target=_mp_producer, args=(q,))
    c = mp.Process(target=_mp_consumer, args=(q,))
    p.start()
    c.start()
    p.join()
    c.join()


def _mp_pipe_sender(conn: Any) -> None:
    conn.send({"msg": "hello from child", "pid": mp.current_process().pid})
    conn.close()


def demo_mp_pipe() -> None:
    section("multiprocessing.Pipe — двусторонний канал")
    parent_conn, child_conn = mp.Pipe()
    p = mp.Process(target=_mp_pipe_sender, args=(child_conn,))
    p.start()
    data = parent_conn.recv()
    print(f"  parent получил: {data}")
    p.join()
    parent_conn.close()


def _pool_square(x: int) -> int:
    return x * x


def demo_mp_pool() -> None:
    section("multiprocessing.Pool + map")
    pool = mp.Pool(processes=4)
    try:
        result = pool.map(_pool_square, range(6))
    finally:
        pool.close()
        pool.join()
    print(f"  map squares: {result}")


def _mp_value_worker(counter: mp.Value, lock: mp.Lock) -> None:
    for _ in range(100_000):
        with lock:
            counter.value += 1


def demo_mp_value_and_array() -> None:
    section("multiprocessing.Value / Array с Lock")
    counter = mp.Value("i", 0)
    lock = counter.get_lock()
    procs = [mp.Process(target=_mp_value_worker, args=(counter, lock)) for _ in range(4)]
    for p in procs:
        p.start()
    for p in procs:
        p.join()
    print(f"  Value('i') с get_lock(): {counter.value}")

    arr = mp.Array("d", [0.0, 0.0, 0.0])
    arr_lock = arr.get_lock()
    with arr_lock:
        arr[0] = 1.5
        arr[1] = 2.5
    print(f"  Array: {list(arr)}")


def _mp_barrier_worker(barrier: mp.Barrier, name: str, out: mp.Queue) -> None:
    out.put(f"{name}: до barrier")
    barrier.wait()
    out.put(f"{name}: после barrier")


def demo_mp_barrier() -> None:
    section("multiprocessing.Barrier")
    barrier = mp.Barrier(3)
    out: mp.Queue = mp.Queue()
    procs = [
        mp.Process(target=_mp_barrier_worker, args=(barrier, f"P{i}", out))
        for i in range(3)
    ]
    for p in procs:
        p.start()
    for p in procs:
        p.join()
    messages = []
    while not out.empty():
        messages.append(out.get())
    for msg in messages:
        print("  ", msg)


def _mp_cond_producer(cond: Any, buffer: Any, done: Any) -> None:
    for i in range(3):
        with cond:
            buffer.append(i)
            cond.notify()
    done.set()
    with cond:
        cond.notify_all()


def _mp_cond_consumer(cond: Any, buffer: Any, done: Any) -> None:
    while True:
        with cond:
            while not buffer and not done.is_set():
                cond.wait()
            if not buffer and done.is_set():
                return
            item = buffer.pop(0)
        print(f"  consumer pid={mp.current_process().pid}: item={item}")


def demo_mp_condition() -> None:
    section("multiprocessing.Condition (через Manager)")
    with mp.Manager() as manager:
        buffer = manager.list()
        cond = manager.Condition()
        done = manager.Event()
        p = mp.Process(target=_mp_cond_producer, args=(cond, buffer, done))
        c = mp.Process(target=_mp_cond_consumer, args=(cond, buffer, done))
        p.start()
        c.start()
        p.join()
        c.join()


class ProcessSafeCounter:
    """ПОО: shared counter через Value + Lock (без Manager)."""

    def __init__(self) -> None:
        self._value = mp.Value("i", 0)
        self._lock = self._value.get_lock()

    def increment(self, n: int = 1) -> None:
        with self._lock:
            self._value.value += n

    @property
    def value(self) -> int:
        with self._lock:
            return self._value.value


def _counter_worker(counter: ProcessSafeCounter) -> None:
    for _ in range(50_000):
        counter.increment()


def demo_process_safe_class() -> None:
    section("ПОО: ProcessSafeCounter + Value/Lock")
    counter = ProcessSafeCounter()
    procs = [mp.Process(target=_counter_worker, args=(counter,)) for _ in range(4)]
    for p in procs:
        p.start()
    for p in procs:
        p.join()
    print(f"  итог: {counter.value} (ожидаем 200_000)")


def demo_processes_vs_threading() -> None:
    section("multiprocessing vs threading — когда что")
    print("  multiprocessing + Lock/Queue/Value:")
    print("    — CPU-bound, изоляция процессов, обход GIL")
    print("    — дороже: pickle, отдельная память, Manager для dict/list")
    print("  threading — см. 7-threading.py:")
    print("    — I/O, общий state в памяти одного процесса")


def main() -> None:
    print("Python multiprocessing — синхронизация процессов")
    print(f"главный процесс pid={mp.current_process().pid}")

    demo_mp_race_and_lock()
    demo_mp_event()
    demo_mp_semaphore()
    demo_mp_queue()
    demo_mp_pipe()
    demo_mp_pool()
    demo_mp_value_and_array()
    demo_mp_barrier()
    demo_mp_condition()
    demo_process_safe_class()
    demo_processes_vs_threading()
    print("\nготово.")


if __name__ == "__main__":
    main()
