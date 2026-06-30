import numpy as np
from .StaticCorrections import StaticCorrections
from msm_lib.traces.Traces import Traces
from msm_lib.travel_time import TravelTime


class StaticCorrectionsProcessor:
    """Применение статических поправок к времени пробега и сейсмограмме."""

    @staticmethod
    def apply_stats(travel_time: TravelTime, static_corrections: StaticCorrections):
        """
        Добавляет статические сдвиги к времени пробега.

        Сдвигает индексы времени пробега на поправки каждой трассы
        и нормирует результат относительно минимума.

        Args:
            travel_time: Исходное время пробега.
            static_corrections: Сдвиги в отсчётах по трассам.

        Returns:
            Новый TravelTime с учётом статических поправок.
        """
        new_tt = travel_time.data.copy()
        for i in range(travel_time.data.shape[0]):
            new_tt[i] += static_corrections.data
        new_tt -= np.min(new_tt)
        return TravelTime(new_tt)

    @staticmethod
    def apply_stats_to_traces(traces: Traces, static_corrections: StaticCorrections):
        """
        Сдвигает трассы на статические поправки и обрезает общую длину.

        Args:
            traces: Исходная сейсмограмма.
            static_corrections: Сдвиги в отсчётах по трассам.

        Returns:
            Новый Traces с выровненными трассами одинаковой длины.
        """
        border = (0 if min(static_corrections.data) > 0 else -min(static_corrections.data), traces.data.shape[1] - max(static_corrections.data))
        trs_data = traces.data.copy()
        data = np.array([trs_data[i][border[0] + static_corrections.data[i]:border[1] + static_corrections.data[i]] for i in range(trs_data.shape[0])])
        return Traces(data, traces.t0, traces.dt, traces.is_normalized)
