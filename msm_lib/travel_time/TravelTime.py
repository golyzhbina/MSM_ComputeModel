from dataclasses import dataclass
import numpy as np
from msm_lib.serialize.BaseSerializable import BaseSerializable


@dataclass
class TravelTime(BaseSerializable):
    """
    Время пробега от гипотетических источников до приёмников.

    Attributes:
        data: Массив формы (N_sources, N_receivers) — индексы отсчётов
              в сейсмограмме (относительно минимума по приёмникам).
    """
    data: np.ndarray
