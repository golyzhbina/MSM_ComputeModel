from scipy.spatial import KDTree
import numpy as np
from .Maxes import Maxes


class MaxesProcessor:
    """Фильтрация и дедупликация найденных максимумов."""

    @staticmethod
    def get_filtered_maxes(
            cmaxes: Maxes,
            radius: np.float32,
            threshold_up: np.float32 = None,
            threshold_down: np.float32 = None,
            kernel_size: int = 0) -> Maxes:
        """
        Отбирает значимые максимумы по критерию временной плотности.        

        Args:
            cmaxes: Все найденные максимумы.
            radius: Минимальное расстояние по времени между событиями, мс.
            threshold_up: Верхний порог амплитуды (включительно).
            threshold_down: Нижний порог амплитуды (включительно).
            kernel_size: Сдвиг времени для conv_data принятых максимумов.

        Returns:
            Maxes с отфильтрованным набором событий.
        """
        maxes = cmaxes.data
        maxes = [(i, m) for i, m in enumerate(maxes)]

        if not (threshold_down is None):
            maxes = sorted(list(filter(lambda t: threshold_down <= abs(t[1][-1]), maxes)), key=lambda x: abs(x[1][-1]), reverse=True)
        if not (threshold_up is None):
            maxes = sorted(list(filter(lambda t: abs(t[1][-1]) <= threshold_up, maxes)), key=lambda x: abs(x[1][-1]), reverse=True)

        if len(maxes) == 0:
            return Maxes(np.array([], dtype=np.float32), np.array([], dtype=np.float32))

        filtered_maxes = [maxes[0][1]]
        conv_filtered_maxes = [cmaxes.conv_data[maxes[0][0]]]

        tree = KDTree(np.array(filtered_maxes)[:, 2:])
        for m in maxes:
            neighbour = tree.query(m[1][2:])
            if (neighbour[0] > radius):
                filtered_maxes.append(m[1])
                conv_m = cmaxes.conv_data[m[0]]
                conv_m[2] += kernel_size
                conv_filtered_maxes.append(cmaxes.conv_data[m[0]])
                tree = KDTree(np.array(filtered_maxes)[:, 2:])

        return Maxes(np.array(filtered_maxes, dtype=np.float32), np.array(conv_filtered_maxes, dtype=np.float32))
