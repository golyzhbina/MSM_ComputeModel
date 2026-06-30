import numpy as np
import scipy.signal as ss
from math import ceil
from .StaticCorrections import StaticCorrections
from msm_lib.traces.Traces import Traces
from msm_lib.region import Region
from msm_lib.travel_time import TravelTime
from typing import List


class StaticCorrectionsGetter:
    """Расчёт статических поправок итеративной корреляцией."""

    @staticmethod
    def get_static_corrections(
        traces: Traces,
        region: Region,
        travel_time: TravelTime,
        source_coords: List[int],
        time_interval: List[int],
        amount_iters: int,
        batch_size: int,
        window_size: int,
        subtrahend: int) -> StaticCorrections:
        """
        Вычисляет статические сдвиги трасс относительно опорного источника.

        Применяет кинематические поправки для заданного источника,
        затем итеративно выравнивает трассы кросс-корреляцией
        с усреднённой опорной трассой.

        Args:
            traces: Сейсмограмма.
            region: Сетка источников.
            travel_time: Время пробега для всех источников.
            source_coords: Координаты [X, Y] опорного источника, м.
            time_interval: Временное окно [начало, конец] в отсчётах.
            amount_iters: Число итераций выравнивания.
            batch_size: Размер пакета трасс за одну итерацию.
            window_size: Полуширина окна поиска корреляции, отсчёты.
            subtrahend: Уменьшение window_size на каждой итерации.

        Returns:
            StaticCorrections со сдвигами в отсчётах для каждой трассы.
        """
        source_x, source_y = source_coords
        idx_x = (source_x - region.start_x) // region.step
        idx_y = (source_y - region.start_y) // region.step
        idx_tt = idx_y * region.amount_x + idx_x

        tt = travel_time.data[idx_tt]

        lb = abs(min(tt)) if min(tt) < 0 else 0
        lb += time_interval[0]
        rb = time_interval[1] - max(tt)

        traces_with_kin = []

        for i, t in enumerate(tt):
            traces_with_kin.append(traces.data[i][lb + t:rb + t])

        traces_with_kin = np.array(traces_with_kin)

        shifts = [0] * traces_with_kin.shape[0]
        amount_batches = int(ceil(float(traces_with_kin.shape[0]) / batch_size))

        for _ in range(amount_iters):
            for batch_i in range(amount_batches):
                start_tr_i = batch_i * batch_size
                end_tr_i = min((batch_i + 1) * batch_size, traces_with_kin.shape[0])

                min_shift = min(shifts[start_tr_i:end_tr_i])
                start_sample = 0 if min_shift > 0 else -min_shift

                max_shift = max(shifts[start_tr_i:end_tr_i])
                end_sample = traces_with_kin.shape[1] if max_shift <= 0 else traces_with_kin.shape[1] - max_shift

                mid_trace_data = np.array([traces_with_kin[i, start_sample + shifts[i]:end_sample + shifts[i]] for i in range(start_tr_i, end_tr_i)], dtype=np.float32)
                mid_trace = np.mean(mid_trace_data, axis=0)
                for tr_i in range(start_tr_i, end_tr_i):
                    cor_func = ss.correlate(traces_with_kin[tr_i, start_sample + shifts[tr_i]:end_sample + shifts[tr_i]], mid_trace, mode="full")
                    shifts[tr_i] += np.argmax(cor_func[mid_trace_data.shape[1] - window_size: mid_trace_data.shape[1] + window_size]) - window_size
            window_size -= subtrahend

        return StaticCorrections(np.array(shifts, dtype=np.int32))
