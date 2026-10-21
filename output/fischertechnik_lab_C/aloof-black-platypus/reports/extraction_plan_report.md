# Extraction Plan Report — Fischertechnik Lab C

## 1. Scope

Extract stochastic parameters from `eventlog_cleaned.parquet` (379 activity instances, 37 cases, 9 variants, ~91 min observation window) to populate the simulation model.

## 2. Parameter Extractions Required

| Parameter | Needed? | Source Columns | Notes |
|---|---|---|---|
| **Service times** | ✅ Yes | `time:timestamp` (start row) + `operation_end_time` | Service time = `operation_end_time` − `time:timestamp` on the `start` row. Use only `success` completions. |
| **Inter-arrival times** | ✅ Yes | `time:timestamp` (scheduled rows of first activity `/hbw/unload`) | Bursty release pattern: 12 bursts, mean size 3.1, gap IAT ~419 s, burst IAT ~2 s. |
| **Quantities / Quality** | ❌ No | — | No quantity or quality columns in cleaned data. |
| **Distribution fitting** | ✅ Yes | Derived from service times and IATs | Fit parametric distributions to all extracted durations. |

## 3. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | ✅ Yes | Extract service times for all 21 activities from start→complete timestamps. |
| `inter-arrival-times-agent` | ✅ Yes | Extract case arrival times from first-activity (`/hbw/unload`) scheduled timestamps. |
| `quantities-quality-agent` | ❌ No | No quantity or quality columns exist in the dataset. |
| `distribution-fitting-agent` | ✅ Yes | Fit distributions to service times (per activity) and inter-arrival times (burst model). |

## 4. Grouping Strategy

### 4.1 Service Times — Per Activity

Extract service times **per activity** (21 distinct activities). Rationale:

- Most activities are resource-specific (e.g., `/ov/burn` runs only on `ov_1` or `ov_2` depending on variant).
- Activities that appear on multiple resource instances (notably `/vgr/pick_up_and_transport` on `vgr_1` and `vgr_2`) should be grouped **per activity** initially. If distribution fitting reveals significant heterogeneity, a secondary split by `org:resource` can be applied.
- The topology report shows no resource-specific behavioural differences beyond routing; identical machines on different shop floors are expected to have similar service time distributions.

### 4.2 Inter-Arrival Times — Global (Burst Model)

Extract case arrivals as a **single global stream** (not per variant). Rationale:

- Releases are bursty with no variant-specific scheduling detected.
- The topology report identifies 12 bursts with consistent burst IAT (~2 s) and gap IAT (~419 s) across all variants.
- Variant mix is determined by the variant probabilities already in the spec, not by arrival timing.

## 5. Cases and Instances to Exclude

### 5.1 Failed Activity Instances (Exclude from Service Times)

- **5 failed completions** (1.3% of 379 instances): Exclude from service time estimation.
- These are retried as new activity instances; the retry's service time is valid and should be included.
- Failure codes: 3× status 418 (precondition not met), 2× status 401 (not authorised).

### 5.2 Early-Exit Cases (Include for Service Times)

- **24 incomplete-interior cases** are genuine early exits (scrap/abandonment), not window truncation.
- **Include** all successfully completed activities from these cases in service time estimation.
- **Exclude** these cases from throughput/completion-time analysis (handled in simulation logic via `early_exit_probability` in the spec).

### 5.3 WF_104 (No Complete Cases)

- All 3 WF_104 cases are early exits; no complete routing exists.
- **Include** service times from activities that were successfully completed within these cases.
- Note: WF_104 routing in the spec is based on the longest partial sequence and is subject to revision.

## 6. Extraction Details

### 6.1 Service Time Extraction

For each of the 21 activities:
1. Join `start` and `complete` rows via `identifier:id`.
2. Filter to `lifecycle:state = 'success'` on the `complete` row.
3. Compute: `service_time = operation_end_time − time:timestamp` (from the `start` row).
4. Group by `concept:name` (activity).
5. Output: list of service times per activity, plus summary statistics (count, mean, std, min, max).

### 6.2 Inter-Arrival Time Extraction

1. Identify case arrivals: `scheduled` rows of the first activity (`/hbw/unload`).
2. Sort by `time:timestamp` to get the global arrival sequence.
3. Compute inter-arrival times between consecutive case arrivals.
4. Segment into bursts (IAT < threshold, e.g., 10 s) and gaps (IAT > threshold).
5. Output: burst sizes, burst IATs, gap IATs, and overall IAT distribution.

### 6.3 Distribution Fitting

For each extracted parameter set:
1. Fit candidate distributions (exponential, lognormal, gamma, Weibull, normal).
2. Select best fit via AIC/BIC and goodness-of-fit tests (KS, AD).
3. Report fitted parameters and confidence intervals.
4. Flag activities with very low sample counts (<5 observations) as "insufficient data — use planned_operation_time as fallback."

## 7. Low-Data Activities

Some activities have few observations due to variant-specific routing and early exits:

| Activity | Approx. Observations | Risk |
|---|---|---|
| `/ov/temper` | ~10–15 | Low (WF_101, WF_103, WF_109 only) |
| `/pm/punch_recesses` | ~2–3 | Very low (WF_103 only) |
| `/pm/punch_ribbing` | ~2–3 | Very low (WF_109 only) |
| `/pm/punch_gill` | ~3–5 | Very low (WF_104, WF_1107) |
| `/dm/lower` | ~3–5 | Very low (WF_102 only) |
| `/mm/transport_from_to` | ~5–8 | Low (WF_1106, WF_1107) |
| `/dm/cylindrical_drill` | ~3–5 | Very low (WF_1106 only) |

For activities with <5 observations, the distribution-fitting agent should flag them and recommend using `planned_operation_time` (parsed from the string column) as a deterministic fallback or pooled estimate with similar activities.

## 8. Summary

| Extraction | Grouping | Sample Size | Sub-Agent |
|---|---|---|---|
| Service times | Per activity (21 groups) | 374 successful completions | `durations-processing-times-agent` |
| Inter-arrival times | Global (1 stream) | 37 case arrivals | `inter-arrival-times-agent` |
| Distribution fitting | Per activity + global IAT | — | `distribution-fitting-agent` |
