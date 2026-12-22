"""CPU-only trace scorer. Does not import or execute SolarRenderer/H3."""
import argparse
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

CELLS = {("clean", "hold"), ("bad", "hold"), ("clean", "change"), ("bad", "change")}

def timestamp(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("timestamps must be finite numbers")
    return value

def score_case(case):
    """Commands are the separate, predeclared ledger, not inferred from frames."""
    for c in case["commands"]:
        if type(c["required"]) is not bool or not isinstance(c["id"], str) or not c["id"]:
            raise ValueError("command ledger requires nonempty string ids and boolean required flags")
    required = {c["id"]: c for c in case["commands"] if c["required"] is True}
    if len({c["id"] for c in case["commands"]}) != len(case["commands"]):
        raise ValueError("duplicate command id")
    if not required:
        raise ValueError("no required events: cannot score responsiveness")
    first = {}
    for cmd in case["commands"]:
        delta = timestamp(cmd["deadline_ms"]) - timestamp(cmd["arrival_ms"])
        if not 0 <= delta <= timestamp(case["display_budget_ms"]):
            raise ValueError("deadline precedes arrival or exceeds agreed display budget")
    for f in case["frames"]:
        cmd = required.get(f["command_id"])
        if cmd is None:
            continue
        t = f["display_ms"]
        if t is None:                 # ready or decoded is NOT displayed
            continue
        t = timestamp(t)
        if t < cmd["arrival_ms"] or t > cmd["deadline_ms"]:
            continue
        if all(f.get(flag) is True for flag in ("geometry_ok", "appearance_ok", "sharpness_ok")):
            first[f["command_id"]] = min(first.get(f["command_id"], math.inf), t)
    latency = [first[k] - required[k]["arrival_ms"] for k in first]
    return {
        "required": len(required), "hits": len(first),
        "hit_rate": len(first)/len(required),
        "missed": sorted(set(required)-set(first)),
        "latency_ms_success_only": sorted(latency),
        "median_ms_success_only": statistics.median(latency) if latency else None,
    }

def score_experiment(experiment):
    if experiment["kind"] not in ("synthetic_test", "measured_trace"):
        raise ValueError("kind must explicitly distinguish synthetic from measured")
    groups = defaultdict(list)
    for c in experiment["cases"]:
        groups[c["trial_id"]].append(c)
    if not groups:
        raise ValueError("empty experiment")
    result = {}
    for trial, cases in groups.items():
        if len(cases) != 4 or {(c["history"], c["state"]) for c in cases} != CELLS:
            raise ValueError(f"{trial}: incomplete or duplicate 2x2")
        keys = ("model_revision", "seed", "reference_id", "display_budget_ms",
                "denoise_steps", "decoder_id", "scoring_protocol")
        for k in keys:
            if any(c[k] != cases[0][k] for c in cases):
                raise ValueError(f"{trial}: unmatched {k}")
        result[trial] = {f'{c["history"]}/{c["state"]}': score_case(c) for c in cases}
    return {"kind": experiment["kind"], "trials": result,
            "notice": "Conditional latency does not include misses. Compare per-cell hit rates separately."}

def demo():
    """Invented trace, deliberately engineered to include three misses."""
    common = dict(trial_id="toy-1", model_revision="synthetic-not-a-model", seed=0,
                  reference_id="toy", display_budget_ms=100, denoise_steps=4,
                  decoder_id="synthetic", scoring_protocol="toy labels")
    cases=[]
    for history,state in sorted(CELLS):
        cmd = {"id":"event-1", "arrival_ms":0, "deadline_ms":100, "required":True}
        f = {"command_id":"event-1","decoded_ms":30,"display_ms":80,
             "geometry_ok":True,"appearance_ok":True,"sharpness_ok":True}
        if history == "bad" and state == "hold":
            f["sharpness_ok"] = False
        if history == "clean" and state == "change":
            f["display_ms"] = None
        if history == "bad" and state == "change":
            f["display_ms"] = 120
        cases.append(dict(common,history=history,state=state,commands=[cmd],frames=[f]))
    return {"kind": "synthetic_test","cases": cases}

def main():
    ap = argparse.ArgumentParser()
    group=ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--demo",action="store_true")
    group.add_argument("--input",type=Path)
    args=ap.parse_args()
    exp = demo() if args.demo else json.loads(args.input.read_text(encoding="utf-8"))
    print(json.dumps(score_experiment(exp), indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
