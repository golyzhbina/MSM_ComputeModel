import numpy as np
from .CoherenceCube import CoherenceCube


class CumulativeSummationGetter:
    """Скользящее усреднение куба когерентности."""

    @staticmethod
    def get_cumsum_py(cube: CoherenceCube, kernel_size: int, zero_padding: bool = False) -> np.array:
        """
        Применяет скользящее среднее по оси времени к кубу когерентности.

        Args:
            cube: Входной куб когерентности.
            kernel_size: Размер окна усреднения в отсчётах.
            zero_padding: Если True, дополняет начало нулями перед суммированием.

        Returns:
            Новый CoherenceCube со сглаженными значениями.
        """
        old_shape = (cube.data.shape[0], cube.data.shape[1], -1)

        data = np.reshape(cube.data.copy(), (cube.data.shape[0] * cube.data.shape[1], -1))

        if zero_padding:
            data = np.hstack([np.zeros((cube.data.shape[0], kernel_size)), cube.data])

        data = np.cumsum(data, axis=1)

        data = data[:, kernel_size:] - data[:, :-kernel_size]
        for i in range(1, kernel_size):
            data[:, i] /= (i + 1)
        data[:, kernel_size:] /= kernel_size

        data = data.reshape(old_shape)
        return CoherenceCube(data, cube.t0, cube.dt)
