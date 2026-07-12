import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

from msm_lib.cube.CoherenceCube import CoherenceCube
from msm_lib.maxes.Maxes import Maxes
from msm_lib.detect_function.DetectFunc import DetectFunction
from msm_lib.traces.Traces import Traces
from msm_lib.travel_time.TravelTime import TravelTime
from msm_lib.receivers.ReceiversCoords import ReceiversCoords
from msm_lib.region.Region import Region
from msm_lib.static_corrections import StaticCorrections, StaticCorrectionsProcessor

import math
from typing import List
import seaborn as sns

class Interpretator:
    """Визуализация результатов обработки данных микросейсмического мониторинга."""

    @staticmethod
    def draw_detect_function(detect_function: DetectFunction,
                             out_path: Path,
                             threshold_value_up: float = None,
                             threshold_value_down: float = None) -> None:
        """
        Строит график функции детектиции и её модуля.

        Сохраняет PNG с двумя подграфиками: исходная амплитуда
        и модуль амплитуды во времени.

        Args:
            detect_function: Функция детектирования.
            out_path: Каталог для сохранения detect_function.png.
            threshold_value: Опциональная горизонтальная линия порога.
        """
    
        fig = plt.figure(figsize=(20, 10))

        plt.subplot(2, 1, 1)
        plt.title("График функции детекции", fontsize=16)
        plt.plot(detect_function.t, detect_function.data, linestyle='-', marker='o')
        if not (threshold_value_up is None):
            plt.axhline(y=threshold_value_up, linewidth=1, color='r', ls ='--')
            plt.axhline(y=-threshold_value_up, linewidth=1, color='r', ls ='--')
        if not (threshold_value_down is None):
            plt.axhline(y=threshold_value_down, linewidth=1, color='r', ls ='--')
            plt.axhline(y=-threshold_value_down, linewidth=1, color='r', ls ='--')
        plt.xlabel("Время (с)", fontsize=14)
        plt.ylabel("Амплитуда", fontsize=14)

        plt.subplot(2, 1, 2)
        plt.plot(detect_function.t, np.abs(detect_function.data), linestyle='-', marker='o')
        if not (threshold_value_up is None):
            plt.axhline(y=threshold_value_up, linewidth=1, color='r', ls ='--')
        if not (threshold_value_down is None):
            plt.axhline(y=threshold_value_down, linewidth=1, color='r', ls ='--')
        plt.title("График модуля функции детекции", fontsize=16)
        plt.xlabel("Время (с)", fontsize=14)
        plt.ylabel("Амплитуда", fontsize=14)

        plt.savefig(out_path / "detect_function.png")
        plt.close(fig)

    @staticmethod
    def draw_maxes_at_detect_function(cmaxes: Maxes,
                                      detect_function: DetectFunction,
                                      out_path: Path) -> None:
        """
        Отмечает каждый найденный максимум на графике функции детектирования.

        Для каждого события сохраняет отдельный PNG с координатами
        и значением когерентности в заголовке.

        Args:
            cmaxes: Отфильтрованные максимумы.
            detect_function: Функция детектирования.
            out_path: Каталог для файлов max{i}_at_detect_function.png.
        """
        maxes = cmaxes.conv_data
        for i  in range(maxes.shape[0]):
            fig = plt.figure(figsize=(20, 10))
            plt.plot(detect_function.t, detect_function.data, linestyle='-', marker='o')
            plt.plot(maxes[i][2], maxes[i][3], marker="o")
            plt.title(f"""Изображение {i}-го максимума на графике функции детекции. 
                    Кординаты события (x: {maxes[i][1]}, y: {maxes[i][0]}). 
                    Начальный отсчет: {maxes[i][2]}. Значение функции детекции: {round(maxes[i][3], 2)}.""", fontsize=18)
            plt.xlabel("Отсчет", fontsize=18)
            plt.ylabel("Амплитуда", fontsize=18)            
            plt.savefig(out_path / f"max{i}_at_detect_function.png")
            plt.clf()
            plt.close(fig)

    @staticmethod
    def draw_tt_at_traces(cmaxes: Maxes,
                          traces: Traces,
                          ctravel_times: TravelTime,
                          amount_x: int,
                          radius: int,
                          output_path: str,
                          vmin=None,
                          vmax=None):
        """
        Визуализирует годограф суммирования и кинематически выровненную сейсмограмму.

        Для каждого максимума строит три подграфика: исходная сейсмограмма,
        годограф с наложенным временем пробега и график сейсмограммы, сдвинутой на время пробега.

        Args:
            cmaxes: Максимумы когерентности.
            traces: Сейсмограмма.
            ctravel_times: Времена пробега.
            amount_x: Число узлов сетки по оси X (для индексации источника).
            radius: Полуширина временного окна визуализации, отсчёты.
            output_path: Каталог для сохранения графиков max{i}_tt.png.
            vmin: Нижняя граница цветовой шкалы.
            vmax: Верхняя граница цветовой шкалы.
        """
        output_path = Path(output_path)
        maxes = cmaxes.data
        travel_times = ctravel_times.data

        for i, m in enumerate(maxes):
            index = amount_x * int(m[0]) + int(m[1])
            left_border = int(m[2]) - radius
            right_border = int(m[2]) + radius
            padded_trs = traces.data

            if left_border < 0:
                padded_trs = np.hstack((np.zeros((traces.data.shape[0], -left_border)), padded_trs))
                right_border -= left_border
                left_border = 0
                
            if right_border > padded_trs.data.shape[1]:
                padded_trs = np.hstack((padded_trs, np.zeros((traces.data.shape[0], right_border - traces.data.shape[1]))))
                right_border = padded_trs.shape[-1]

            tt = travel_times[index].astype(np.int32)
            tt -= min(tt)

            padded_trs = np.hstack((padded_trs, np.zeros((traces.data.shape[0], max(tt)))))

            shifted_traces = np.zeros((padded_trs.shape[0], right_border - left_border))
            for j in range(padded_trs.shape[0]):
                shifted_traces[j] += padded_trs[j][left_border + tt[j] : right_border + tt[j]]
           
            
            real_left_border = int(m[2]) - radius
            if real_left_border < 0:
                start = np.sign(int(m[2]) - radius) * math.floor(abs(real_left_border) / 100) * 100
            else:
                start = np.sign(int(m[2]) - radius) * math.ceil(abs(real_left_border) / 100) * 100
            shift_start = start - real_left_border
            shift_start = shift_start % 100
            
            real_right_border = int(m[2]) + radius
            if real_right_border < 0:
                end = np.sign(int(m[2]) + radius) * math.ceil(abs(real_right_border) / 100) * 100
            else:
                end = np.sign(int(m[2]) + radius) * math.floor(abs(real_right_border) / 100) * 100
            shift_end = end - real_right_border
        
            fig = plt.figure(figsize=(13, 17))
            ticks =  np.arange(shift_start, right_border + shift_end - left_border, 100)
            labels = (np.arange(start, end, 100) * traces.dt + traces.t0) / 1000.0

            l = min(ticks.shape[0], labels.shape[0])

            ticks = ticks[:l]
            labels = labels[:l]

            plt.subplot(3, 1, 1)
            plt.yticks(ticks=ticks, labels=labels)
            plt.tight_layout()
            plt.title(f"""Изображение {i}-го максимума на графике функции детекции. 
Кординаты события (x: {cmaxes.conv_data[i][1]}, y: {cmaxes.conv_data[i][0]}). 
Начальное время: {cmaxes.conv_data[i][2]}. Начальный отсчет: {m[2]}. 
Значение функции детекции: {round(cmaxes.conv_data[i][3], 2)}.
Оригинальная сейсмограмма""", fontsize=18)    
            plt.imshow(padded_trs.T[left_border:right_border], vmin=vmin, vmax=vmax, cmap="seismic", aspect="auto")
            plt.colorbar()

            plt.subplot(3, 1, 2)
            plt.yticks(ticks=ticks, labels=labels)
            plt.tight_layout()
            plt.title("Годограф суммирования", fontsize=18)
            plt.imshow(padded_trs.T[left_border:right_border], vmin=vmin, vmax=vmax, cmap="seismic", aspect="auto")

            plt.colorbar()
            plt.plot(tt + radius, color="green", linewidth=3)

            plt.subplot(3, 1, 3)
            plt.yticks(ticks=ticks, labels=labels)
            plt.tight_layout()
            plt.title("Сейсмограмма после введения кинематики", fontsize=18)
            plt.imshow(shifted_traces.T, vmin=vmin, vmax=vmax, cmap="seismic", aspect="auto")

            plt.colorbar()
            plt.savefig(output_path / f"max{i}_tt.png")
            plt.close(fig)

    @staticmethod
    def draw_tt_at_traces_with_sc(cmaxes: Maxes,
                                  traces: Traces,
                                  ctravel_times: TravelTime,
                                  stat_corrs: StaticCorrections,
                                  amount_x: int,
                                  radius: int,
                                  output_path: str,
                                  vmin=None,
                                  vmax=None):
        """
        Аналог draw_tt_at_traces с предварительным применением статических поправок к трассам.

        Args:
            cmaxes: Максимумы когерентности.
            traces: Исходная сейсмограмма.
            ctravel_times: Время пробега.
            stat_corrs: Статические поправки по трассам.
            amount_x: Число узлов сетки по оси X.
            radius: Полуширина временного окна, отсчёты.
            output_path: Каталог для выходных PNG.
            vmin: Нижняя граница цветовой шкалы.
            vmax: Верхняя граница цветовой шкалы.
        """
        traces_with_sc = StaticCorrectionsProcessor.apply_stats_to_traces(traces, stat_corrs)
        Interpretator.draw_tt_at_traces(
            cmaxes,
            traces_with_sc, 
            ctravel_times, 
            amount_x, 
            radius, 
            output_path,
            vmin,
            vmax
        )

    @staticmethod
    def _format_large_number(x, pos):
        """
        Форматирует крупные координаты для подписей осей на срезах.

        Args:
            x: Значение координаты.
            pos: Позиция метки на оси (передаётся matplotlib).

        Returns:
            Строковое представление координаты.
        """
        if len(str(int(x))) < 4:
            return f"{int(x)}"
            
        if pos == 0 or pos == 5:
            return f"{int(x)}"
        
        degree = 0
        _x  = x
        while _x % 10 == 0:
            degree += 1
            _x = _x // 10

        return f"{int(x) % 10 ** (degree + 1)}"


    @staticmethod
    def draw_slices(maxes: Maxes,
                    cube: CoherenceCube,
                    region: Region,
                    rec_coords: ReceiversCoords,
                    output_path: Path):
        """
        Строит пространственные срезы куба когерентности в моменты пиков.

        Для каждого максимума сохраняет карту сембланса с отметкой
        положения события. Опционально накладывает координаты приёмников.

        Args:
            maxes: Максимумы когерентности.
            cube: Куб когерентности.
            region: Сетка источников (для extent осей).
            rec_coords: Координаты приёмников или None.
            output_path: Каталог для max{i}_slice.png и max{i}_slice_with_recs.png.
        """
        for i in range(maxes.data.shape[0]):
            m = maxes.data[i]
            conv_m = maxes.conv_data[i]
            fig, ax = plt.subplots(figsize=(10, 10))

            ax.locator_params(axis='x', nbins=6)
            ax.locator_params(axis='y', nbins=6)

            slice = np.abs(cube.data[:, :, int(m[2])])
            extent = [region.list_of_source[0][0],
                      region.list_of_source[-1][0],
                      region.list_of_source[0][1],
                      region.list_of_source[-1][1] ]
            
            mappable = ax.imshow(slice, origin="lower", extent=extent)
            ax.scatter(conv_m[1], conv_m[0], marker='x', color='red')

            ax.ticklabel_format(style='plain')
            ax.xaxis.set_major_formatter(plt.FuncFormatter(Interpretator._format_large_number))
            ax.yaxis.set_major_formatter(plt.FuncFormatter(Interpretator._format_large_number))

            ax.grid(True, color="white")

            plt.title(f"""Сембланс в момент t0={conv_m[2]} с. 
            Параметры максимума: 
            (x: {int(conv_m[1])} м, y: {int(conv_m[0])} м)  f={round(conv_m[3], 2)}.""", fontsize=18)  

            cax = fig.add_axes([ax.get_position().x1+0.01,ax.get_position().y0,0.02,ax.get_position().height])
            plt.colorbar(mappable, cax=cax)
            plt.savefig(output_path / f"max{i}_slice.png")

            if rec_coords is not None:
                ax.scatter(rec_coords.data[:, 0], rec_coords.data[:, 1], marker="^", color='blue', edgecolors='white')
                plt.savefig(output_path / f"max{i}_slice_with_recs.png")
            plt.clf()
            plt.close(fig)

    @staticmethod
    def draw_maxes_at_timeline(maxes_list: List[Maxes], out_path: str):
        """
        Отображает все события на диаграмме «время — амплитуда».

        Объединяет несколько наборов Maxes и строит scatter-график
        с размером и цветом точек по амплитуде.

        Args:
            maxes_list: Список наборов максимумов.
            out_path: Каталог для maxes_at_timeline.png.
        """
        out_path = Path(out_path)
        reduced_maxes = maxes_list[0].conv_data
        for maxes in maxes_list[1:]:
            reduced_maxes = np.concatenate((reduced_maxes, maxes.conv_data))

        plt.figure(figsize=(10, 6))
        fig, ax = plt.subplots()
        ax.set_facecolor("#646464")
        sns.set(style="darkgrid")
        t = reduced_maxes[:, 2]
        ampls = reduced_maxes[:, 3]
        scatter = plt.scatter(t, ampls, s=np.array(ampls), c=ampls, cmap="winter_r", alpha=0.7, linewidth=0.5) 
        plt.colorbar(scatter)
        ax.grid(True, color="#8B8B8B")
        plt.savefig(out_path / "maxes_at_timeline.png")
        
    @staticmethod
    def draw_maxes_at_square(maxes_list: List[Maxes], region: Region, out_path: str):
        """
        Отображает все события на плане (X, Y) в пределах сетки.

        Размер и цвет точек пропорциональны амплитуде когерентности.

        Args:
            maxes_list: Список наборов максимумов.
            region: Сетка источников (для границ осей).
            out_path: Каталог для maxes_at_square.png.
        """
        out_path = Path(out_path)
        reduced_maxes = maxes_list[0].conv_data
        for maxes in maxes_list[1:]:
            reduced_maxes = np.concatenate((reduced_maxes, maxes.conv_data))

        x = reduced_maxes[:, 1]
        y = reduced_maxes[:, 0]
        t = reduced_maxes[:, 3]

        extent = [region.list_of_source[0][0],
                      region.list_of_source[-1][0],
                      region.list_of_source[0][1],
                      region.list_of_source[-1][1] ]
    

        fig, ax = plt.subplots()
        ax.set_facecolor("#646464")
        plt.axis(extent)
        sc = plt.scatter(x, y, s=t, c=t, cmap="winter_r")
        plt.colorbar(sc)
        ax.grid(True, color="#8B8B8B")
        plt.savefig(out_path / "maxes_at_square.png")

    