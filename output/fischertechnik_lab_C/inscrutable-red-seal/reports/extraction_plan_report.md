# Extraction Plan Report — Fischertechnik Lab C

## 1. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| `durations-processing-times-agent` | **YES** | Start/end timestamps available for all 374 successful activity instances across 21 distinct activities. Service time = `operation_end_time` − `time:timestamp` (on `start` row). |
| `inter-arrival-times-agent` | **YES** | 37 case releases observed over ~91 min. Bursty pattern (12 bursts, mean size 3.1, gap IAT 419s) requires explicit extraction of burst sizes, intra-burst IATs, and inter-burst gaps. |
| `quantities-quality-agent` | **NO** | No batch-size, throughput, or quality-grade columns exist. The 5 failures (1.3%) are already captured as early-exit events in the topology. No separate quantity/quality extraction warranted. |
| `distribution-fitting-agent` | **YES** | Required for all extracted service times (per activity) and inter-arrival times (burst model). Must fit candidate distributions and select via AIC/BIC. |

---

## 2. Service Time Extraction (durations-processing-times-agent)

### 2.1 Grouping Strategy

**Rule:** Group by activity name when the activity always uses a single resource. Group by activity × resource when the same activity name is executed on different resources with potentially different durations.

#### Group A — Per-Activity (single resource, no split needed)

These activities always execute on one specific resource; group by `concept:name` alone.

| Activity | Resource | Instances (success) |
|----------|----------|---------------------|
| `/hbw/unload` | `hbw_2` | — |
| `/hbw/store_empty_bucket` | `hbw_2` | — |
| `/hbw/get_empty_bucket` | `hbw_1` | — |
| `/hbw/store` | `hbw_1` | — |
| `/ov/temper` | `ov_1` | — |
| `/mm/mill` | `mm_1` | — |
| `/mm/deburr` | `mm_1` or `mm_2` (variant-specific) | — |
| `/mm/drill` | `mm_2` | — |
| `/mm/transport_from_to` | `mm_1` or `mm_2` (variant-specific) | — |
| `/sm/sort` | `sm_1` or `sm_2` (variant-specific) | — |
| `/sm/transport` | `sm_1` or `sm_2` (variant-specific) | — |
| `/pm/punch_recesses` | `pm_1` | — |
| `/pm/punch_ribbing` | `pm_1` | — |
| `/pm/punch_gill` | `pm_1` | — |
| `/hw/human_review` | `hw_1` | — |
| `/dm/lower` | `dm_2` | — |
| `/dm/drill` | `dm_2` | — |
| `/dm/cylindrical_drill` | `dm_2` | — |

**Note on mm/sm activities:** `/mm/deburr`, `/mm/transport_from_to`, `/sm/sort`, `/sm/transport` appear on both shop floors. Because the resource is deterministic per variant (floor 1 → `_1`, floor 2 → `_2`), and the machine type is the same, group by activity name only. If distribution fitting reveals bimodality, split by resource in a second pass.

#### Group B — Per-Activity × Resource (shared activity name, multiple resources)

These activities execute on different resources and may have different durations.

| Activity | Resources | Split Reason |
|----------|-----------|--------------|
| `/vgr/pick_up_and_transport` | `vgr_1`, `vgr_2` | Different shop floors; transport distances may differ |
| `/ov/burn` | `ov_1`, `ov_2` | Different ovens; thermal profiles may differ |
| `/wt/pick_up_and_transport` | `wt_1`, `wt_2` | Different shop floors |

### 2.2 Cases to Exclude

| Exclusion | Rationale |
|-----------|-----------|
| **5 failed instances** (`lifecycle:state = failure`) | These are precondition failures (HTTP 418/401), not completed processing. Their durations are not representative of actual service times. |
| **Partial activity instances** (no `complete` event) | Right-censored service times are excluded. Only instances with both `start` and `complete` lifecycle events are used. |
| **Early-exit cases — activities that DID complete** | **NOT excluded.** Activities that completed successfully within early-exit cases contribute valid service time observations. Only the missing tail activities are absent. |

### 2.3 WF_104 Handling

WF_104 has 0 complete cases (100% early exit). However, the 3 WF_104 cases did execute some activities successfully. Those completed activity instances **are included** in service time estimation for the activities they reached. WF_104-specific routing is uncertain but does not affect service time extraction for shared activities.

### 2.4 Reference Durations

The `planned_operation_time` column provides nominal/target durations per activity. Use these as sanity checks against fitted distributions (e.g., mean should be close to planned time).

---

## 3. Arrival Process Extraction (inter-arrival-times-agent)

### 3.1 What to Extract

The release process is **open with bursty arrivals**. Extract three distributions:

| Parameter | Description | Data Source |
|-----------|-------------|-------------|
| **Burst size** | Number of cases per burst (observed mean: 3.1) | Count of `/hbw/unload` events within burst windows |
| **Intra-burst IAT** | Time between consecutive releases within a burst (observed mean: 1.97s) | Differences between consecutive `/hbw/unload` timestamps within bursts |
| **Inter-burst gap** | Time between the last release of one burst and the first of the next (observed mean: 419s) | Differences between burst boundaries |

### 3.2 Burst Detection

Use the gap IAT threshold to identify bursts:
- **Burst boundary:** gap > threshold (e.g., median gap or a fixed threshold like 60s) separates bursts.
- With 12 observed bursts and 37 releases, the burst structure is well-defined.
- The 10.8% completion-triggered releases (within 5s of a `/hbw/store`) are a minor effect and do not change the bursty classification. Model as open bursty arrivals.

### 3.3 Distribution Fitting Targets

Fit candidate distributions to each of the three parameters:
- **Burst size:** Discrete (Poisson, geometric, empirical)
- **Intra-burst IAT:** Continuous (exponential, uniform, empirical)
- **Inter-burst gap:** Continuous (exponential, lognormal, gamma, empirical)

---

## 4. Distribution Fitting (distribution-fitting-agent)

### 4.1 Scope

Fit distributions for:
1. **Service times** — one distribution per group (Group A: per activity; Group B: per activity × resource). Total groups: ~21 activities + 3 splits = ~24 distributions.
2. **Arrival process** — 3 distributions (burst size, intra-burst IAT, inter-burst gap).

### 4.2 Candidate Distributions

| Parameter Type | Candidates |
|----------------|------------|
| Service times (continuous, positive) | Exponential, lognormal, gamma, Weibull, normal (if low CV) |
| Intra-burst IAT (continuous, positive) | Exponential, uniform, lognormal |
| Inter-burst gap (continuous, positive) | Exponential, lognormal, gamma |
| Burst size (discrete, positive integer) | Poisson, geometric, empirical CDF |

### 4.3 Selection Criteria

- Primary: **AIC** (Akaike Information Criterion)
- Secondary: **BIC** (Bayesian Information Criterion) for small-sample penalty
- Fallback: **Empirical CDF** if no parametric fit achieves acceptable KS test (p > 0.05)
- Small-sample warning: Activities with < 5 observations should use empirical distributions or be merged with similar activities.

### 4.4 Small-Sample Activities

Some activities may have very few observations (especially variant-specific ones like `/dm/cylindrical_drill`, `/pm/punch_gill`). For these:
- If n ≥ 5: attempt parametric fitting
- If n < 5: use empirical distribution or merge with the parent activity class (e.g., all `/pm/*` activities)

---

## 5. Early Exit Modeling (information for simulation, not extraction)

Early exit probabilities are already estimated in the topology report. No additional extraction is needed. The simulation model will use the per-variant early exit probabilities and exit points documented in the topology report.

| Variant | Early Exit Prob. | Primary Exit Point(s) |
|---------|------------------|----------------------|
| WF_101 | 50% | `/hbw/unload` (failure) |
| WF_102 | 60% | `/vgr/pick_up_and_transport` (67%), `/mm/drill` (33%) |
| WF_103 | 60% | `/hw/human_review`, `/vgr/pick_up_and_transport` |
| WF_104 | 100% | `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_105 | 50% | `/sm/sort` |
| WF_108 | 66.7% | `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_109 | 33.3% | `/mm/deburr` |
| WF_1106 | 83.3% | `/dm/drill` (60%), `/dm/cylindrical_drill` (40%) |
| WF_1107 | 75% | `/hbw/unload`, `/pm/punch_gill`, `/vgr/pick_up_and_transport` |

---

## 6. Execution Order

1. **durations-processing-times-agent** — Extract service times per group (Groups A + B), excluding failures and incomplete instances.
2. **inter-arrival-times-agent** — Extract burst sizes, intra-burst IATs, and inter-burst gaps from `/hbw/unload` timestamps.
3. **distribution-fitting-agent** — Fit distributions to all extracted service times and arrival parameters.

---

## 7. Summary

| Extraction | Groups | Est. Observations | Notes |
|------------|--------|-------------------|-------|
| Service times | ~24 groups (21 activities + 3 resource splits) | 374 successful instances | Exclude 5 failures; include partial-case completions |
| Burst sizes | 1 | 12 bursts | Discrete distribution |
| Intra-burst IAT | 1 | ~25 within-burst gaps | Continuous, short duration |
| Inter-burst gaps | 1 | 11 gaps | Continuous, long duration |

**Total distributions to fit: ~27**
