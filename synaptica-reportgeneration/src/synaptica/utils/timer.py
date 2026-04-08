import time

def timeit(func=None, resolution=3):
    """Function timer with optional configurable decimal resolution"""

    def decorator(f):
        def wrapper(*args, **kwargs):
            start = time.perf_counter()
            out = f(*args, **kwargs)
            print(
                f"> {f.__name__} :: {(time.perf_counter() - start):.{resolution}f} sec"
            )
            return out

        return wrapper

    # Called without arguments: @timeit
    if func is not None:
        return decorator(func)

    # Called with arguments: @timeit(resolution=5)
    return decorator


class Timer:
    """Context timer"""

    def __init__(self, name, resolution: int = 1, suffix: str = None):
        self.name = name
        self.resolution = resolution
        self.suffix = suffix

    def __enter__(self):
        self.start = time.time()
        return self

    def __exit__(self, type, value, traceback):
        if self.suffix:
            print(
                f"{self.name} ({self.suffix}) :: {
                    (time.time() - self.start):.{self.resolution}f}s"
            )
        else:
            print(f"{self.name} :: {(time.time() - self.start):.{self.resolution}f}s")
