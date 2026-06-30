import numpy as np
from .DetectFunc import DetectFunction
from msm_lib.cube.CoherenceCube import CoherenceCube


class DetectFunctionGetter:
    """Вычисление функции детектирования из куба когерентности."""

    @staticmethod
    def get_detect_function(ccube: CoherenceCube) -> DetectFunction:
        """
        Строит функцию детектирования как пространственный максимум куба.

        Для каждого момента времени выбирает максимальную по модулю
        амплитуду среди всех положений источника на сетке.

        Args:
            ccube: Куб когерентности.

        Returns:
            DetectFunction с амплитудами и временной осью.
        """
        cube_data = ccube.data.copy()
        cube_data = cube_data.reshape((-1, ccube.data.shape[2]))
        maxes_idx = np.argmax(np.abs(cube_data), axis=0)
        df = cube_data[maxes_idx, np.arange(cube_data.shape[1])]
        t = (np.arange(0, df.shape[-1])) * ccube.dt + ccube.t0
        return DetectFunction(df, t)
