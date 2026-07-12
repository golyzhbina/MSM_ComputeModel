"""
Генерация синтетических данных для MSM_ComputeModel:
  - сейсмограмма: 1000 приёмников × 1000 отсчётов
  - координаты приёмников
  - синтетическая одномерная скоростная модель (generate_velocity_log)
"""

from pathlib import Path

import numpy as np
import segyio

from msm_lib.receivers.ReceiversCoords import ReceiversCoords
from msm_lib.traces.Traces import Traces
from msm_lib.velocity_model.VelData import VelData
from msm_lib.utils import dump_obj

N_RECEIVERS = 225
N_SAMPLES = 180
DT_MS = 2
T0_MS = 0

RECEIVER_SPACING_M = 30.0
RECEIVER_GRID_SIZE = 15
SOURCE_XY = (210.0, 210.0)
SOURCE_DEPTH_M = -450.0

REGION_NET_COORDS = [-100, -100, 500, 500]
REGION_STEP = 10

OUTPUT_DIR = Path("testing/synthetic_data")


def generate_velocity_log(
    max_depth_m: float = 2227.0,
    depth_step_m: float = 10.0,
    start_depth_m: float = 8.0,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray]:

    rng = np.random.default_rng(seed)

    depth_abs = np.arange(start_depth_m, max_depth_m, depth_step_m, dtype=np.float64)
    depth_abs = np.append(depth_abs, max_depth_m)
    depths = -depth_abs

    # Опорные точки фонового тренда (глубина м, скорость м/с) — по усреднённому профилю.
    trend_depths = np.array(
        [0, 100, 200, 400, 600, 800, 1000, 1200, 1400, 1600, 1800, 2000, 2200, max_depth_m],
        dtype=np.float64,
    )
    trend_vels = np.array(
        [2358, 2700, 3600, 4400, 5200, 5600, 5600, 5700, 5800, 5400, 5900, 5900, 5800, 4700],
        dtype=np.float64,
    )
    background = np.interp(depth_abs, trend_depths, trend_vels)

    velocities = background.copy()
    for i in range(1, len(depth_abs)):
        velocities[i] = velocities[i - 1] + rng.normal(0.0, 18.0)
        velocities[i] += 0.15 * (background[i] - velocities[i])
        if rng.random() < 0.04:
            velocities[i] += rng.normal(0.0, 350.0)

    n_spikes = int(rng.integers(5, 11))
    spike_indices = rng.choice(len(depth_abs) - 1, size=n_spikes, replace=False)
    for idx in spike_indices:
        velocities[idx] += rng.choice([-1.0, 1.0]) * rng.uniform(600.0, 2200.0)

    velocities[-1] = rng.uniform(8800.0, 9500.0)
    if len(velocities) > 1:
        velocities[-2] = rng.uniform(4500.0, 5200.0)

    velocities = np.clip(velocities, 2215.0, 9500.0)
    return depths, velocities.astype(np.float64)


def generate_layered_velocity_model(max_depth_m: float = 2227.0) -> VelData:
    layer_depths = np.array(
        [0, -80, -200, -400, -700, -1100, -1600, -2000, -max_depth_m],
        dtype=np.float64,
    )
    layer_vels = np.array(
        [2000, 2400, 2800, 3200, 3800, 4500, 5200, 5600, 5800],
        dtype=np.float64,
    )
    return VelData(layer_depths, layer_vels)


def generate_velocity_model(
    max_depth_m: float = 2227.0,
    depth_step_m: float = 10.0,
    seed: int = 42,
    layered: bool = True,
) -> VelData:
    if layered:
        return generate_layered_velocity_model(max_depth_m)
    depths, velocities = generate_velocity_log(
        max_depth_m=max_depth_m,
        depth_step_m=depth_step_m,
        seed=seed,
    )
    depths = np.concatenate(([0.0], depths))
    velocities = np.concatenate(([velocities[0]], velocities))
    return VelData(depths, velocities)


def generate_receiver_coords(
    n_receivers: int = N_RECEIVERS,
    spacing_m: float = RECEIVER_SPACING_M,
    grid_size: int = RECEIVER_GRID_SIZE,
) -> ReceiversCoords:
    xs = np.arange(grid_size, dtype=np.float64) * spacing_m
    ys = np.arange(grid_size, dtype=np.float64) * spacing_m
    grid_x, grid_y = np.meshgrid(xs, ys)
    coords = np.column_stack((grid_x.ravel(), grid_y.ravel()))
    return ReceiversCoords(coords[:n_receivers])


def _ricker_wavelet(n_samples: int, peak_freq_hz: float, dt_s: float, peak_sample: int) -> np.ndarray:
    t = (np.arange(n_samples) - peak_sample) * dt_s
    a = (np.pi * peak_freq_hz * t) ** 2
    return (1 - 2 * a) * np.exp(-a)


def _upward_travel_time_s(source_depth_m: float, depths: np.ndarray, velocities: np.ndarray) -> float:
    source_z = -source_depth_m
    depth_abs = -depths
    t_vertical_s = 0.0
    for i in range(len(depths)):
        z_top = depth_abs[i - 1] if i > 0 else 0.0
        z_bot = depth_abs[i]
        if source_z <= z_top:
            break
        dz = min(z_bot, source_z) - z_top
        if dz > 0:
            t_vertical_s += dz / velocities[i]
    return t_vertical_s


def _layered_travel_time_ms(
    offset_m: float,
    depths: np.ndarray,
    velocities: np.ndarray,
    source_depth_m: float = SOURCE_DEPTH_M,
) -> float:
    t_vertical_s = _upward_travel_time_s(source_depth_m, depths, velocities)
    source_z = -source_depth_m
    depth_abs = -depths
    v_at_source = float(np.interp(source_z, depth_abs, velocities))
    t_total_s = np.sqrt((offset_m / v_at_source) ** 2 + t_vertical_s ** 2)
    return t_total_s * 1000.0


def generate_traces(
    receivers: ReceiversCoords,
    velocity_model: VelData,
    n_samples: int = N_SAMPLES,
    dt_ms: int = DT_MS,
    t0_ms: int = T0_MS,
    source_xy: tuple[float, float] = SOURCE_XY,
    source_depth_m: float = SOURCE_DEPTH_M,
) -> Traces:
    coords = receivers.data
    sx, sy = source_xy
    offsets = np.hypot(coords[:, 0] - sx, coords[:, 1] - sy)

    dt_s = dt_ms / 1000.0
    peak_freq_hz = 25.0
    noise_level = 0.05

    data = np.zeros((coords.shape[0], n_samples), dtype=np.float32)
    rng = np.random.default_rng(42)

    for i, offset in enumerate(offsets):
        arrival_ms = _layered_travel_time_ms(
            offset, velocity_model.m_depths, velocity_model.m_vel, source_depth_m
        )
        peak_sample = int(round((arrival_ms - t0_ms) / dt_ms))
        if 0 <= peak_sample < n_samples:
            wavelet = _ricker_wavelet(n_samples, peak_freq_hz, dt_s, peak_sample)
            data[i] = wavelet.astype(np.float32)

    data += noise_level * rng.standard_normal(data.shape).astype(np.float32)
    return Traces(data, t0_ms, dt_ms)


def save_numpy_arrays(
    receivers: ReceiversCoords,
    velocity_model: VelData,
    output_dir: Path,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    np.save(output_dir / "receivers_coords.npy", receivers.data)
    np.save(
        output_dir / "velocity_model.npy",
        np.column_stack((velocity_model.m_depths, velocity_model.m_vel)),
    )


def save_segy(traces: Traces, path: Path) -> None:
    n_traces, n_samples = traces.data.shape
    spec = segyio.spec()
    spec.format = 5
    spec.samples = list(range(n_samples))
    spec.tracecount = n_traces

    with segyio.create(str(path), spec) as f:
        f.bin[segyio.BinField.Interval] = traces.dt
        f.bin[segyio.BinField.Samples] = n_samples
        for i in range(n_traces):
            f.header[i][segyio.TraceField.DelayRecordingTime] = traces.t0
            f.trace[i] = traces.data[i]


def main() -> None:
    receivers = generate_receiver_coords()
    velocity_model = generate_velocity_model()
    traces = generate_traces(receivers, velocity_model)

    save_numpy_arrays(receivers, velocity_model, OUTPUT_DIR)
    save_segy(traces, OUTPUT_DIR / "traces.sgy")

    print(f"Сгенерировано {N_RECEIVERS} приёмников, {N_SAMPLES} отсчётов на трассу")
    print(f"Координаты: {receivers.data.shape}, скоростная модель: {velocity_model.m_depths.shape[0]} слоёв")
    print(f"Сейсмограмма: {traces.data.shape}, dt={traces.dt} мс, t0={traces.t0} мс")
    print(f"Файлы сохранены в {OUTPUT_DIR.resolve()}/")


if __name__ == "__main__":
    main()
