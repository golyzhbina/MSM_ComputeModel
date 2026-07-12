import os
import json
from pathlib import Path

RUN_NUM = int(os.getenv("RUN_NUM"))
HOME = os.getenv("EC_HOME")

map_vars_file_path = f"{HOME}/map_vars_file/{RUN_NUM}.json"

def load_var_and_data(data_path):
    with open(data_path, "r") as input_data:
        data = json.load(input_data)
        return data["value"]
    
def dump_var_and_data(path, value):
    with open(path, "w") as f:
        json.dump({"value": value}, f)

map_vars_path = load_var_and_data(map_vars_file_path)

map_vars = {}
with open(map_vars_path) as f:
    map_vars = json.load(f)

def get_var_path(map_name):
    global map_vars
    return  f"{HOME}/{map_vars.get(map_name, map_name)}/{RUN_NUM}.json"

def get_obj_path(map_name):
    global map_vars
    return  f"{HOME}/{map_vars.get(map_name, map_name)}/{map_name}.json"


from msm_lib import load_obj, dump_obj
from msm_lib.cube.CoherenceCubeGetter import CoherenceCubeGetter
from msm_lib.cube.Tensor import Tensor
import numpy as np

traces_path = load_var_and_data(get_var_path("get_cube_with_tensor__traces"))
travel_time_path = load_var_and_data(get_var_path("get_cube_with_tensor__travel_time"))
receivers_path = load_var_and_data(get_var_path("get_cube_with_tensor__receivers"))
region_path = load_var_and_data(get_var_path("get_cube_with_tensor__region"))
tensor_list = load_var_and_data(get_var_path("get_cube_with_tensor__tensor"))
out_obj_path = get_obj_path("get_cube_with_tensor__out")
out_var_path = get_var_path("get_cube_with_tensor__out")

traces = load_obj(traces_path)
receivers = load_obj(receivers_path)
region = load_obj(region_path)
travel_time = load_obj(travel_time_path)
tensor = Tensor(np.array(tensor_list, dtype=np.float32))

cube = CoherenceCubeGetter.create_cube_with_tm(
    traces,
    travel_time,
    receivers,
    region,
    tensor,
)

dump_obj(cube, Path(out_obj_path))
dump_var_and_data(out_var_path, out_obj_path)
