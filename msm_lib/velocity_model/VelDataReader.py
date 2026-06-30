import numpy as np
import matplotlib.pyplot as plt
from .VelData import VelData


class VelDataReader:
    """Чтение скоростных профилей из файлов."""

    @staticmethod
    def read_velocities(filename: str, step: int) -> list:
        """
        Загружает скорости без явных глубин, генерируя равномерную сетку.

        Args:
            filename: Путь к .npy-файлу с одномерным массивом скоростей.
            step: Шаг по глубине между отсчётами, м.

        Returns:
            VelData с глубинами [0, -step, -2*step, ...] и скоростями.
        """
        vel = np.load(filename)
        return VelData(np.arange(0, -len(vel) * step, -step), vel)

    @staticmethod
    def read_velocities_with_depths(filename: str) -> list:
        """
        Загружает скоростной профиль с явными глубинами.

        Args:
            filename: Путь к .npy-файлу формы (N, 2): [глубина, скорость].

        Returns:
            VelData с парами глубина — скорость.
        """
        vel = np.load(filename)
        return VelData(vel[:, 0], vel[:, 1])
