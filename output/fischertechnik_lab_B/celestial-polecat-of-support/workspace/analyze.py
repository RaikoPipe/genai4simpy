
import pandas as pd, numpy as np, ast, json
df = pd.read_csv("data/event_log.csv")
df["variant"] = df["case"].str.rsplit("_", n=1).str[0]
df["act"] = df["concept:name"].str.replace("/","")
df = df.rename(columns={"org:resource":"res"})
df["ts"] = pd.to_datetime(df["time:timestamp"], format="mixed")
df["end"] = pd.to_datetime(df["operation_end_time"], format="mixed")
t0 = df["ts"].min()
df["t0"] = (df["ts"]-t0).dt.total_seconds()
df["te"] = (df["end"]-t0).dt.total_seconds()

# Service attempts: start rows
starts = df[df["lifecycle:transition"]=="start"].copy()
starts["dur"] = starts["te"]-starts["t0"]
# outcome from matching complete row
def get_outcome(r):
    g = df[(df["case"]==r["case"]) & (df["act"]==r["act"]) & (df["res"]==r["res"]) & (df["lifecycle:transition"]=="complete")]
    g = g[g["t0"]>=r["t0"]-1]
    if len(g): return g.iloc[0]["lifecycle:state"]
    return "success"
starts["outcome"] = starts.apply(get_outcome, axis=1)

side = ["hbwstore_empty_bucket","hbwget_empty_bucket"]
res = {}
res["n_cases"] = df["case"].nunique()
res["n_rows"] = len(df)
res["n_start_rows"] = len(starts)
res["window"] = float(df["te"].max())
res["variant_counts"] = df.groupby("variant")["case"].nunique().to_dict()
res["activities"] = df["act"].value_counts().to_dict()
res["resources"] = df["res"].value_counts().to_dict()
res["failures"] = starts[starts["outcome"]=="failure"][["case","act","res","t0","dur"]].to_dict("records")

# Canonical route per variant (most complete case = max te), main flow only
routes = {}
for v in sorted(df["variant"].unique()):
    vc = df[df["variant"]==v]
    case = vc.loc[vc["te"].idxmax(),"case"]
    g = starts[(starts["case"]==case) & (~starts["act"].isin(side))].sort_values("t0")
    routes[v] = [(r["act"], r["res"]) for _,r in g.iterrows()]
res["routes"] = routes

# Full sequence (with side tasks) for the most complete case per variant
fullseq = {}
for v in sorted(df["variant"].unique()):
    vc = df[df["variant"]==v]
    case = vc.loc[vc["te"].idxmax(),"case"]
    g = starts[starts["case"]==case].sort_values("t0")
    fullseq[v] = [(r["act"], r["res"], round(r["t0"],1), round(r["te"],1), r["outcome"]) for _,r in g.iterrows()]
res["fullseq"] = fullseq

# Service time distributions per (act,res)
svc = {}
for (a,r), g in starts.groupby(["act","res"]):
    svc[f"{a}|{r}"] = [round(x,2) for x in g["dur"].tolist()]
res["svc"] = svc

# Arrival process: case arrival = min t0 per case
arr = df.groupby("case")["t0"].min().sort_values()
res["arrivals"] = [round(x,1) for x in arr.tolist()]
gaps = np.diff(arr.values)
res["gaps"] = [round(x,1) for x in gaps.tolist()]

# Storage tail: fraction of complete cases that have hbwstore
complete_cases = []
for c in df["case"].unique():
    g = starts[starts["case"]==c]
    if "hbwstore" in g["act"].values:
        complete_cases.append(c)
res["n_with_store"] = len(complete_cases)
res["n_cases_total"] = df["case"].nunique()

with open("analysis.json","w") as f:
    json.dump(res, f, indent=1)
print("Saved analysis.json")
print("n_cases:", res["n_cases"], "window:", res["window"])
print("variant_counts:", res["variant_counts"])
print("n_with_store:", res["n_with_store"], "/", res["n_cases_total"])
print("n_failures:", len(res["failures"]))
