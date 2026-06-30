from dataclasses import dataclass
import numpy as np
from msm_lib.serialize.BaseSerializable import BaseSerializable


@dataclass
class DetectFunction(BaseSerializable):
    """
    Функция детектирования микросейсмических событий.

    Attributes:
        data: Амплитуда куба когерентности в точке максимума по пространству
              для каждого момента времени.
        t: Временная ось, мс.
    """
    data: np.ndarray
    t: np.ndarray
