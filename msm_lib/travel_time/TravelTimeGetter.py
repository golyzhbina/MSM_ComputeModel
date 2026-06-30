import numpy as np
from math import sqrt
from .TravelTime import TravelTime
from .EikonalSolve import EikonalSolve
from msm_lib.receivers.ReceiversCoords import ReceiversCoords
from msm_lib.region.Region import Region


class TravelTimeGetter:
    """Извлечение времени пробега из решения уравнения Эйконала."""

    @staticmethod
    def get_times_as_inds_with_vel_model(eikonal_solve: EikonalSolve, rec_coords: ReceiversCoords, dt: int) -> np.ndarray:
        """
        Преобразует поле времени Эйконала в индексы отсчётов сейсмограммы.

        Для каждого узла сетки источников извлекает время пробега до
        каждого приёмника и нормирует относительно минимального времени
        в данном источнике.

        Args:
            eikonal_solve: Решение уравнения Эйконала.
            rec_coords: Индексы приёмников на сетке (из ReceiversCoordsProcessor).
            dt: Шаг дискретизации сейсмограммы, мс.

        Returns:
            TravelTime с индексами отсчётов формы (N_sources, N_receivers).
        """
        time_travel = eikonal_solve.data[-1] * 1000 / dt
        times_for_all_source = list()
        receivers_coords_on_net = rec_coords.data

        for i in range(len(receivers_coords_on_net)):
            times_for_source = list()
            for receiver in receivers_coords_on_net[i]:
                times_for_source.append(time_travel[receiver[0]])
            local_min = min(times_for_source)
            times_for_source = [int(n - local_min) for n in times_for_source]
            times_for_all_source.append(np.array(times_for_source))

        return TravelTime(np.array(times_for_all_source))
