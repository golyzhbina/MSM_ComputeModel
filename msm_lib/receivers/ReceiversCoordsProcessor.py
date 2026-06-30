import numpy as np
from .ReceiversCoords import ReceiversCoords
from msm_lib.region.Region import Region

distance = lambda x1, y1, x2, y2: np.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


class ReceiversCoordsProcessor:
    """
    Преобразование координат приёмников относительно сетки источников.

    Используется для привязки приёмников к расчётной сетке MSM
    при вычислении времени пробега.
    """

    @staticmethod
    def __get_coords_as_indexes(ccoords: ReceiversCoords, source: tuple, step: int) -> ReceiversCoords:
        """
        Вычисляет индексы приёмников как расстояние до источника, делённое на шаг сетки.

        Args:
            ccoords: Координаты всех приёмников.
            source: Координаты (X, Y) точки источника на сетке.
            step: Шаг сетки источников, м.

        Returns:
            Массив пар (индекс_в_сетке, индекс_приёмника).
        """
        coords = ccoords.data
        indexes = [(int(distance(coords[i][0], coords[i][1], source[0], source[1]) / step), i) for i in range(coords.shape[0])]
        return np.array(indexes)

    @staticmethod
    def get_coords_on_net(coords: ReceiversCoords, region: Region) -> ReceiversCoords:
        """
        Для каждого узла сетки источников вычисляет индексы приёмников.

        Результат используется при извлечении времени пробега из решения
        уравнения Эйконала для всех гипотетических положений события.

        Args:
            coords: Координаты приёмников.
            region: Сетка гипотетических источников (событий).

        Returns:
            ReceiversCoords с данными формы (N_sources, N_receivers, 2),
            где каждая строка — пары (индекс_в_поле_Эйконала, индекс_трассы).
        """
        source_coords = region.list_of_source
        coords_on_net = list()
        for source in source_coords:
            coords_on_net.append(ReceiversCoordsProcessor.__get_coords_as_indexes(coords, source, region.step))

        return ReceiversCoords(np.array(coords_on_net))
