import numpy as np
from .Tensor import Tensor
from .CoherenceCube import CoherenceCube
from msm_lib.traces.Traces import Traces
from msm_lib.travel_time.TravelTime import TravelTime
from msm_lib.region.Region import Region
from msm_lib.receivers.ReceiversCoords import ReceiversCoords


class CoherenceCubeGetter:
    """
    Построение куба когерентности методом когерентного суммирования.

    Суммирует амплитуды трасс с учётом расчётного времени пробега
    для каждого гипотетического положения микросейсмического события.
    """

    @staticmethod
    def create_cube(traces: Traces,
                    travel_time: TravelTime,
                    region: Region,
                    ) -> CoherenceCube:
        """
        Строит куб когерентности без учёта тензора моментов.

        Для каждого узла сетки и каждого момента времени суммирует
        амплитуды трасс, сдвинутые на расчётное время пробега.

        Args:
            traces: Отфильтрованная сейсмограмма.
            travel_time: Индексы времени пробега (N_sources, N_receivers).
            region: Сетка источников для формирования 2D срезов.

        Returns:
            CoherenceCube формы (amount_y, amount_x, N_time).
        """
        amount_sources = travel_time.data.shape[0]
        amount_receivers = travel_time.data.shape[1]
        amount_times = traces.data.shape[1]

        cube = np.zeros((amount_sources, amount_times))

        for s_idx in range(amount_sources):
            for r_idx in range(amount_receivers):
                indexInTrace = travel_time.data[s_idx, r_idx]
                for k in range(0, amount_times - indexInTrace):
                    cube[s_idx, k] += traces.data[r_idx, indexInTrace]
                    indexInTrace += 1

        cube = cube.reshape((region.amount_y, region.amount_x, -1))

        return CoherenceCube(cube, traces.t0, traces.dt)

    @staticmethod
    def create_cube_with_tm(traces: Traces,
                            travel_time: TravelTime,
                            receivers: ReceiversCoords,
                            region: Region,
                            tensor: Tensor
                            ) -> CoherenceCube:
        """
        Строит куб когерентности с учётом тензора моментов источника.

        Args:
            traces: Сейсмограмма.
            travel_time: Время пробега.
            receivers: Координаты приёмников.
            region: Сетка источников.
            tensor: Тензор моментов (6 компонент).

        Returns:
            CoherenceCube с амплитудно-взвешенным суммированием.
        """
        amount_receivers = receivers.data.shape[0]
        amount_sources = region.list_of_source.shape[0]

        rec_coords_npy = np.hstack((receivers.data, np.zeros((amount_receivers, 1))), dtype=np.float32)
        sou_coords_npy = np.hstack((region.list_of_source, np.zeros((amount_sources, 1))), dtype=np.float32)

        amplitudes = np.zeros((amount_sources, amount_receivers), dtype=np.float32)

        for s_idx, s in enumerate(sou_coords_npy):
            for r_idx, r in enumerate(rec_coords_npy):
                displ = r - s
                if np.linalg.norm(displ) > 1e-6:
                    displ /= np.linalg.norm(displ)
                green_tensor = np.array([displ[0] ** 2,
                                         displ[1] ** 2,
                                         displ[2] ** 2,
                                         2 * displ[1] * displ[2],
                                         2 * displ[0] * displ[2],
                                         2 * displ[0] * displ[1]], dtype=np.float32)
                amplitudes[s_idx, r_idx] = np.dot(green_tensor, tensor.data)

        amount_times = traces.data.shape[1]

        cube = np.zeros((amount_sources, amount_times))

        for s_idx in range(amount_sources):
            for r_idx in range(amount_receivers):
                indexInTrace = travel_time.data[s_idx, r_idx]
                for k in range(0, amount_times - indexInTrace):
                    cube[s_idx, k] += traces.data[r_idx, indexInTrace]
                    indexInTrace += 1
                cube[s_idx, :] *= amplitudes[s_idx, r_idx]

        cube = cube.reshape((region.amount_y, region.amount_x, -1))

        return CoherenceCube(cube, traces.t0, traces.dt)
