# engine/config.py  -- loads and checks a domain pack. Nothing domain-specific in here.
# Imports: os (or pathlib), yaml
from json import tool
import os
import yaml
import re
import csv
import pathlib


REQUIRED_SECTIONS = ["business", "intents", "slots", "flows", "data"]
KNOWN_TOOLS = ["query_table", "book_slot", "cancel_booking", "lookup_faq"]


def load_pack(pack_dir):
    fpath = os.path.join(pack_dir, "domain.yaml") # build the path to <pack_dir>/domain.yaml
    if not os.path.exists(fpath): # if the file does not exist, raise an error that names the path
        raise FileNotFoundError(f"Pack file not found: {fpath}") 
    with open(fpath, "r") as f: # open it and parse with yaml.safe_load (never yaml.load)
        cfg = yaml.safe_load(f) # call check_pack() on the result
    cfg["pack_dir"] = pack_dir # store the pack folder path inside the dict (e.g. cfg["pack_dir"]) so other modules can find data.csv relative to it
    check_pack(cfg) 
    return cfg # return the cfg dict



def check_pack(cfg):
    problems = check_sections(cfg) # collect problems in a list instead of stopping at the first one

    if not problems:  # call the small checks below, extend the list with what each returns                     # only safe if all sections exist
        pass
        problems.extend(check_flows(cfg))
        problems.extend(check_templates(cfg))
        problems.extend(check_data(cfg))

    if problems:
        raise ValueError("Problems in domain pack:\n" + "\n".join(problems))
   
            


def check_sections(cfg):
    problems = [] 
    for name in REQUIRED_SECTIONS: 
        if name not in cfg:  
            problems.append(f"missing section: {name}")
        return problems 


def check_flows(cfg):
    problems = []
    for flow_name, flow in cfg["flows"].items():
        # rule 1 : the flow name must match an intent name
        if flow_name not in cfg["intents"]:
            problems.append(f"flow {flow_name} has no matching intent")

        # rule 2 : every slot it uses must exist
        used_slots = flow.get("required_slots", []) + flow.get("optional_slots", [])
        for slot_name in used_slots:
            if slot_name not in cfg["slots"]:
                problems.append(f"flow {flow_name} uses undefined slot: {slot_name}")

        # rule 3 : it must have a known tool
        tool_name = flow.get("tool")
        if tool not in KNOWN_TOOLS:
            problems.append(f"flow {flow_name} uses unknown tool: {tool_name}")

    return problems


# ---------------------------------------------------------------
# def check_templates(cfg):
# ---------------------------------------------------------------
#   - for each reply/confirm template in the flows, find the {placeholders}
#     (hint: re.findall)
#   - allowed placeholders = slot names + "results" + "answer"
#   - report any placeholder that is not allowed (typo catcher)
#   - return a list of messages


# ---------------------------------------------------------------
# def check_data(cfg):
# ---------------------------------------------------------------
#   - does the csv at cfg["data"]["csv_path"] exist?
#   - open just the header row; does every column named in data.columns exist in it?
#   - every slot of type "list" has from_column: is that a real column?
#   - return a list of messages


# ---------------------------------------------------------------
# def intent_examples(cfg):
# ---------------------------------------------------------------
#   - turn cfg["intents"] into two parallel lists: sentences and labels
#     (this is what nlu.py will train on, so keep the output simple)
#   - return (texts, labels)


# ---------------------------------------------------------------
# if __name__ == "__main__":
# ---------------------------------------------------------------
#   - quick self-test: load packs/booking, print the intent names and the number
#     of examples per intent
#   - then deliberately break a copy of the YAML (misspell a slot name) and
#     confirm the error message points at it