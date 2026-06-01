# threading — потоки в одном процессе (общая память, GIL для CPU-bound).
# Упор: Lock, RLock, Condition, Event, Semaphore, Barrier, очереди.
# Процессы и multiprocessing — в 8-proccess.py
# Запуск: python3 7-threading.py

import threading
import time
from queue import Queue


def section(title: str) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def demo_race_without_lock() -> None:
    section("threading: гонка без Lock")
    counter = {"value": 0}

    def worker() -> None:
        for _ in range(100_000):
            counter["value"] += 1

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(
        f"  ожидали 400_000, получили {counter['value']} "
        "(из-за GIL иногда «случайно» верно — гонка всё равно возможна)"
    )


def demo_lock() -> None:
    section("threading.Lock — взаимное исключение")
    counter = {"value": 0}
    lock = threading.Lock()

    def worker() -> None:
        for _ in range(100_000):
            with lock:
                counter["value"] += 1

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(f"  с Lock: {counter['value']}")


def demo_rlock() -> None:
    section("threading.RLock — реентерабельный замок")
    rlock = threading.RLock()
    depth = {"n": 0}

    def recursive(n: int) -> None:
        with rlock:
            depth["n"] += 1
            print(f"  поток {threading.current_thread().name}, уровень {depth['n']}")
            if n > 0:
                recursive(n - 1)
            depth["n"] -= 1

    t = threading.Thread(target=recursive, args=(2,))
    t.start()
    t.join()
    print("  один поток может захватить RLock несколько раз; обычный Lock — deadlock")


def demo_event() -> None:
    section("threading.Event — сигнал «готово» / «стоп»")
    ready = threading.Event()
    results: list[str] = []

    def worker() -> None:
        print("  worker: жду ready...")
        ready.wait()
        results.append("данные загружены")
        print("  worker: работаю после сигнала")

    t = threading.Thread(target=worker)
    t.start()
    time.sleep(0.05)
    print("  main: подготавливаю ресурсы...")
    ready.set()
    t.join()
    print(f"  main: {results}")


def demo_semaphore() -> None:
    section("threading.Semaphore — ограничение параллелизма (пул соединений)")
    pool = threading.Semaphore(2)
    log: list[str] = []
    log_lock = threading.Lock()

    def use_connection(conn_id: int) -> None:
        with pool:
            with log_lock:
                log.append(f"conn {conn_id} занята")
            time.sleep(0.05)
            with log_lock:
                log.append(f"conn {conn_id} свободна")

    threads = [threading.Thread(target=use_connection, args=(i,)) for i in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("  ", " -> ".join(log[:6]), "...")


def demo_condition() -> None:
    section("threading.Condition — producer / consumer")
    buffer: list[int] = []
    cond = threading.Condition()
    done = False

    def producer() -> None:
        nonlocal done
        for i in range(5):
            with cond:
                buffer.append(i)
                print(f"  producer: положил {i}, len={len(buffer)}")
                cond.notify()
        with cond:
            done = True
            cond.notify_all()

    def consumer() -> None:
        while True:
            with cond:
                while not buffer and not done:
                    cond.wait()
                if not buffer and done:
                    break
                item = buffer.pop(0)
            print(f"  consumer: взял {item}")

    pt = threading.Thread(target=producer)
    ct = threading.Thread(target=consumer)
    pt.start()
    ct.start()
    pt.join()
    ct.join()


def demo_barrier() -> None:
    section("threading.Barrier — все потоки ждут друг друга")
    barrier = threading.Barrier(3)
    phases: list[str] = []
    phases_lock = threading.Lock()

    def worker(name: str) -> None:
        with phases_lock:
            phases.append(f"{name}: фаза 1")
        barrier.wait()
        with phases_lock:
            phases.append(f"{name}: фаза 2 (после barrier)")

    threads = [threading.Thread(target=worker, args=(f"T{i}",)) for i in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("  ", phases)


def demo_queue_thread_safe() -> None:
    section("queue.Queue — потокобезопасная очередь без ручного Lock")
    q: Queue[int] = Queue(maxsize=3)

    def producer() -> None:
        for i in range(5):
            q.put(i)
            print(f"  put {i}")

    def consumer() -> None:
        for _ in range(5):
            item = q.get()
            print(f"  get {item}")
            q.task_done()
        q.join()

    threading.Thread(target=producer).start()
    threading.Thread(target=consumer).start()
    time.sleep(0.2)


def demo_thread_local() -> None:
    section("threading.local — данные «свои» у каждого потока")
    storage = threading.local()

    def worker(name: str) -> None:
        storage.name = name
        time.sleep(0.02)
        print(f"  {threading.current_thread().name}: storage.name = {storage.name!r}")

    threads = [threading.Thread(target=worker, args=(f"user-{i}",)) for i in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


class ThreadSafeBankAccount:
    """Счёт с RLock — несколько методов могут вызывать друг друга под одним замком."""

    def __init__(self, balance: float) -> None:
        self._balance = balance
        self._lock = threading.RLock()

    def deposit(self, amount: float) -> None:
        with self._lock:
            self._balance += amount

    def withdraw(self, amount: float) -> bool:
        with self._lock:
            if amount > self._balance:
                return False
            self._balance -= amount
            return True

    @property
    def balance(self) -> float:
        with self._lock:
            return self._balance


def demo_thread_safe_class() -> None:
    section("ПОО: ThreadSafeBankAccount + Lock")
    account = ThreadSafeBankAccount(1000.0)

    def client(op: str, amount: float) -> None:
        if op == "dep":
            account.deposit(amount)
        else:
            account.withdraw(amount)

    ops = [
        ("dep", 100), ("wd", 50), ("dep", 200),
        ("wd", 30), ("wd", 5000), ("dep", 10),
    ]
    threads = [threading.Thread(target=client, args=op) for op in ops]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"  итоговый баланс: {account.balance}")


def demo_threading_note() -> None:
    section("threading vs multiprocessing")
    print("  потоки — I/O, общая память, GIL мешает CPU-bound")
    print("  процессы — см. 8-proccess.py")


def main() -> None:
    print("Python threading — синхронизация потоков")
    print(f"главный поток: {threading.main_thread().name}")

    demo_race_without_lock()
    demo_lock()
    demo_rlock()
    demo_event()
    demo_semaphore()
    demo_condition()
    demo_barrier()
    demo_queue_thread_safe()
    demo_thread_local()
    demo_thread_safe_class()
    demo_threading_note()
    print("\nготово.")


if __name__ == "__main__":
    main()
