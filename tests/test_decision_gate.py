import pandas as pd

from src.genai4simpy_agent import decision_gate as G


def _spec():
    return {
        "variants": [{"name": "V1", "probability": 1.0, "early_exit_probability": 0.2,
                      "steps": [{"activity": "/a"}, {"activity": "/b", "concurrent_with_previous": True},
                                {"activity": "/c"}]}],
        "control_policies": {"queue_discipline": {"x": "priority", "y": "fifo"}},
        "arrivals": {"model": "renewal"},
    }


def test_decisions_from_spec():
    d = G.decisions_from_spec(_spec())
    assert d == {"concurrent_pairs": [["/a", "/b"]], "priority_classes": ["x"],
                 "exit_variants": ["V1"], "arrival_model": "renewal", "initial_burst": None}


def test_norm_ignores_order():
    assert G._norm([["/b", "/c"], ["/a", "/b"]]) == G._norm([["/a", "/b"], ["/b", "/c"]])
    assert G._norm(["y", "x"]) == G._norm(["x", "y"])


def test_split_by_time_keeps_instances_whole():
    from analysis.deterministic_baseline import SCHEMA
    df = pd.read_csv("data/fischertechnik_lab_A/block-A.csv")
    fit, val, wip = G.split_by_time(df, SCHEMA, 0.6)
    ids_fit, ids_val = set(fit["identifier:id"]), set(val["identifier:id"])
    assert not ids_fit & ids_val and len(fit) + len(val) == len(df)
    assert all(set(g) == {"scheduled", "start", "complete"}
               for g in val.groupby("identifier:id")["lifecycle:transition"].apply(set))
    assert all(set(w) == {"variant", "current_activity"} for w in wip)   # no case ids


def test_apply_reverts_sets_concurrency_from_gated_pairs():
    from analysis.decision_gate_offline import apply_reverts
    s = _spec()
    out = apply_reverts(s, s, {"concurrent_pairs": []}, ["concurrent_pairs"])
    assert not any(st["concurrent_with_previous"] for st in out["variants"][0]["steps"])
    assert s["variants"][0]["steps"][1]["concurrent_with_previous"]       # input unchanged


def test_revert_early_exits_from_default_spec():
    s = _spec()
    s["variants"][0]["early_exit_probability"] = 0.0
    default = {"variants": [{"name": "V1", "early_exit_probability": 0.6, "early_exit_after_n_steps": {"2": 1.0}}]}
    out = G.revert_decisions(s, default, {}, ["include_early_exits"])
    assert out["variants"][0]["early_exit_probability"] == 0.6
    assert out["variants"][0]["early_exit_after_n_steps"] == {"2": 1.0}
    assert out["variants"][0]["steps"][1]["concurrent_with_previous"]       # other decisions untouched


def test_initial_burst_decision_and_revert():
    s = _spec()
    s["arrivals"]["initial_burst"] = {"family": "constant", "params": {"value": 8.0}}
    assert G.decisions_from_spec(s)["initial_burst"] == 8
    assert G.decisions_from_spec(_spec())["initial_burst"] is None
    out = G.revert_decisions(s, {}, {}, ["initial_burst"])
    assert "initial_burst" not in out["arrivals"] and "initial_burst" in s["arrivals"]
    assert "initial_burst" in G.WINDOW_START_KEYS


def test_partial_exit_removal_is_a_deviation_and_reverts_per_variant():
    s = _spec()
    s["variants"].append({"name": "V2", "probability": 0.0, "early_exit_probability": 0.0,
                          "steps": [{"activity": "/a"}]})
    assert G.decisions_from_spec(s)["exit_variants"] == ["V1"]
    default = {"variants": [{"name": "V1", "early_exit_probability": 0.3, "early_exit_after_n_steps": {"1": 1.0}},
                            {"name": "V2", "early_exit_probability": 0.6, "early_exit_after_n_steps": {"1": 1.0}}]}
    out = G.revert_decisions(s, default, {"exit_variants": ["V1", "V2"]}, ["exit_variants"])
    v1, v2 = out["variants"]
    assert v1["early_exit_probability"] == 0.2            # kept exits of V1 are the LLM's own
    assert v2["early_exit_probability"] == 0.6 and v2["early_exit_after_n_steps"] == {"1": 1.0}
