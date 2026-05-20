from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime

class EventEmitter:
    def __init__(self):
        self._listeners = {}

    def on(self, event, callback):
        self._listeners.setdefault(event, []).append(callback)

    def emit(self, event, *args, **kwargs):
        for callback in self._listeners.get(event, []):
            callback(*args, **kwargs)

class SortStrategy(ABC):
    @abstractmethod
    def sort(self, tasks): pass

class SortByPriority(SortStrategy):
    def sort(self, tasks): return sorted(tasks, key=lambda t: t.priority)

class SortByCreationDate(SortStrategy):
    def sort(self, tasks): return sorted(tasks, key=lambda t: t.created_at, reverse=True)

@dataclass
class Task:
    title: str
    priority: int
    completed: bool = False
    created_at: datetime = field(default_factory=datetime.now)

class TaskModel(EventEmitter):
    def __init__(self):
        super().__init__()
        self._tasks = []

    def add_task(self, title, priority):
        task = Task(title, priority)
        self._tasks.append(task)
        self.emit("task_added", task)

    def complete_task(self, index):
        task = self._tasks[index]
        task.completed = True
        self.emit("task_completed", task)

    def get_tasks(self, include_completed=True):
        if include_completed: return self._tasks
        return [t for t in self._tasks if not t.completed]

class TaskView:
    def show_tasks(self, tasks, title="Завдання"):
        print(f"\n--- {title} ---")
        for i, t in enumerate(tasks):
            status = "[x]" if t.completed else "[ ]"
            print(f"{i}. {status} Пріоритет:{t.priority} | {t.title}")

    def show_message(self, message):
        print(f"Повідомлення: {message}")

class TaskController:
    def __init__(self, model, view):
        self._model = model
        self._view = view
        self._sort_strategy = SortByPriority()

        self._model.on("task_added", lambda t: self._view.show_message(f"Додано: {t.title}"))
        self._model.on("task_completed", lambda t: self._view.show_message(f"Виконано: {t.title}"))

    def set_sort_strategy(self, strategy):
        self._sort_strategy = strategy

    def add_task(self, title, priority):
        self._model.add_task(title, priority)

    def complete_task(self, index):
        self._model.complete_task(index)

    def show_all(self):
        tasks = self._sort_strategy.sort(self._model.get_tasks())
        self._view.show_tasks(tasks)

def main():
    ctrl = TaskController(TaskModel(), TaskView())
    
    ctrl.add_task("Написати код", 1)
    ctrl.add_task("Випити каву", 3)
    ctrl.add_task("Пофіксити баги", 2)

    ctrl.show_all() # Сортування за пріоритетом

    ctrl.set_sort_strategy(SortByCreationDate())
    ctrl.show_all() # Сортування за часом створення

    ctrl.complete_task(1)

if __name__ == "__main__":
    main()