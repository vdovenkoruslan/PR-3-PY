from abc import ABC, abstractmethod
from datetime import datetime

class SingletonMeta(type):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class LogFormatter(ABC):
    @abstractmethod
    def format(self, level: str, message: str, timestamp: datetime) -> str:
        pass

class PlainFormatter(LogFormatter):
    def format(self, level, message, timestamp):
        return f"[{level}] {timestamp.strftime('%H:%M:%S')} - {message}"

class JSONFormatter(LogFormatter):
    def format(self, level, message, timestamp):
        return f'{{"level": "{level}", "time": "{timestamp}", "message": "{message}"}}'

class FormatterFactory:
    _formatters = {
        "plain": PlainFormatter,
        "json": JSONFormatter,
    }

    @classmethod
    def register(cls, name, formatter_cls):
        cls._formatters[name] = formatter_cls

    @classmethod
    def create(cls, name):
        if name not in cls._formatters:
            raise ValueError("Невідомий форматер")
        return cls._formatters[name]()

class Logger(metaclass=SingletonMeta):
    def __init__(self, formatter_name="plain"):
        self._formatter = FormatterFactory.create(formatter_name)
        self._log_history = []

    def set_formatter(self, name):
        self._formatter = FormatterFactory.create(name)

    def log(self, level, message):
        formatted = self._formatter.format(level, message, datetime.now())
        print(formatted)
        self._log_history.append(formatted)

def main():
    logger1 = Logger("plain")
    logger2 = Logger()
    print(f"Чи це один об'єкт Singleton? {logger1 is logger2}") 

    logger1.log("INFO", "Система запущена")
    
    logger1.set_formatter("json")
    logger1.log("ERROR", "Помилка бази даних")

if __name__ == "__main__":
    main()