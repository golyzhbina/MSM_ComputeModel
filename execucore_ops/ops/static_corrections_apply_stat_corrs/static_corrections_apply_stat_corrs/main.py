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
from msm_lib.static_corrections.StaticCorrectionsGetter import StaticCorrectionsGetter
from msm_lib.static_corrections.StaticCorrectionsProcessor import StaticCorrectionsProcessor

tt = load_obj(load_var_and_data(get_var_path("apply_stat_corrs__travel_time")))
stat_cors = load_obj(load_var_and_data(get_var_path("apply_stat_corrs__static_corrections")))

travel_time = StaticCorrectionsProcessor.apply_stats(tt, stat_cors)

out_obj_path = get_obj_path("apply_stat_corrs__out")
out_var_path = get_var_path("apply_stat_corrs__out")
dump_obj(travel_time, Path(out_obj_path))
dump_var_and_data(out_var_path, out_obj_path)