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
    return  f"{HOME}/{map_vars.get(map_name, map_name)}/{map_name}.png"


from msm_lib import load_obj, dump_obj
from msm_lib.interpretation.Interpretator import Interpretator

df_path = load_var_and_data(get_var_path("plot_detect_function__detect_function"))
thresh_hold_up = load_var_and_data(get_var_path("plot_detect_function__threshold_value_up"))
thresh_hold_down = load_var_and_data(get_var_path("plot_detect_function__threshold_value_down"))
out_obj_path = get_obj_path("plot_detect_function__out")
out_var_path = get_var_path("plot_detect_function__out")

df = load_obj(df_path)
out_dir = Path(out_obj_path).parent
out_dir.mkdir(parents=True, exist_ok=True)
Interpretator.draw_detect_function(df, out_dir, thresh_hold_up, thresh_hold_down)

dump_var_and_data(out_var_path, str(out_dir / "detect_function.png"))

