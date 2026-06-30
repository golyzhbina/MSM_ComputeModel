from dataclasses import dataclass
import numpy as np
from msm_lib.serialize.BaseSerializable import BaseSerializable


@dataclass
class Maxes(BaseSerializable):
    """
    Найденные локальный максимумы куба когерентности (кандидаты на события).

    Attributes:
        data: Массив формы (N, 4) — [индекс_y, индекс_x, индекс_t, амплитуда]
              в индексах сетки и времени.
        conv_data: Массив формы (N, 4) — [Y, X, время_мс, амплитуда]
                   в физических координатах и времени.
    """
    data: np.ndarray
    conv_data: np.ndarray
