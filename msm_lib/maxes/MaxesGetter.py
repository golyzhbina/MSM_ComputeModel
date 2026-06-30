from scipy.spatial import KDTree
import numpy as np
from msm_lib.detect_function.DetectFunc import DetectFunction
from msm_lib.cube.CoherenceCube import CoherenceCube
from msm_lib.region.Region import Region
from .Maxes import Maxes


class MaxesGetter:
    """Поиск локальных максимумов куба   когерентности."""

    @staticmethod
    def get_maxes(df: DetectFunction, ccube: CoherenceCube, region: Region) -> np.ndarray:
        """
        Находит максимум когерентности на каждом временном срезе куба.

        Для каждого момента времени определяет положение источника
        с наибольшей когерентностью и сохраняет координаты в индексах
        и физических единицах.

        Args:
            df: Функция детектирования.
            ccube: Куб когерентности.
            region: Сетка источников для пересчёта индексов в метры.

        Returns:
            Maxes с индексными и физическими координатами пиков.
        """
        cube = np.abs(ccube.data)
        inds = []
        for t in range(cube.shape[2]):
            m = np.array(np.unravel_index(np.argmax(cube[:, :, t]), cube.shape[:2]))
            m = np.hstack([m, t, df.data[t]])
            inds.append(m)

        conv_ids = MaxesGetter.conv_maxes_in_sm(
            inds,
            ccube.t0,
            ccube.dt,
            region.start_x,
            region.start_y,
            region.step,
            region.step
        )
        return Maxes(np.array(inds, dtype=np.float32), np.array(conv_ids, dtype=np.float32))

    @staticmethod
    def conv_maxes_in_sm(maxes: list, t0, dt, x0, y0, dx, dy):
        """
        Переводит индексы максимумов в физические координаты и время.

        Args:
            maxes: Список максимумов [iy, ix, it, amplitude].
            t0: Начальное время, мс.
            dt: Шаг по времени, мс.
            x0: Начало сетки по X, м.
            y0: Начало сетки по Y, м.
            dx: Шаг сетки по X, м.
            dy: Шаг сетки по Y, м.

        Returns:
            Список [Y, X, время_мс, амплитуда] для каждого максимума.
        """
        pair_maxes = []
        for m in maxes:
            pair_maxes.append([m[0] * dy + y0, m[1] * dx + x0, m[2] * dt + t0, m[3]])
        return pair_maxes
