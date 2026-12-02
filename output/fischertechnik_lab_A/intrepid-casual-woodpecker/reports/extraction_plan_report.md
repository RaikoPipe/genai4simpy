# Extraction Plan Report — Fischertechnik Lab

**Generated from:** column_mapping_report.md, topology_report.md, simulation_spec.json
**Data:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases)

---

## 1. Parameters to Extract

### 1.1 Service Times (Processing Times) — EXTRACT

**Data availability:** Full. All 192 activity instances have complete lifecycle transitions (scheduled → start → complete). Service duration = `time:timestamp` on `complete` row minus `time:timestamp` on `start` row.

**Grouping strategy:** Per activity (20 distinct activities). Do not group by activity × resource because:
- Sample sizes are small (~10 observations per activity on average)
- Splitting by resource would leave many groups with <3 observations
- Activities like `/vgr/pick_up_and_transport` appear on both `vgr_1` and `vgr_2`, but the physical operation is the same

**Caveat:** If distribution fitting reveals high variance within an activity that correlates with resource, a post-hoc split by resource can be considered.

**Cases to include:** All 192 instances, including the 8 failures. Failed activities have valid observed durations and should not be excluded from service time estimation.

**Cases to exclude:** None for service times. All instances have complete start/end timestamps.

### 1.2 Arrival Process (Inter-Arrival Times) — EXTRACT

**Data availability:** Full. All 18 cases have observable start times (first activity `/hbw/unload` or equivalent).

**Pattern:** Bursty arrivals with 6 bursts (mean burst size 2.8 cases, burst IAT ~1.6s, gap IAT ~453s). This is an open release pattern, not completion-triggered.

**Extraction approach:**
1. Extract case-level arrival times (timestamp of first activity start per case)
2. Compute inter-arrival times between consecutive case arrivals
3. Identify burst boundaries and fit two regimes: within-burst IAT and between-burst (gap) IAT

**Cases to exclude:** 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) are excluded from routing estimation but **included** in arrival estimation — their arrival times are fully observed.

### 1.3 Failure Probabilities — EXTRACT (simple count, no agent needed)

**Data availability:** 8/192 instances (4.2%) ended with `failure` state.

**Approach:** Compute failure rate per activity. With only 8 failures across 20 activities, most activities will have 0–1 failures. Report as observed frequencies rather than fitted distributions.

**Note:** Failures do not trigger rework loops in the topology. They are terminal outcomes for the affected activity instance.

### 1.4 Quantities and Quality Metrics — SKIP

**Reason:** No quantity or quality columns exist in the cleaned data. The only outcome dimension is success/failure (already captured in §1.3). There are no batch sizes, throughput quantities, or quality measurements (e.g., dimensions, tolerances) to extract.

### 1.5 Waiting Times — SKIP (informational only)

**Reason:** 100% of waiting time is extraneous (resources idle while cases wait). Waiting is driven by control logic (hand-off/release scheduling), not stochastic resource contention. No distribution fitting is meaningful. The `/hbw/unload` activity has the highest mean wait (~609s), reflecting the bursty release pattern.

---

## 2. Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| `durations-processing-times-agent` | **YES** | Service times observable for all 192 instances across 20 activities. Primary extraction. |
| `inter-arrival-times-agent` | **YES** | Bursty arrival process with 18 case arrivals. Two-regime IAT extraction needed. |
| `quantities-quality-agent` | **NO** | No quantity or quality columns in the data. Only binary success/failure, handled as failure probability. |
| `distribution-fitting-agent` | **YES** | Required for service times (per activity) and inter-arrival times (two regimes). Small sample sizes may limit distribution choices. |

**Execution order:**
1. `durations-processing-times-agent` — extract service times per activity
2. `inter-arrival-times-agent` — extract case arrival times and IATs
3. `distribution-fitting-agent` — fit distributions to both service times and IATs

---

## 3. Data Availability Assessment

| Parameter | Observations | Min per Group | Confidence | Notes |
|-----------|-------------|---------------|------------|-------|
| Service times (all activities) | 192 | ~3–5 for rare activities | Medium | 20 activities; some have <5 observations |
| Service times (common activities) | — | ~8–15 | Medium-High | `/vgr/pick_up_and_transport`, `/hbw/*` activities |
| Inter-arrival times (within-burst) | ~11 | — | Low-Medium | 6 bursts, mean size 2.8 |
| Inter-arrival times (between-burst) | 5 | — | Low | Only 5 gaps between 6 bursts |
| Failure rates (per activity) | 8 total | 0–1 per activity | Low | Too few failures for per-activity rates |
| Failure rate (overall) | 8/192 | — | Medium | 4.2% overall failure rate |

---

## 4. Gaps and Concerns

### 4.1 Small Sample Sizes
- **192 instances across 20 activities** averages ~10 per activity. Rare activities (e.g., `/pm/punch_gill`, `/dm/cylindrical_drill`) may have only 1–2 observations.
- **Distribution fitting** with <5 observations per group is unreliable. The `distribution-fitting-agent` should flag low-observation activities and default to simple distributions (e.g., exponential or deterministic) where data is insufficient.

### 4.2 Right-Censored Cases
- 3 cases (WF_104_21, WF_108_18, WF_109_16) were cut by the observation window end. Their activity instances all have complete timestamps, so service times are valid. However, these cases did not reach their terminal activity, so they are excluded from routing estimation.

### 4.3 Incomplete Interior Cases
- 12 cases stopped mid-window for reasons other than window end. Their completed activities have valid service times. The reason for stopping (abandonment, error, data gap) is unclear but does not affect service time extraction.

### 4.4 Failure Analysis Limited
- Only 8 failures across 192 instances. Per-activity failure rates are unreliable (most activities have 0 failures). Report overall failure rate (4.2%) and list which activities had failures, but do not fit failure distributions.

### 4.5 Bursty Arrival — Two-Regime Fitting
- The arrival process has two distinct regimes (within-burst ~1.6s, between-burst ~453s). The `inter-arrival-times-agent` must identify burst boundaries and extract IATs separately for each regime. With only 5 between-burst gaps, the gap distribution will be poorly estimated.

### 4.6 Variant-Specific Service Times
- The plan groups service times by activity name, not by variant. Some activities (e.g., `/ov/burn`) may have variant-specific durations if different products require different processing. With the current sample size, variant-level splitting is not feasible. Flag this as a potential refinement if more data becomes available.

---

## 5. Summary

| Extraction | Agent | Groups | Observations | Confidence |
|------------|-------|--------|-------------|------------|
| Service times | durations-processing-times-agent | 20 activities | 192 | Medium |
| Inter-arrival times | inter-arrival-times-agent | 2 regimes (burst/gap) | 17 IATs | Low-Medium |
| Failure rates | Manual (no agent) | Overall + per activity | 8 failures | Low (per activity), Medium (overall) |
| Distribution fitting | distribution-fitting-agent | All above | — | Depends on sample size |
| Quantities/quality | — | — | — | N/A (no data) |

**Recommendation:** Proceed with 3 agents (durations, inter-arrival, distribution-fitting). Skip quantities-quality agent. Expect low-confidence estimates for rare activities and between-burst IATs due to small samples.
