from abc import abstractmethod
import hashlib

class PluginMeta(type):
    _registry = {}
    REQUIRED_ATTRS = ("name", "version")

    def __new__(mcs, cls_name, bases, namespace):
        cls = super().__new__(mcs, cls_name, bases, namespace)
        if bases:
            for attr in mcs.REQUIRED_ATTRS:
                if not hasattr(cls, attr):
                    raise TypeError(f"Клас {cls_name} не має обов'язкового атрибута '{attr}'")
            mcs._registry[getattr(cls, "name")] = cls
        return cls

    @classmethod
    def get_registry(mcs):
        return mcs._registry.copy()

    @classmethod
    def create_plugin(mcs, plugin_name):
        if plugin_name not in mcs._registry:
            raise ValueError(f"Плагін '{plugin_name}' не знайдено.")
        return mcs._registry[plugin_name]()


class BasePlugin(metaclass=PluginMeta):
    @abstractmethod
    def execute(self, data: str) -> str:
        pass


class UpperPlugin(BasePlugin):
    name = "upper"
    version = "1.0"
    def execute(self, data: str) -> str:
        return data.upper()


class ReversePlugin(BasePlugin):
    name = "reverse"
    version = "1.0"
    def execute(self, data: str) -> str:
        return data[::-1]


class CensorPlugin(BasePlugin):
    name = "censor"
    version = "1.1"
    def execute(self, data: str) -> str:
        return data.replace("Світ", "***")


# Динамічне створення класу
def hash_execute(self, data: str) -> str:
    return hashlib.md5(data.encode()).hexdigest()

HashPlugin = type("HashPlugin", (BasePlugin,), {
    "name": "hash", 
    "version": "2.0", 
    "execute": hash_execute
})


def main():
    print("Зареєстровані плагіни:")
    for name, cls in PluginMeta.get_registry().items():
        print(f"  {name} (v{cls.version}): {cls.__name__}")

    test_data = "Привіт Світ"
    print(f"\nОбробка тексту: '{test_data}'")
    for name in PluginMeta.get_registry():
        plugin = PluginMeta.create_plugin(name)
        print(f"  {name}: {plugin.execute(test_data)}")

    # Тест на помилку відсутності обов'язкових атрибутів
    try:
        class BadPlugin(BasePlugin):
            pass
    except TypeError as e:
        print(f"\nОчікувана помилка: {e}")


if __name__ == "__main__":
    main()