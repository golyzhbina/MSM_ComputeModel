import numpy as np
from scipy import signal

from .Traces import Traces


class TracesFilter:
    """Частотная и амплитудная фильтрация сейсмограмм."""

    @staticmethod
    def __bandpass_filter(data: list, f1: int, f2: int) -> np.ndarray:
        """
        Полосовой фильтр Баттерворта 6-го порядка.

        Args:
            data: Массив трасс.
            f1: Нижняя граница полосы, Гц.
            f2: Верхняя граница полосы, Гц.

        Returns:
            Отфильтрованный массив трасс.
        """
        b, a = signal.butter(6, [f1, f2], 'bp', fs=1000)
        filtered = signal.filtfilt(b, a, data, axis=1)
        return filtered

    @staticmethod
    def __notch_filter(data: list, freq: int) -> np.ndarray:
        """
        Режекторный (notch) фильтр для подавления узкополосной помехи.

        Args:
            data: Массив трасс.
            freq: Частота подавления, Гц.

        Returns:
            Отфильтрованный массив трасс.
        """
        b, a = signal.iirnotch(freq, 30, 1000)
        filtered = signal.filtfilt(b, a, data, axis=1)
        return filtered

    @staticmethod
    def freq_filter_traces(traces: Traces) -> Traces:
        """
        Стандартный частотный фильтр для микросейсмических данных.

        Применяет полосовой фильтр 15–60 Гц и режекторные фильтры
        на 20, 40 и 50 Гц для подавления сетевых помех.

        Args:
            traces: Входная сейсмограмма.

        Returns:
            Тот же объект Traces с отфильтрованными данными (in-place).
        """
        filtered = TracesFilter.__bandpass_filter(traces.data, 15, 60)
        filtered2 = TracesFilter.__notch_filter(filtered, 20)
        filtered3 = TracesFilter.__notch_filter(filtered2, 40)
        filtered4 = TracesFilter.__notch_filter(filtered3, 50)
        traces.data = filtered4
        return traces

    @staticmethod
    def hilb_filter_traces(traces: Traces) -> Traces:
        """
        Вычисляет аналитический сигнал и заменяет амплитуды их модулем.

        Используется для выделения огибающей сигнала.

        Args:
            traces: Входная сейсмограмма.

        Returns:
            Traces с модулем аналитического сигнала.
        """
        traces.data = np.abs(signal.hilbert(traces.data))
        return traces

    @staticmethod
    def abs_filter_traces(traces: Traces) -> Traces:
        """
        Заменяет амплитуды их абсолютными значениями.

        Args:
            traces: Входная сейсмограмма.

        Returns:
            Traces с неотрицательными амплитудами.
        """
        traces.data = np.abs(traces.data)
        return traces

    @staticmethod
    def window_filter_traces(traces: Traces, 
                             amount_patches: int, 
                             patch_size: int, 
                             window_max_value: float,
                             time_window_size: int):

        
        def moving_average(a, n):
            ret = np.cumsum(a**2, dtype=float)
            ret[n:] = ret[n:] - ret[:-n]
            for i in range(1, n):
                ret[i] /= i
            ret[n:] /= n 
            return ret

        data = traces.data
        data = data.reshape((amount_patches, patch_size, -1))

        s = np.zeros([amount_patches, data.shape[2]])
        mov = []
    
        for i in range(0,amount_patches):
            s[i,:] = data[i,:,:].sum(axis=0)
            mov.append(moving_average(np.copy(s[i,:]), time_window_size))
            
        mov = np.stack(mov, axis=0)
    
        ids = np.where(mov >= window_max_value)
        mask = ids[1] < data.shape[2]
        ids = (ids[0][mask], ids[1][mask])
    
        for i in range(ids[0].shape[0]):
            data[ids[0][i], :, ids[1][i]] = np.zeros((patch_size))

        return Traces(data, traces.t0, traces.dt, traces.is_normalized)
    
