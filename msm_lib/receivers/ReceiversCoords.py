from dataclasses import dataclass
import numpy as np
from msm_lib.serialize.BaseSerializable import BaseSerializable


@dataclass
class ReceiversCoords(BaseSerializable):
    """
    Координаты приёмников поверхностной сейсморазведки.

    Attributes:
        data: Массив формы (N, 2) — пары (X, Y) в метрах.
    """
    data: np.ndarray
