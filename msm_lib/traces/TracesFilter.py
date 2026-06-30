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
