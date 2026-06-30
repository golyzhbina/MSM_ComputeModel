from .ReceiversCoords import ReceiversCoords
import numpy as np


class ReceiversCoordsReader:
    """Чтение координат приёмников из файлов."""

    @staticmethod
    def read_coords(filename: str) -> ReceiversCoords:
        """
        Загружает координаты приёмников из NumPy-файла.

        Args:
            filename: Путь к .npy-файлу с массивом формы (N, 2).

        Returns:
            Объект ReceiversCoords с координатами X, Y.
        """
        f = np.load(filename)
        return ReceiversCoords(f)
