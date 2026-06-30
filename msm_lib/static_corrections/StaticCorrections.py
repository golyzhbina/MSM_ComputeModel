from dataclasses import dataclass
from msm_lib.serialize.BaseSerializable import BaseSerializable
import numpy as np


@dataclass
class StaticCorrections(BaseSerializable):
    """
    Статические поправки к временам пробега.

    Attributes:
        data: Массив целочисленных сдвигов в отсчётах для каждого годографа.
    """
    data: np.ndarray
