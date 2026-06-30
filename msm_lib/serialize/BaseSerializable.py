
import importlib
import numpy as np
from dataclasses import dataclass, asdict, fields
from typing import Any, Dict, Type


class BaseSerializable:
    """
    Базовый класс сериализации объектов библиотеки в JSON.

    Поддерживает numpy-массивы, вложенные словари и списки.
    Используется для сохранения промежуточных результатов MSM-обработки.
    """
    __version__ = 1

    def serialize(self) -> Dict[str, Any]:
        """
        Преобразует объект в словарь, пригодный для записи в JSON.

        Returns:
            Словарь с метаданными (__class__, __module__, __version__)
            и сериализованными полями объекта.
        """
        if hasattr(self, '_asdict'):
            data = asdict(self)
        else:
            data = vars(self)

        for key, value in data.items():
            if isinstance(value, np.ndarray):
                data[key] = {"type": np.ndarray.__name__, "value": value.tolist()}
            elif isinstance(value, dict):
                data[key] = {"type": "dict", "value": self._serialize_dict(value)}
            elif isinstance(value, (list, set)):
                data[key] = {"type": type(value).__name__, "value": self._serialize_list(list(value))}
            else:
                data[key] = {"type": type(value).__name__, "value": value}

        data['__class__'] = self.__class__.__name__
        data['__version__'] = self.__version__
        data['__module__'] = self.__class__.__module__
        return data

    def _serialize_dict(self, d: Dict) -> Dict:
        """
        Рекурсивно сериализует вложенный словарь.

        Args:
            d: Словарь с произвольными значениями.

        Returns:
            Словарь с сериализованными значениями.
        """
        for k, v in d.items():
            if isinstance(v, np.ndarray):
                d[k] = v.tolist()
            elif isinstance(v, dict):
                d[k] = self._serialize_dict(v)
            elif isinstance(v, (list, tuple)):
                d[k] = self._serialize_list(list(v))
        return d

    def _serialize_list(self, lst: list) -> list:
        """
        Рекурсивно сериализует элементы списка.

        Args:
            lst: Список произвольных значений.

        Returns:
            Список с сериализованными элементами.
        """
        return [self._serialize_item(item) for item in lst]

    def _serialize_item(self, item: Any) -> Any:
        """
        Сериализует один элемент: массив, словарь, список или скаляр.

        Args:
            item: Значение произвольного типа.

        Returns:
            JSON-совместимое представление элемента.
        """
        if isinstance(item, np.ndarray):
            return item.tolist()
        elif isinstance(item, dict):
            return self._serialize_dict(item)
        elif isinstance(item, (list, tuple)):
            return self._serialize_list(list(item))
        return item

    @staticmethod
    def deserialize(data: Dict[str, Any], version: int = 1):
        """
        Восстанавливает объект из словаря, полученного методом serialize.

        Args:
            data: Сериализованный словарь с метаданными класса.
            version: Версия формата сериализации (зарезервировано).

        Returns:
            Экземпляр исходного класса с восстановленными полями.
        """
        name_function = {
            int.__name__: int,
            float.__name__: float,
            str.__name__: str,
            set.__name__: set,
            list.__name__: list,
            dict.__name__: dict,
            tuple.__name__: tuple,
            np.ndarray.__name__: np.array,
            bool.__name__: bool
        }

        version = data.pop('__version__')
        class_name = data.pop('__class__')
        module_name = data.pop('__module__')
        module = importlib.import_module(module_name)
        cls = getattr(module, class_name)

        obj = cls.__new__(cls)
        for key, value in data.items():
            setattr(obj, key, name_function[value.get("type")](value.get("value")))

        if hasattr(obj, '__post_init__'):
            obj.__post_init__()

        return obj
