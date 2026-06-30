from dataclasses import dataclass
import numpy as np
from msm_lib.serialize.BaseSerializable import BaseSerializable


@dataclass
class VelData(BaseSerializable):
    """
    Одномерный скоростной профиль (глубина — скорость).

    Attributes:
        m_depths: Глубины слоёв, м (отрицательные вниз от поверхности).
        m_vel: Скорости P-волн, м/с, соответствующие глубинам.
    """
    m_depths: np.ndarray
    m_vel: np.ndarray
