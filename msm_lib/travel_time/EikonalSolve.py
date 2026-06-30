from dataclasses import dataclass
import numpy as np
from msm_lib.serialize.BaseSerializable import BaseSerializable


@dataclass
class EikonalSolve(BaseSerializable):
    """
    Решение уравнения Эйконала на скоростном поле.

    Attributes:
        data: 2D массив времён пробега (или расстояний) от источника
              до каждого узла расчётной сетки.
    """
    data: np.ndarray
