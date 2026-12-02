"""Out-of-sample gate for modelling decisions (temporal split of the training log).

The drafting tools reduce the structural modelling choices to a few DECISIONS (intra-case
concurrency pairs, priority classes, early exits, arrival model). The behavioural check scores
a model in-sample, where a decision that fits the training window can still generalise worse
(section-swap ablation, results/section_ablation*). This gate refits the spec on the first part
of the training window with each candidate decision set and scores it on the later part; a
decision that deviates from the evidence default is kept only if it validates.

Used by experiment.py (end-of-run stage, compiler mode) and analysis/decision_gate_offline.py,
analysis/score_gated_runs.py (offline gating).
"""
from __future__ import annotations

import os
import tempfile
from typing import Any

import numpy as np
import pandas as pd

from src.data_extraction_tools import discovery as D
from src.data_extraction_tools.eventlog import LogSchema, build_instances
from src.genai4simpy_agent.compiler import compile_spec
from src.genai4simpy_agent.spec_drafting import (activities_section, arrivals_section, default_concurrent_pairs,
                                                 topology_sections)
from src.genai4simpy_agent.verification import HEADLINE_KPIS, behavioural_check

CUTS = (0.5, 0.6, 0.7)
# exit_variants: the variants that keep early exits (per variant, so that removing the evidence
# exits of only some variants is gated too; replaces the earlier all-or-nothing include_early_exits).
DECISION_KEYS = ("concurrent_pairs", "priority_classes", "exit_variants", "arrival_model", "initial_burst")
EXIT_FIELDS = ("early_exit_probability", "early_exit_after_n_steps", "early_exit_after")
# Decisions about the start of the window cannot be validated on a later part of it (the
# validation part does not start at the window start): they are gated on the full training block.
WINDOW_START_KEYS = ("initial_burst",)


def _initial_burst(arr: dict[str, Any]) -> int | None:
    d = (arr or {}).get("initial_burst")
    if not d:
        return None
    v = (d.get("params") or {}).get("value", d.get("mean"))
    return int(round(float(v))) if v is not None else None


def decisions_from_spec(spec: dict[str, Any]) -> dict[str, Any]:
    """The drafting decisions a (possibly hand-edited) spec embodies."""
    pairs = set()
    for v in spec.get("variants", []):
        steps = v.get("steps", [])
        for i in range(1, len(steps)):
            if steps[i].get("concurrent_with_previous"):
                pairs.add((steps[i - 1]["activity"], steps[i]["activity"]))
    qd = (spec.get("control_policies") or {}).get("queue_discipline") or {}
    return {"concurrent_pairs": sorted(map(list, pairs)),
            "priority_classes": sorted(c for c, q in qd.items() if q == "priority"),
            "exit_variants": _exit_variants(spec),
            "arrival_model": (spec.get("arrivals") or {}).get("model"),
            "initial_burst": _initial_burst(spec.get("arrivals"))}


def _exit_variants(spec: dict[str, Any]) -> list[str]:
    return sorted(v["name"] for v in spec.get("variants", []) if (v.get("early_exit_probability") or 0) > 0)


def default_decisions(inst: pd.DataFrame, T: float, t0: str | None = None) -> dict[str, Any]:
    """Evidence defaults (what draft_* tools choose when the LLM passes nothing)."""
    conc = D.detect_intra_case_concurrency(inst)
    disp = D.test_dispatching_rules(inst).get("by_resource_class", {})
    cens = D.detect_censoring(inst, T)
    excl = set(cens["left_censored"]) | set(cens["right_censored"])
    return {"concurrent_pairs": sorted(default_concurrent_pairs(conc, inst["case_id"].nunique())),
            "priority_classes": sorted(c for c, r in disp.items() if r.get("fifo_rejected") and r.get("learned_activity_priority")),
            "exit_variants": _exit_variants(topology_sections(inst, T, t0 or "1970-01-01T00:00:00+00:00",
                                                              None, None, True)[0]),
            "arrival_model": arrivals_section(inst, excl)["model"],
            "initial_burst": None}


def spec_from_decisions(inst: pd.DataFrame, T: float, t0: str, dec: dict[str, Any]) -> dict[str, Any]:
    keep = dec.get("exit_variants")
    spec, _ = topology_sections(inst, T, t0, [list(p) for p in dec["concurrent_pairs"]],
                                list(dec["priority_classes"]),
                                True if keep is not None else bool(dec.get("include_early_exits", True)))
    if keep is not None:                   # evidence exits only for the kept variants
        for v in spec["variants"]:
            if v["name"] not in set(keep):
                v.update(early_exit_probability=0.0, early_exit_after_n_steps={}, early_exit_after={})
    excl = set(spec["initial_state"]["excluded_from_estimation"])
    spec["activities"] = activities_section(inst, excl)
    model = dec.get("arrival_model")
    spec["arrivals"] = arrivals_section(inst, excl, model if model in ("two_regime_bursts", "renewal") else None)
    if dec.get("initial_burst"):
        spec["arrivals"]["initial_burst"] = {"family": "constant", "params": {"value": float(dec["initial_burst"])},
                                             "source": "decision"}
    return spec


def split_by_time(df: pd.DataFrame, schema: LogSchema | dict, frac: float) -> tuple[pd.DataFrame, pd.DataFrame, list[dict]]:
    """Split the raw log at ``frac`` of the window by activity-instance start time (all rows of an
    instance go to one side). Returns (fit rows, validation rows, cases in progress at the cut
    as [{'variant', 'current_activity'}] — no case ids)."""
    if isinstance(schema, dict):
        schema = LogSchema(**schema)
    if not (schema.lifecycle_col and schema.instance_col):
        raise ValueError("decision gate needs the lifecycle layout (instance column)")
    inst, meta = build_instances(df, schema)
    cut = frac * float(meta["T"])
    ts = pd.to_datetime(df[schema.start_col], format="ISO8601", utc=True)
    rel = (ts - pd.Timestamp(meta["t0"])).dt.total_seconds()
    is_start = df[schema.lifecycle_col].astype(str) == schema.start_value
    key = df[schema.instance_col].astype(str)
    inst_start = rel[is_start].groupby(key[is_start]).min()
    fit_ids = set(inst_start.index[inst_start < cut])
    fit, val = df[key.isin(fit_ids)], df[~key.isin(fit_ids) & key.isin(inst_start.index)]
    vi = inst[inst["start"] >= cut].sort_values("start")
    started = set(inst.loc[inst["start"] < cut, "case_id"])
    first = vi[vi["case_id"].isin(started)].groupby("case_id").first()
    wip = [{"variant": r["variant"], "current_activity": r["activity"]} for _, r in first.iterrows()]
    return fit, val, wip


def _loss(r: dict) -> float:
    b = (r.get("verdict") or {}).get("bias_pct") or {}
    vals = [abs(b[k]) for k in HEADLINE_KPIS if k in b and k != "overlapping_steps_per_case"]
    return float(np.mean(vals)) if vals else float("nan")


def validate(df: pd.DataFrame, schema: LogSchema | dict, candidates: dict[str, dict[str, Any]],
             cuts=CUTS, m: int = 30, concurrency_join: str = "next") -> dict[str, Any]:
    """Score every candidate decision set on every temporal split; returns per-candidate mean loss
    (mean |bias| % of completed cases, flow time, time in system on the later part)."""
    out: dict[str, Any] = {name: {"by_cut": {}} for name in candidates}
    with tempfile.TemporaryDirectory() as tmp:
        for frac in cuts:
            if frac:
                fit, val, wip = split_by_time(df, schema, frac)
            else:                          # 0 = full block, in-sample (window-start decisions)
                fit, val, wip = df, df, None
            inst, meta = build_instances(fit, schema)
            for name, dec in candidates.items():
                try:
                    spec = spec_from_decisions(inst, float(meta["T"]), meta["t0"], dec)
                    if wip is not None:
                        spec["initial_state"]["cases_in_progress"] = wip
                        spec["initial_state"]["wip_at_start"] = len(wip)
                    path = os.path.join(tmp, f"{name}_{frac}.py")
                    open(path, "w").write(compile_spec(spec, concurrency_join=concurrency_join))
                    r = behavioural_check(path, val, schema, spec["window"].get("terminal_activity"), m=m)
                    out[name]["by_cut"][frac] = (round(_loss(r), 1) if r.get("ok") else None,
                                                 (r.get("verdict") or {}).get("bias_pct") if r.get("ok") else r.get("error"))
                except Exception as exc:
                    out[name]["by_cut"][frac] = (None, f"{type(exc).__name__}: {exc}"[:200])
    for name in candidates:
        ls = [v[0] for v in out[name]["by_cut"].values() if v[0] is not None and np.isfinite(v[0])]
        out[name]["loss"] = round(float(np.mean(ls)), 1) if len(ls) == len(cuts) else None
    return out


def gate(df: pd.DataFrame, schema: LogSchema | dict, spec: dict[str, Any], margin: float = 2.0,
         **kw) -> dict[str, Any]:
    """For every decision where ``spec`` deviates from the evidence default, compare the spec's
    decisions with that one decision reverted. A deviation is kept only if reverting it makes the
    validation loss worse by more than ``margin`` points. Returns the gated decisions + table."""
    inst, meta = build_instances(df, schema)
    default = default_decisions(inst, float(meta["T"]), meta["t0"])
    llm = decisions_from_spec(spec)
    # exits the LLM adds to variants without evidence exits cannot be redrafted: gate removals only
    llm["exit_variants"] = sorted(set(llm["exit_variants"]) & set(default["exit_variants"]))
    diff = [k for k in DECISION_KEYS if _norm(llm[k]) != _norm(default[k])]
    split = {**llm, **{k: default[k] for k in WINDOW_START_KEYS}}   # no window-start burst at a cut
    cands = {"spec": split, "default": default}
    for k in diff:
        if k not in WINDOW_START_KEYS:
            cands[f"revert:{k}"] = {**split, k: default[k]}
    res = validate(df, schema, cands, **kw)
    ws = [k for k in diff if k in WINDOW_START_KEYS]
    if ws:                                  # full-block check, own baseline
        kw0 = {**kw, "cuts": (0.0,)}
        r0 = validate(df, schema, {"spec": llm, **{f"revert:{k}": {**llm, k: default[k]} for k in ws}}, **kw0)
        res["spec@full"] = r0.pop("spec")
        res.update(r0)
    base = res["spec"]["loss"]
    if base is None and res["default"]["loss"] is None:      # refits fail for every candidate
        return {"llm": llm, "default": default, "deviations": diff, "kept": diff, "reverted": [],
                "gated": llm, "validation": res, "validation_failed": True}
    keep, revert = [], []
    for k in diff:
        b = res["spec@full"]["loss"] if k in WINDOW_START_KEYS else base
        alt = res[f"revert:{k}"]["loss"]
        if b is None or (alt is not None and alt <= b + margin):
            revert.append(k)          # deviation does not validate -> evidence default
        else:
            keep.append(k)
    gated = {**llm, **{k: default[k] for k in revert}}
    return {"llm": llm, "default": default, "deviations": diff, "kept": keep, "reverted": revert,
            "gated": gated, "validation": res}


def _norm(v):
    return sorted(map(tuple, v)) if isinstance(v, list) and v and isinstance(v[0], list) else (sorted(v) if isinstance(v, list) else v)


def revert_decisions(spec: dict[str, Any], default_spec: dict[str, Any], gated: dict[str, Any],
                     reverted: list[str]) -> dict[str, Any]:
    """``spec`` with the reverted decisions replaced by the evidence version (``default_spec``,
    drafted on the same block with the default decisions). Everything else is kept."""
    import copy
    s = copy.deepcopy(spec)
    dvar = {v["name"]: v for v in default_spec.get("variants", [])}
    if "include_early_exits" in reverted:          # legacy all-or-nothing decision
        for v in s["variants"]:
            d = dvar.get(v["name"], {})
            for k in EXIT_FIELDS:
                v[k] = copy.deepcopy(d.get(k, 0.0 if k == "early_exit_probability" else {}))
    if "exit_variants" in reverted:                # restore the evidence exits of removed variants
        restore = set(gated["exit_variants"])
        for v in s["variants"]:
            d = dvar.get(v["name"], {})
            if v["name"] in restore and not (v.get("early_exit_probability") or 0) > 0:
                for k in EXIT_FIELDS:
                    v[k] = copy.deepcopy(d.get(k, 0.0 if k == "early_exit_probability" else {}))
    if "priority_classes" in reverted:
        s["control_policies"] = copy.deepcopy(default_spec["control_policies"])
    if "arrival_model" in reverted:
        s["arrivals"] = copy.deepcopy(default_spec["arrivals"])
    if "initial_burst" in reverted:
        (s.get("arrivals") or {}).pop("initial_burst", None)
    if "concurrent_pairs" in reverted:
        pairs = {tuple(p) for p in gated["concurrent_pairs"]}
        for v in s["variants"]:
            for i, st in enumerate(v["steps"]):
                st["concurrent_with_previous"] = i > 0 and (v["steps"][i - 1]["activity"], st["activity"]) in pairs
    return s


def normalize_schema(schema: LogSchema) -> LogSchema:
    """Lifecycle layout with end_col == start_col means 'end = timestamp of the complete event':
    clear end_col so build_instances takes it from the complete row (otherwise no durations)."""
    if schema.lifecycle_col and schema.end_col and schema.end_col == schema.start_col:
        return schema.model_copy(update={"end_col": None})
    return schema


def apply_gate(run_dir: str, data_path: str, concurrency_join: str = "next",
               keys: tuple[str, ...] = DECISION_KEYS, margin: float = 2.0) -> dict[str, Any]:
    """End-of-run stage (compiler mode): gate the run's spec decisions on temporal splits of its
    training log, write the gated spec + recompiled simulation.py and keep the ungated versions
    (reports/simulation_spec_ungated.json, reports/simulation/simulation_ungated.py)."""
    import json
    import shutil

    rep = os.path.join(run_dir, "reports")
    spec_path, sim_path = os.path.join(rep, "simulation_spec.json"), os.path.join(rep, "simulation", "simulation.py")
    spec = json.load(open(spec_path))
    schema = spec.get("log_schema")
    if not schema:
        raise ValueError("spec has no log_schema")
    schema = LogSchema(**{k: v for k, v in schema.items() if k in LogSchema.model_fields})
    schema = normalize_schema(schema)
    df = pd.read_csv(data_path)
    r = gate(df, schema, spec, margin=margin)
    reverted = [k for k in r["reverted"] if k in keys]
    out = {k: r[k] for k in ("deviations", "kept", "default", "llm")}
    out.update(validation_failed=bool(r.get("validation_failed")), reverted=reverted, not_gated=[k for k in r["reverted"] if k not in keys],
               losses={k: v["loss"] for k, v in r["validation"].items()}, margin=margin)
    if reverted:
        inst, meta = build_instances(df, schema)
        default_spec = spec_from_decisions(inst, float(meta["T"]), meta["t0"], r["default"])
        gated = revert_decisions(spec, default_spec, r["gated"], reverted)
        src = compile_spec(gated, concurrency_join=concurrency_join)   # fails before any file changes
        shutil.copy(spec_path, os.path.join(rep, "simulation_spec_ungated.json"))
        if os.path.exists(sim_path):
            shutil.copy(sim_path, os.path.join(rep, "simulation", "simulation_ungated.py"))
        json.dump(gated, open(spec_path, "w"), indent=1, default=str)
        open(sim_path, "w").write(src)
    return out
