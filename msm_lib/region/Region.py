from dataclasses import dataclass
import numpy as np
from msm_lib.serialize.BaseSerializable import BaseSerializable


@dataclass
class Region(BaseSerializable):
    """
    Прямоугольная сетка гипотетических положений микросейсмических событий.

    Attributes:
        start_x: Начальная координата X сетки, м.
        start_y: Начальная координата Y сетки, м.
        amount_x: Число узлов по оси X.
        amount_y: Число узлов по оси Y.
        step: Шаг сетки, м.
        list_of_source: Массив координат (X, Y) всех узлов сетки.
    """
    start_x: float
    start_y: float
    amount_x: int
    amount_y: int
    step: int
    list_of_source: np.ndarray
