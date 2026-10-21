# Extraction Plan Report — Fischertechnik Lab B

## 1. Overview

This plan specifies the parameter extractions required to populate the simulation model from the cleaned event log (`eventlog_cleaned.parquet`, 1383 rows, 461 activity instances, 38 cases). The simulation window spans ~99 minutes (T0 = 2021-06-30T15:24:34, horizon = 5943.7 s).

## 2. Extraction Decisions

### 2.1 Service Times — REQUIRED

**Rationale:** Start and end timestamps are available for all 461 activity instances via the lifecycle layout (`time:timestamp` on "start" rows, `operation_end_time` on "complete" rows). Service time = `operation_end_time` − `time:timestamp` (start row).

**Grouping strategy:** Per activity (not per activity × resource). Each of the 20 distinct activities maps to exactly one resource instance in the topology (e.g., `/hbw/unload` → `hbw_2`, `/ov/burn` → `ov_1` or `ov_2` depending on variant). Where an activity appears on multiple resources across variants (e.g., `/ov/burn` on `ov_1` for WF_101/WF_103/WF_105/WF_109 and on `ov_2` for WF_102/WF_104/WF_108/WF_1106), extract per activity × resource to capture potential shop-floor differences.

**Activities requiring extraction (20 distinct):**
- `/hbw/unload`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`, `/hbw/store`
- `/vgr/pick_up_and_transport`
- `/ov/burn`, `/ov/temper`
- `/wt/pick_up_and_transport`
- `/mm/mill`, `/mm/drill`, `/mm/deburr`, `/mm/transport_from_to`
- `/sm/sort`, `/sm/transport`
- `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing`
- `/dm/lower`, `/dm/cylindrical_drill`
- `/hw/human_review`

**Cases to exclude:**
- 9 failed activity instances (status 418/401) — these are retries and not representative of normal processing. Exclude from service time estimation.
- No right-censored or left-censored cases (all incomplete cases are early exits, not window truncation).

**Cases to include:**
- All 452 successful activity instances.
- Activities from early-exit cases are valid observations (the completed steps before exit have genuine service times).

### 2.2 Inter-Arrival Times — REQUIRED

**Rationale:** 38 case releases observed over 5943.7 s. Arrival pattern is bursty (14 bursts, mean burst size 2.7, mean gap IAT 394.7 s, mean burst IAT 2.4 s).

**Extraction approach:**
- Extract case-level arrival timestamps (first `scheduled` event per case).
- Model as a compound process: burst arrival process (Poisson or empirical) + burst size distribution.
- No completion-triggered release policy detected (only 23.7% within 30 s of a completion, lift 1.39 over chance — not significant enough to model as closed-loop).

### 2.3 Quantities and Quality — PARTIAL

**Quantities:** NOT NEEDED. Each case represents a single workpiece. No batch sizes or multi-unit processing observed.

**Quality / Failure probabilities:** REQUIRED.
- 9 activity-level failures out of 461 instances (1.95% failure rate).
- 24 early exits out of 38 cases (63.2% early exit rate), primarily at `/hw/human_review` (quality gate rejection).
- Early exit probabilities are already captured in the variant spec (`early_exit_probability` and `early_exit_after` per variant).
- Extract failure probabilities per activity from the 9 failed instances (status 418: precondition not met; status 401: not authorised). These are rare events; report as empirical rates with confidence intervals.

### 2.4 Distribution Fitting — REQUIRED

**Rationale:** All extracted service times and inter-arrival times need distribution fitting for the simulation model.

**Scope:**
- Fit distributions to service times for each activity (or activity × resource where applicable).
- Fit distributions to inter-burst gaps and burst sizes.
- Use goodness-of-fit tests (KS, AD) to select among candidates (exponential, lognormal, gamma, Weibull, empirical).
- Small sample warning: some activities have fewer than 10 observations (e.g., `/dm/cylindrical_drill` appears in only 4 cases of WF_1106). Flag low-sample activities for empirical distribution or pooling with similar activities.

## 3. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | Primary extraction. 20 activities, 452 successful instances. Per-activity grouping with activity × resource split for `/ov/burn` (ov_1 vs ov_2) and `/mm` activities (mm_1 vs mm_2). |
| `inter-arrival-times-agent` | **YES** | Bursty arrival pattern requires compound modeling. 38 arrivals, 14 bursts. |
| `quantities-quality-agent` | **YES (quality only)** | No quantity extraction needed. Extract failure probabilities (9 failures) and validate early exit rates already in spec. |
| `distribution-fitting-agent` | **YES** | Fit distributions to all extracted service times and arrival parameters. |

### Deployment Order

1. **`durations-processing-times-agent`** — Extract service times first; this is the largest and most critical extraction.
2. **`inter-arrival-times-agent`** — Extract arrival pattern in parallel or immediately after.
3. **`quantities-quality-agent`** — Extract failure probabilities; low priority due to small sample (9 failures).
4. **`distribution-fitting-agent`** — Run last, after all raw parameter extractions are complete.

## 4. Data Requirements per Sub-Agent

### 4.1 durations-processing-times-agent

**Input:** `eventlog_cleaned.parquet` (1383 rows × 12 columns)

**Key columns:**
- `identifier:id` — to group lifecycle transitions into activity instances
- `lifecycle:transition` — to identify "start" and "complete" rows
- `time:timestamp` — start timestamp (on "start" row)
- `operation_end_time` — end timestamp (on "complete" row)
- `concept:name` — activity name
- `org:resource` — resource instance
- `lifecycle:state` — to filter out "failure" outcomes
- `process_model_id` — variant (for activity × resource grouping context)

**Output:** Service time samples per activity (or activity × resource), with count, mean, std, min, max.

### 4.2 inter-arrival-times-agent

**Input:** `eventlog_cleaned.parquet`

**Key columns:**
- `case` — to identify case boundaries
- `time:timestamp` — arrival time (first "scheduled" event per case)
- `lifecycle:transition` — to identify "scheduled" events

**Output:** Inter-arrival time series, burst identification, burst size distribution, gap distribution.

### 4.3 quantities-quality-agent

**Input:** `eventlog_cleaned.parquet`

**Key columns:**
- `identifier:id` — activity instance
- `lifecycle:state` — success/failure
- `response_status_code` — failure type (418/401)
- `concept:name` — activity name
- `case` — case ID (for early exit analysis)

**Output:** Failure rate per activity, failure type breakdown, early exit validation per variant.

### 4.4 distribution-fitting-agent

**Input:** Outputs from agents 1–3 (service time samples, inter-arrival samples, failure counts).

**Output:** Fitted distribution parameters (type, parameters, goodness-of-fit statistics) for each activity's service time and for arrival processes.

## 5. Special Considerations

### 5.1 Intra-Case Concurrency

5 overlapping activity pairs identified (e.g., `/hbw/store_empty_bucket` || `/ov/burn`, mean overlap 34.5 s). Service time extraction must use the lifecycle timestamps (start → complete) rather than inter-activity gaps, as overlapping activities would produce negative or misleading gap-based durations. The lifecycle layout handles this correctly.

### 5.2 Priority Queue at `hbw`

The `hbw` resource uses priority scheduling (priority order: `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`). This affects waiting times but not service times. Service time extraction is unaffected. The priority discipline is already captured in `control_policies`.

### 5.3 Low-Sample Activities

Some activities have very few observations:
- `/dm/cylindrical_drill`: ~4 instances (WF_1106 only)
- `/dm/lower`: ~5 instances (WF_102 only)
- `/pm/punch_gill`: ~5 instances (WF_104 only)
- `/pm/punch_recesses`: ~5 instances (WF_103 only)
- `/pm/punch_ribbing`: ~6 instances (WF_109 + WF_1107)
- `/mm/transport_from_to`: ~4 instances (WF_1107 only)
- `/ov/temper`: ~10 instances (WF_101/WF_103/WF_105/WF_109)

Flag these for empirical distribution or consider pooling with functionally similar activities (e.g., all `/pm/*` activities, all `/dm/*` activities) if distributions are statistically indistinguishable.

### 5.4 Early Exit Cases

24 of 38 cases exit before `/hbw/store`. Activities completed before the exit point are valid service time observations. Activities after the exit point are simply not observed — no imputation needed. The early exit probabilities are already in the variant spec and should be validated by the quality agent.

## 6. Summary

| Extraction | Status | Samples | Notes |
|---|---|---|---|
| Service times | Required | ~452 successful instances | Per activity, with activity × resource split for multi-resource activities |
| Inter-arrival times | Required | 38 arrivals, 14 bursts | Compound burst model |
| Quantities | Skipped | N/A | Single workpiece per case |
| Failure probabilities | Required | 9 failures | Rare events; empirical rates |
| Distribution fitting | Required | All above | Flag low-sample activities |
