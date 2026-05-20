import functools

def auto_repr(cls):
    def __repr__(self):
        # Збираємо параметри, що є в __init__
        varnames = self.__init__.__code__.co_varnames[1:] # пропускаємо self
        attrs = [f"{name}={getattr(self, name, None)}" for name in varnames]
        return f"{cls.__name__}({', '.join(attrs)})"
    
    cls.__repr__ = __repr__
    return cls


def frozen(cls):
    orig_init = cls.__init__

    def new_init(self, *args, **kwargs):
        orig_init(self, *args, **kwargs)
        self._frozen = True

    def __setattr__(self, key, value):
        if getattr(self, '_frozen', False) and not key == '_frozen':
            raise AttributeError(f"Неможливо змінити '{key}' - об'єкт заморожено.")
        super(cls, self).__setattr__(key, value)

    cls.__init__ = new_init
    cls.__setattr__ = __setattr__
    return cls


def log_methods(cls):
    for attr_name, attr_value in cls.__dict__.items():
        if callable(attr_value) and not attr_name.startswith("_"):
            @functools.wraps(attr_value)
            def wrapper(self, *args, **kwargs):
                print(f"[КЛАС] Виклик {cls.__name__}.{attr_name}")
                return attr_value(self, *args, **kwargs)
            setattr(cls, attr_name, wrapper)
    return cls


@auto_repr
class Point:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y

@frozen
class ImmutableConfig:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port

@log_methods
class MathService:
    def add(self, a: float, b: float) -> float:
        return a + b

def main():
    p = Point(3.0, 4.0)
    print("Auto Repr:", repr(p))

    cfg = ImmutableConfig("localhost", 8080)
    try:
        cfg.host = "remote"
    except AttributeError as e:
        print(f"Frozen: {e}")

    svc = MathService()
    svc.add(10, 20)

if __name__ == "__main__":
    main()