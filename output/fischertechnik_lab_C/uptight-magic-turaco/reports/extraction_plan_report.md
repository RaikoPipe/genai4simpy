# Extraction Plan Report — Fischertechnik Lab C

## 1. Required Parameter Extractions

| Parameter | Needed? | Source Columns | Notes |
|---|---|---|---|
| Service times (per activity) | **YES** | `time:timestamp` (start row), `operation_end_time` (complete row) | 374 successful completions available |
| Inter-arrival times | **YES** | `time:timestamp` on `scheduled` rows of first activity per case | Bursty pattern: 12 bursts, size ~3 |
| Quantities / batch sizes | **NO** | — | No quantity columns in cleaned data |
| Quality / defect rates | **NO** | — | No quality metrics; failures are operational (1.3%) |
| Failure probabilities | **Embedded** | `lifecycle:state` on `complete` rows | 5 failures / 379 instances (1.3%); modelled as retries |
| Distribution fitting | **YES** | Derived from service times + inter-arrival times | Required for stochastic simulation |

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | Extract observed service times for all 21 activities from successful completions |
| `inter-arrival-times-agent` | **YES** | Extract case arrival times to characterise bursty release pattern |
| `quantities-quality-agent` | **NO** | No quantity or quality columns exist in the event log |
| `distribution-fitting-agent` | **YES** | Fit probability distributions to extracted service times and inter-arrival times |

**Execution order:**
1. `durations-processing-times-agent` and `inter-arrival-times-agent` — **parallel** (independent)
2. `distribution-fitting-agent` — **after both** upstream agents complete

## 3. Task Descriptions

### 3.1 durations-processing-times-agent

**Objective:** Extract observed service durations for every activity instance that completed successfully.

**Method:**
- Join `start` and `complete` rows by `identifier:id`.
- Compute service time = `operation_end_time` (complete row) − `time:timestamp` (start row).
- Exclude failed instances (`lifecycle:state` = `failure` on the `complete` row; 5 of 379).
- Exclude `planned_operation_time` from estimation (it is a nominal reference, not observed).

**Grouping strategy:**
- **Primary:** Group by `concept:name` (activity name). Most activities map to a single resource in the routing (e.g., `/ov/burn` → `ov_1` or `ov_2` depending on variant), so activity-level grouping captures resource-specific behaviour implicitly.
- **Secondary (where needed):** For `/vgr/pick_up_and_transport`, which executes on both `vgr_1` and `vgr_2` across shop floors, also provide a breakdown by `org:resource` to detect any shop-floor-specific duration differences.
- Do **not** group by variant unless variance across variants is large relative to within-activity variance (to be assessed during fitting).

**Censoring / exclusions:**
- Use all 374 successful completions, including those from the 24 early-exit cases (individual activity durations are fully observed even if the case did not finish).
- Exclude the 5 failed completions from service time estimation.
- No right-censored or left-censored instances (observation window covers all activity executions).

**Output:** One service-time sample per activity (and per activity×resource for `/vgr/pick_up_and_transport`), with count, mean, std, min, max.

### 3.2 inter-arrival-times-agent

**Objective:** Extract inter-arrival times between case releases to characterise the bursty arrival process.

**Method:**
- Identify the first `scheduled` event of each case (activity = `/hbw/unload`).
- Sort cases by their arrival timestamp.
- Compute consecutive differences as inter-arrival times (36 IATs from 37 cases).

**Grouping strategy:**
- Single pool of all 37 cases (variant mix is handled separately in the spec).
- Characterise the bimodal structure: within-burst IAT (~2 s) vs between-burst gap IAT (~419 s).

**Censoring / exclusions:**
- No censoring: all 37 case arrivals are fully observed within the window.
- Use all cases regardless of early exit (arrival is independent of completion).

**Output:** 36 inter-arrival times with summary statistics; identification of burst boundaries for a compound arrival model.

### 3.3 distribution-fitting-agent

**Objective:** Fit probability distributions to the extracted service times and inter-arrival times.

**Method:**
- For each activity's service-time sample, fit candidate distributions (e.g., exponential, lognormal, gamma, normal) and select the best via AIC/BIC and goodness-of-fit tests (KS, AD).
- For inter-arrival times, fit a compound model: a Poisson/clustering process for bursts + exponential for within-burst spacing + a gap distribution for between-burst intervals.
- Report fitted parameters, selected distribution, and goodness-of-fit metrics.

**Input:** Service-time samples from `durations-processing-times-agent`; IAT samples from `inter-arrival-times-agent`.

**Output:** Per-activity distribution family + parameters; arrival process model specification.

## 4. Cases to Exclude and What to Skip

| Item | Action | Rationale |
|---|---|---|
| 5 failed activity instances | **Exclude** from service time estimation | `lifecycle:state` = `failure`; duration may not represent normal processing |
| 24 early-exit cases | **Include** for service times; **Include** for arrivals | Individual activity durations are fully observed; arrivals are independent of completion |
| WF_104 (no complete cases) | **Include** partial activity durations | 23-step partial sequence provides valid service-time samples for activities it reached |
| `planned_operation_time` | **Skip** for estimation | Nominal reference value, not observed duration |
| `complete_service_time` | **Skip** | Includes queueing delay; not a pure service time |
| `response_status_code` | **Skip** | Dropped during cleaning; failure detail not needed for duration estimation |
| `human_workstation_green_button_pressed` | **Skip** | Sparse (51 non-null), not simulation-relevant |

## 5. Summary

This plan deploys **3 of 4** extraction sub-agents. Service times are extracted per activity from 374 successful completions, with a resource-level split for the shared `/vgr/pick_up_and_transport` activity. Inter-arrival times characterise the bursty release pattern (12 bursts, 37 cases). Distribution fitting follows both extractions to produce stochastic parameters for the SimPy model. No quantity or quality extraction is needed.
