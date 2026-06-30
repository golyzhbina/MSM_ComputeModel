import numpy as np
from dataclasses import dataclass
from msm_lib.serialize.BaseSerializable import BaseSerializable
from .Traces import Traces


class TracesMerger:
    """Объединение нескольких сейсмограмм в одну."""

    @staticmethod
    def merge_traces(traces1: Traces, traces2: Traces, part_size: int) -> Traces:
        """
        Склеивает две сейсмограммы по оси времени.

        Берёт полностью traces1 и первые part_size отсчётов из traces2.

        Args:
            traces1: Первая (основная) сейсмограмма.
            traces2: Вторая сейсмограмма, фрагмент которой добавляется.
            part_size: Число отсчётов из traces2 для добавления.

        Returns:
            Новый объект Traces с объединёнными данными.
        """
        traces = np.hstack((traces1.data, traces2.data[:, :part_size]))
        return Traces(traces, traces1.t0, traces1.dt, traces1.is_normalized)
