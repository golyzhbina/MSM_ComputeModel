import numpy as np
from numpy.ma import ceil
from scipy import interpolate

from msm_lib.region.Region import Region
from .VelocityModel import VelocityModel
from msm_lib.receivers.ReceiversCoordsProcessor import distance
from msm_lib.velocity_model.VelData import VelData
from msm_lib.receivers.ReceiversCoords import ReceiversCoords


class VelocityModelGetter:
    """
    Построение 2D скоростного поля из 1D профиля.

    Интерполирует вертикальный профиль в горизонтально-однородное поле,
    размер которого определяется охватом приёмников и сетки источников.
    """

    @staticmethod
    def get_model(depths_vel: VelData,
                  receiver_coords: ReceiversCoords,
                  region: Region,
                  step: int):
        """
        Создаёт 2D скоростную модель для решения уравнения Эйконала.

        Args:
            depths_vel: Одномерный скоростной профиль.
            receiver_coords: Координаты приёмников.
            region: Сетка гипотетических источников.
            step: Шаг дискретизации поля, м.

        Returns:
            VelocityModel с 2D полем скоростей.
        """
        depths, speeds = depths_vel.m_depths, depths_vel.m_vel
        max_depth, depths = VelocityModelGetter.__get_abs_depths(depths)
        speed_func = VelocityModelGetter.__regularization_data(depths, speeds)
        field = VelocityModelGetter.__create_field(0,
                                                   speed_func,
                                                   int(ceil(max(depths) / step)),
                                                   VelocityModelGetter.__calc_width(receiver_coords, region, step),
                                                   step)
        return VelocityModel(m_step=step, m_field=field, m_max_depth=int(max_depth))

    @staticmethod
    def __get_abs_depths(depths: np.ndarray) -> tuple:
        """
        Переводит глубины в положительные отсчёты от максимальной глубины.

        Args:
            depths: Массив глубин (отрицательных).

        Returns:
            Кортеж (max_depth, нормализованные_глубины).
        """
        max_depth = min(depths)
        depths -= max_depth
        return max_depth, depths

    @staticmethod
    def __regularization_data(abs_depth: np.ndarray, speeds: np.ndarray):
        """
        Строит интерполяционную функцию скорость(глубина).

        Args:
            abs_depth: Положительные глубины.
            speeds: Скорости на этих глубинах.

        Returns:
            Функция scipy.interpolate.interp1d.
        """
        return interpolate.interp1d(abs_depth, speeds)

    @staticmethod
    def __create_field(start_depth: int, speed_func, length: int, weigh: int, step: int) -> np.ndarray:
        """
        Заполняет 2D поле скоростями по вертикальному профилю.

        Горизонтально поле однородно: каждый столбец повторяет 1D профиль.

        Args:
            start_depth: Начальная глубина, м.
            speed_func: Интерполятор скорости.
            length: Число узлов по глубине.
            weigh: Число узлов по горизонтали.
            step: Шаг сетки, м.

        Returns:
            Массив скоростей формы (length, weigh).
        """
        field = np.ones((length, weigh))
        for i in range(length):
            field[i] *= speed_func(start_depth + step * i)
        return field

    @staticmethod
    def __calc_width(rec_coords: ReceiversCoords, region: Region, step: int) -> int:
        """
        Вычисляет ширину поля как максимальное расстояние приёмник–источник.

        Args:
            rec_coords: Координаты приёмников.
            region: Сетка источников.
            step: Шаг сетки, м.

        Returns:
            Число узлов по горизонтали (округлено вверх).
        """
        receivers_coords = rec_coords.data
        weigh = max([distance(point1[0], point1[1], point2[0], point2[1])
                     for point1 in receivers_coords for point2 in region.list_of_source])
        return int(ceil(weigh / step))
