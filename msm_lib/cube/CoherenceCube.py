from dataclasses import dataclass
import numpy as np
from msm_lib.serialize.BaseSerializable import BaseSerializable


@dataclass
class CoherenceCube(BaseSerializable):
    """
    Куб когерентности (сембланса) MSM-обработки.

    Attributes:
        data: 3D массив формы (N_y, N_x, N_time) — суммированные амплитуды
              для каждого положения источника и момента времени.
        t0: Начальное время, мс.
        dt: Шаг по времени, мс.
    """
    data: np.ndarray
    t0: int
    dt: int
