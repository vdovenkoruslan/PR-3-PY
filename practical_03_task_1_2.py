class ValidatedField:
    def __init__(self, expected_type, min_value=None, max_value=None):
        self.expected_type = expected_type
        self.min_value = min_value
        self.max_value = max_value

    def __set_name__(self, owner, name):
        self.public_name = name
        self.private_name = '_' + name

    def __get__(self, obj, objtype=None):
        if obj is None: return self
        return getattr(obj, self.private_name)

    def __set__(self, obj, value):
        if not isinstance(value, self.expected_type):
            raise TypeError(f"Атрибут '{self.public_name}' має бути типу {self.expected_type.__name__}")
        
        if self.min_value is not None and value < self.min_value:
            raise ValueError(f"Значення '{self.public_name}' не може бути менше {self.min_value}")
            
        if self.max_value is not None and value > self.max_value:
            raise ValueError(f"Значення '{self.public_name}' не може бути більше {self.max_value}")

        setattr(obj, self.private_name, value)


class ConfigSection:
    _sections = {}

    def __init_subclass__(cls, section_name="", **kwargs):
        super().__init_subclass__(**kwargs)
        if section_name:
            cls._sections[section_name] = cls

    @classmethod
    def list_sections(cls):
        return list(cls._sections.keys())


class DatabaseConfig(ConfigSection, section_name="database"):
    host = ValidatedField(str)
    port = ValidatedField(int, min_value=1, max_value=65535)

    def __init__(self, host, port):
        self.host = host
        self.port = port


class LoggingConfig(ConfigSection, section_name="logging"):
    level = ValidatedField(str)
    max_file_size_mb = ValidatedField(int, min_value=1, max_value=1024)

    def __init__(self, level, max_file_size_mb):
        self.level = level
        self.max_file_size_mb = max_file_size_mb


def main():
    print(f"Зареєстровані секції: {ConfigSection.list_sections()}")
    
    db = DatabaseConfig("localhost", 5432)
    print(f"DB Config: {db.host}:{db.port}")

    try:
        db.port = "8080" # Помилка типу
    except TypeError as e:
        print(f"Помилка валідації типу: {e}")

    try:
        db.port = 90000 # Помилка значення
    except ValueError as e:
        print(f"Помилка валідації діапазону: {e}")

if __name__ == "__main__":
    main()