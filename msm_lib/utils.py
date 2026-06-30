import json
from pathlib import Path
from msm_lib.serialize import BaseSerializable


def dump_obj(obj, path: Path):
    """
    Сериализует объект библиотеки в JSON-файл.

    Args:
        obj: Экземпляр, наследующий BaseSerializable.
        path: Путь к выходному JSON-файлу.
    """
    with open(path, "w") as f:
        json.dump(obj.serialize(), f)


def load_obj(path: Path):
    """
    Загружает объект из JSON-файла и восстанавливает его через BaseSerializable.

    Args:
        path: Путь к JSON-файлу, созданному функцией dump_obj.

    Returns:
        Восстановленный экземпляр класса данных.
    """
    with open(path, "r") as f:
        data = json.load(f)
    return BaseSerializable.deserialize(data, 1)
