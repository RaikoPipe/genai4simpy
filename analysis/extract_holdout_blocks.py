"""Extract UNTOUCHED hold-out blocks from the full Fischertechnik log with fixed rules.

Selection rule (fixed before any new block was inspected; mirrors block_description.md):
a block is a temporally contiguous burst of activity instances, ended by any idle gap of
>= IDLE_GAP_S with no active case (no activity instance between its scheduled and complete
time). Kept if it has >= MIN_CASES cases, lasts >= MIN_MINUTES and has mean concurrency
(active cases, time-averaged) >= MIN_CONCURRENCY. Days used for blocks A/B/C are excluded.

    python analysis/extract_holdout_blocks.py   -> data/holdout/block-H*.csv + manifest.json
"""
import json
import os
import sys

import numpy as np
import pandas as pd

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
os.chdir(R)

IDLE_GAP_S = 15 * 60
EXCLUDED_DAYS = {"2021-06-30", "2021-07-01", "2021-07-06"}   # days of blocks B, C, A
# Tier 1 (frozen at holdout-freeze-v1): dense bursts. Tier 2 (frozen at holdout2-freeze, fixed
# before extraction): the less dense bursts tier 1 rejected; tier-1 instances are excluded.
TIER = int(os.environ.get("TIER", 1))
MIN_CASES, MIN_MINUTES, MIN_CONCURRENCY = {1: (15, 30, 4.0), 2: (10, 20, 3.0)}[TIER]
OUT = {1: "data/holdout", 2: "data/holdout2"}[TIER]
PREFIX = {1: "H", 2: "G"}[TIER]


def main():
    d = pd.read_csv("data/fischertechnik_lab/main.csv")
    ts = pd.to_datetime(d["time:timestamp"], format="ISO8601", utc=True)
    te = pd.to_datetime(d["operation_end_time"], format="ISO8601", utc=True)
    d["_t"], d["_e"] = ts, te.fillna(ts)
    d = d[~d["_t"].dt.strftime("%Y-%m-%d").isin(EXCLUDED_DAYS)]
    if TIER > 1:  # never reuse an activity instance of an earlier tier
        used = set()
        for f in __import__("glob").glob("data/holdout/block-*.csv"):
            used |= set(pd.read_csv(f, usecols=["identifier:id"])["identifier:id"])
        d = d[~d["identifier:id"].isin(used)]
    # keep only activity instances with all three lifecycle rows (required by evaluate_v2)
    trans = d.groupby("identifier:id")["lifecycle:transition"].agg(lambda x: frozenset(x))
    complete_ids = trans[trans == frozenset({"scheduled", "start", "complete"})].index
    n_dropped = int(d["identifier:id"].nunique() - len(complete_ids))
    d = d[d["identifier:id"].isin(complete_ids)]
    d = d[d.groupby(["identifier:id", "lifecycle:transition"])["_t"].transform("size") == 1]
    # an activity instance is active from its first row (scheduled) to its last time (complete end)
    inst = d.groupby("identifier:id").agg(case=("case", "first"), s=("_t", "min"), e=("_e", "max"))
    inst = inst.sort_values("s")
    blocks, cur, cur_end = [], [], None
    for iid, r in inst.iterrows():
        if cur and (r.s - cur_end).total_seconds() >= IDLE_GAP_S:
            blocks.append(cur)
            cur = []
        cur.append(iid)
        cur_end = r.e if cur_end is None or len(cur) == 1 else max(cur_end, r.e)
    if cur:
        blocks.append(cur)
    os.makedirs(OUT, exist_ok=True)
    manifest, k = [], 0
    for ids in blocks:
        bi = inst.loc[ids]
        # whole cases only: a case belongs to the block containing its first instance
        cases = set(bi["case"])
        rows = d[d["case"].isin(cases) & d["identifier:id"].isin(ids)]
        t0, t1 = rows["_t"].min(), rows["_e"].max()
        minutes = (t1 - t0).total_seconds() / 60
        span = inst[inst["case"].isin(cases)].groupby("case").agg(s=("s", "min"), e=("e", "max"))
        conc = float((span.e - span.s).dt.total_seconds().sum() / max(1.0, (t1 - t0).total_seconds()))
        ok = len(cases) >= MIN_CASES and minutes >= MIN_MINUTES and conc >= MIN_CONCURRENCY
        if not ok:
            continue
        k += 1
        name = f"{PREFIX}{k}"
        rows.drop(columns=["_t", "_e"]).to_csv(f"{OUT}/block-{name}.csv", index=False)
        manifest.append({"block": name, "day": t0.strftime("%Y-%m-%d"), "start": t0.isoformat(),
                         "minutes": round(minutes, 1), "cases": len(cases), "events": len(rows),
                         "mean_concurrency": round(conc, 2)})
    json.dump({"tier": TIER, "rule": {"idle_gap_s": IDLE_GAP_S, "min_cases": MIN_CASES, "min_minutes": MIN_MINUTES,
                        "min_concurrency": MIN_CONCURRENCY, "excluded_days": sorted(EXCLUDED_DAYS),
                        "incomplete_instances_dropped": n_dropped},
               "blocks": manifest}, open(f"{OUT}/manifest.json", "w"), indent=2)
    print(f"{len(manifest)} hold-out blocks written to {OUT}/ (candidates scanned: {len(blocks)})")


if __name__ == "__main__":
    main()
