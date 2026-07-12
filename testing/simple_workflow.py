from msm_lib.receivers.ReceiversCoordsReader import ReceiversCoordsReader
from msm_lib.receivers.ReceiversCoordsProcessor import ReceiversCoordsProcessor

from msm_lib.traces.TracesReader import TracesReader
from msm_lib.traces.TracesFilter import TracesFilter

from msm_lib.velocity_model.VelDataReader import VelDataReader
from msm_lib.velocity_model.VelocityModelGetter import VelocityModelGetter

from msm_lib.region.RegionGetter import RegionGetter

from msm_lib.travel_time.EikonalSolveGetter import EikonalSolveGetter
from msm_lib.travel_time.TravelTimeGetter import TravelTimeGetter

from msm_lib.cube.CoherenceCubeGetter import CoherenceCubeGetter
from msm_lib.cube.Tensor import Tensor
from msm_lib.detect_function.DetectFunctionGetter import DetectFunctionGetter
from msm_lib.maxes.MaxesGetter import MaxesGetter
from msm_lib.maxes.MaxesProcessor import MaxesProcessor
from msm_lib.interpretation.Interpretator import Interpretator

from generate_synthetic_data import REGION_NET_COORDS, REGION_STEP, SOURCE_DEPTH_M, DT_MS, N_SAMPLES
STEP_BY_DEPTH = 10

from pathlib import Path

import time
DATA_DIR = Path("testing/synthetic_data")

t1 = time.time()
receivers = ReceiversCoordsReader.read_coords(DATA_DIR / "receivers_coords.npy")
t2 = time.time()
print("Read receivers:", t2 - t1, "s.")

t1 = time.time()
region = RegionGetter.get_region(REGION_NET_COORDS, REGION_STEP)
t2 = time.time()
print("Create region:", t2 - t1, "s.")

t1 = time.time()
receivers_on_net = ReceiversCoordsProcessor.get_coords_on_net(receivers, region)
t2 = time.time()
print("Get receivers indexes:", t2 - t1, "s.")

t1 = time.time()
veldata = VelDataReader.read_velocities_with_depths(DATA_DIR / "velocity_model.npy")
t2 = time.time()
print("Read velocities:", t2 - t1, "s.")

t1 = time.time()
velocity_model = VelocityModelGetter.get_model(veldata, receivers, region, STEP_BY_DEPTH)
t2 = time.time()
print("Create velocity model:", t2 - t1, "s.")

t1 = time.time()
eikonal_solve = EikonalSolveGetter.get_eikonal_solve(velocity_model, SOURCE_DEPTH_M)
t2 = time.time()
print("Get eikonal solve:", t2 - t1, "s.")

t1 = time.time()
travel_time = TravelTimeGetter.get_times_as_inds_with_vel_model(eikonal_solve, receivers_on_net, DT_MS)
t2 = time.time()
print("Get travel time:", t2 - t1, "s.")


t1 = time.time()
traces = TracesReader.read_traces(DATA_DIR / "traces.sgy")
traces = TracesFilter.freq_filter_traces(traces)
t2 = time.time()
print("Read and filter traces:", t2 - t1, "s.")

t1 = time.time()
cube = CoherenceCubeGetter.create_cube(traces, travel_time, region)
t2 = time.time()
print("Create cube with tensor:", t2 - t1, "s.")

t1 = time.time()
detect_function = DetectFunctionGetter.get_detect_function(cube)
t2 = time.time()
print("Get detect function:", t2 - t1, "s.")

t1 = time.time()
Interpretator.draw_detect_function(detect_function, DATA_DIR, 60, 110)
t2 = time.time()
print("Draw detect function:", t2 - t1, "s.")

t1 = time.time()
maxes = MaxesGetter.get_maxes(detect_function, cube, region)
t2 = time.time()
print("Get maxes:", t2 - t1, "s.")

t1 = time.time()
maxes = MaxesProcessor.get_filtered_maxes(maxes, 30, threshold_down=60, threshold_up=110)
t2 = time.time()
print("Filtered maxes:", t2 - t1, "s.")

t1 = time.time()
Interpretator.draw_maxes_at_detect_function(maxes, detect_function, DATA_DIR)
t2 = time.time()
print("Draw maxes at detect function:", t2 - t1, "s.")

t1 = time.time()
Interpretator.draw_tt_at_traces(maxes, traces, travel_time, region.amount_x, N_SAMPLES // 2, DATA_DIR, vmin=-0.5, vmax=0.5)
t2 = time.time()
print("Draw tt at traces:", t2 - t1, "s.")

t1 = time.time()
Interpretator.draw_slices(maxes, cube, region, receivers, DATA_DIR)
t2 = time.time()
print("Draw slices:", t2 - t1, "s.")