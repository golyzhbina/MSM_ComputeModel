from .Region import Region
import numpy as np
from typing import List


class RegionGetter:
    """Создание сетки гипотетических источников для MSM-локализации."""

    @staticmethod
    def get_region(net_coords: List[int], step: int) -> Region:
        """
        Строит равномерную прямоугольную сетку источников.

        Args:
            net_coords: Границы [start_x, start_y, end_x, end_y], м.
            step: Шаг между узлами сетки, м.

        Returns:
            Region с перечнем координат всех узлов.
        """
        start_x, start_y, end_x, end_y = net_coords
        amount_x = int((end_x - start_x) / step)
        amount_y = int((end_y - start_y) / step)
        return Region(start_x,
                      start_y,
                      amount_x,
                      amount_y,
                      step,
                      np.array([(x * step + start_x, y * step + start_y) for y in range(amount_y) for x in
                                range(amount_x)]))
