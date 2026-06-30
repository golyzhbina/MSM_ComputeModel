from dataclasses import dataclass
import numpy as np
from msm_lib.serialize.BaseSerializable import BaseSerializable


@dataclass
class Tensor(BaseSerializable):
    """
    Тензор моментов сейсмического источника.

    Attributes:
        data: Вектор из 6 компонент тензора (xx, yy, zz, yz, xz, xy),
              используемый для расчёта амплитуд излучения.
    """
    data: np.ndarray
