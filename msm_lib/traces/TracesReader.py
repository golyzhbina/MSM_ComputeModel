import segyio
import numpy as np
from .Traces import Traces


class TracesReader:
    """Чтение сейсмограмм из формата SEG-Y."""

    EPSILON = 1e-6

    @staticmethod
    def read_traces(filename: str, normalize: bool = False) -> Traces:
        """
        Загружает сейсмограмму из SEG-Y файла.

        Args:
            filename: Путь к .sgy-файлу.
            normalize: Если True, нормализует амплитуды по максимальному значению.

        Returns:
            Объект Traces с данными и параметрами дискретизации.
        """
        with segyio.open(filename, "r", strict=False, ignore_geometry=True) as segyfile:
            data = segyfile.trace.raw[:].astype(np.float32)

            sample_interval = segyfile.bin[segyio.BinField.Interval]
            delay = segyfile.header[0][segyio.TraceField.DelayRecordingTime]

        if normalize:
            denominator = np.max(np.abs(data))

            if denominator < TracesReader.EPSILON:
                denominator = 1

            for i in range(data.shape[0]):
                data[i] /= denominator

        return Traces(data, delay, sample_interval, normalize)
