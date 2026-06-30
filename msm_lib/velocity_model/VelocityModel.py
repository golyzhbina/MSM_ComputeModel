import numpy as np
from typing import Any
from dataclasses import dataclass

from msm_lib.serialize.BaseSerializable import BaseSerializable


@dataclass
class VelocityModel(BaseSerializable):
    """
    Двумерное скоростное поле для расчёта времени пробега.

    Attributes:
        m_step: Шаг сетки по горизонтали и глубине, м.
        m_field: Массив скоростей формы (N_depth, N_horizontal).
        m_max_depth: Максимальная глубина модели (отрицательная), м.
    """
    m_step: int
    m_field: np.ndarray
    m_max_depth: float
