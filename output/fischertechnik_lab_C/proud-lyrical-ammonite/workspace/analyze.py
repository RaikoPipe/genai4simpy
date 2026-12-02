
import pandas as pd, numpy as np, json
from collections import defaultdict, Counter

df = pd.read_csv("data/event_log.csv")
df["ts"] = pd.to_datetime(df["time:timestamp"], format="ISO8601")
t0 = df["ts"].min()
df["rel"] = (df["ts"] - t0).dt.total_seconds()
df["act"] = df["concept:name"].str.split("/").str[-1]
df["res"] = df["org:resource"]
df["variant"] = df["process_model_id"]
df["case"] = df["case"]

out = {}

# 1. Observation window
out["t_min"] = float(df["rel"].min())
out["t_max"] = float(df["rel"].max())
out["n_rows"] = len(df)
out["n_cases"] = df["case"].nunique()
out["n_variants"] = df["variant"].nunique()

# 2. Variant mix (by case)
case_variant = df.groupby("case")["variant"].first()
out["variant_mix"] = case_variant.value_counts().to_dict()

# 3. Arrival times per case (min scheduled time)
sched = df[df["lifecycle:transition"]=="scheduled"].copy()
case_arrival = sched.groupby("case")["rel"].min()
out["case_arrivals"] = {c: float(t) for c, t in case_arrival.items()}

# 4. Chains per variant (using start rows, ordered by rel)
starts = df[df["lifecycle:transition"]=="start"].sort_values(["case","rel"])
variant_chains = defaultdict(list)
for case, grp in starts.groupby("case"):
    variant = grp["variant"].iloc[0]
    seq = [(r["act"], r["res"]) for _, r in grp.iterrows()]
    variant_chains[variant].append((case, seq))

out["chains"] = {}
for variant, cases in variant_chains.items():
    cc = Counter([tuple(seq) for _, seq in cases])
    out["chains"][variant] = [
        {"count": cnt, "chain": [list(x) for x in chain]}
        for chain, cnt in cc.most_common(5)
    ]

# 5. Service times per (act, res) - from start rows
out["service_times"] = {}
for (act, res), grp in starts.groupby(["act","res"]):
    st = grp["operation_end_time"].apply(lambda x: pd.to_datetime(x, format="ISO8601"))
    st = (st - grp["ts"]).dt.total_seconds()
    out["service_times"][f"{act}|{res}"] = {
        "n": int(len(st)),
        "mean": float(st.mean()),
        "std": float(st.std()),
        "min": float(st.min()),
        "max": float(st.max()),
        "values": [float(x) for x in st]
    }

# 6. Failures
comp = df[df["lifecycle:transition"]=="complete"]
out["n_failures"] = int((comp["lifecycle:state"]=="failure").sum())
out["failure_details"] = comp[comp["lifecycle:state"]=="failure"][["case","act","res","rel","response_status_code"]].to_dict("records")

# 7. Resources
out["resources"] = sorted(df["res"].unique().tolist())

# 8. Queue times (scheduled -> start) per activity
out["queue_times"] = {}
for act in df["act"].unique():
    s = sched[sched["act"]==act]
    st = starts[starts["act"]==act]
    # match by identifier:id
    merged = s[["identifier:id","rel"]].merge(st[["identifier:id","rel"]], on="identifier:id", suffixes=("_sched","_start"))
    if len(merged) > 0:
        qt = merged["rel_start"] - merged["rel_sched"]
        out["queue_times"][act] = {"mean": float(qt.mean()), "std": float(qt.std()), "max": float(qt.max()), "n": int(len(qt))}

with open("analysis.json","w") as f:
    json.dump(out, f, indent=1, default=str)

print("Window:", out["t_min"], out["t_max"])
print("Cases:", out["n_cases"], "Variants:", out["n_variants"])
print("Variant mix:", out["variant_mix"])
print("Resources:", out["resources"])
print("Failures:", out["n_failures"])
print("Saved analysis.json")
