from dataclasses import dataclass
import numpy as np
from msm_lib.serialize.BaseSerializable import BaseSerializable


@dataclass
class Traces(BaseSerializable):
    """
    Сейсмограмма — набор трасс микросейсмического мониторинга.

    Attributes:
        data: Массив амплитуд формы (N_traces, N_samples).
        t0: Начальное время записи, мс.
        dt: Шаг дискретизации, мс.
        is_normalized: Признак нормализации амплитуд.
    """
    data: np.ndarray
    t0: int  # в мс
    dt: int  # в мс
    is_normalized: bool = False
