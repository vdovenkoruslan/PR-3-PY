import functools
import time

def cache(max_size=128):
    def decorator(func):
        _cache = {}
        _call_order = []

        @functools.wraps(func)
        def wrapper(*args):
            if args in _cache:
                print("  [cache hit]")
                return _cache[args]
            
            print("  [cache miss]")
            result = func(*args)
            _cache[args] = result
            _call_order.append(args)

            if len(_cache) > max_size:
                oldest = _call_order.pop(0)
                del _cache[oldest]

            return result

        wrapper.cache_info = lambda: {"size": len(_cache), "max_size": max_size}
        return wrapper
    return decorator


def rate_limit(max_calls, period=60.0):
    def decorator(func):
        call_times = []

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            call_times[:] = [t for t in call_times if now - t < period]

            if len(call_times) >= max_calls:
                raise RuntimeError("Перевищено ліміт викликів!")
            
            call_times.append(now)
            return func(*args, **kwargs)
        return wrapper
    return decorator


def log(level="INFO"):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            print(f"[{level}] Виклик {func.__name__}{args}")
            start = time.perf_counter()
            try:
                result = func(*args, **kwargs)
                elapsed = time.perf_counter() - start
                print(f"[{level}] {func.__name__} -> {result} (час: {elapsed:.4f}с)")
                return result
            except Exception as e:
                print(f"[ERROR] Помилка у {func.__name__}: {e}")
                raise
        return wrapper
    return decorator

# Тестування декораторів
@cache(max_size=2)
def fibonacci(n: int) -> int:
    if n < 2: return n
    return fibonacci(n - 1) + fibonacci(n - 2)

@rate_limit(max_calls=3, period=5.0)
def send_notification(message: str) -> str:
    return f"Надіслано: {message}"

@log(level="DEBUG")
def divide(a: float, b: float) -> float:
    return a / b


def main():
    print("--- Кешування ---")
    fibonacci(5)
    fibonacci(5) # Має бути hit
    print(fibonacci.cache_info())

    print("\n--- Обмеження викликів ---")
    for i in range(4):
        try:
            print(send_notification(f"Тест {i}"))
        except RuntimeError as e:
            print(f"Помилка: {e}")

    print("\n--- Логування ---")
    divide(10, 2)
    try:
        divide(10, 0)
    except ZeroDivisionError:
        pass

if __name__ == "__main__":
    main()