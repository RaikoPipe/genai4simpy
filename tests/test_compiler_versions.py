"""Compiler v1 ('end') reproduces the frozen models; v2 ('next') bounds intra-case overlap."""
import importlib.util
import json

import pandas as pd

from src.genai4simpy_agent.compiler import compile_spec

SPEC = "results/deterministic/discovery_C/simulation_spec.json"
FROZEN = "results/deterministic/discovery_C/simulation.py"


def _load(path, name):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def _overlap(df):
    d = df.sort_values(["case_id", "time:timestamp"])
    prev_end = d.groupby("case_id")["operation_end_time"].cummax().groupby(d["case_id"]).shift()
    return float(((d["time:timestamp"] - prev_end) < -0.5).sum() / d["case_id"].nunique())


def test_v1_reproduces_frozen_model(tmp_path):
    spec = json.load(open(SPEC))
    p = tmp_path / "v1.py"
    p.write_text(compile_spec(spec, concurrency_join="end"))
    a, b = _load(FROZEN, "frozen_c"), _load(str(p), "v1_c")
    for seed in (1, 2, 3):
        pd.testing.assert_frame_equal(a.run_single_replication(seed), b.run_single_replication(seed))


def test_v2_reduces_overlap(tmp_path):
    spec = json.load(open(SPEC))
    ov = {}
    for v in ("end", "next"):
        p = tmp_path / f"{v}.py"
        p.write_text(compile_spec(spec, concurrency_join=v))
        m = _load(str(p), f"c_{v}")
        ov[v] = sum(_overlap(m.run_single_replication(s)) for s in range(10)) / 10
    assert ov["next"] < ov["end"], ov
