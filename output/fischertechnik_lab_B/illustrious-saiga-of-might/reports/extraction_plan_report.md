# Extraction Plan Report — Fischertechnik Lab B (Phase 3)

**Inputs:** `eventlog_cleaned.parquet` (461 instances, 38 cases, 20 activities, 15 resources / 9 classes, 9 variants; window 5,943.7 s), column_mapping_report, topology_report, spec (variants, control_policies, initial_state).

**Service-time semantics:** `actual_duration = operation_end_time(complete row) − time:timestamp(start row)` — 461/461 non-negative (mean 32.7 s, median 33.8 s, max 219.8 s).

**Censoring / exclusions:** 0 left-censored, 0 right-censored, `excluded_from_estimation` empty → **no cases are excluded** from any extraction. The 3 failure-terminated cases (WF_102_16, WF_102_17, WF_104_9) are included in arrivals (real system inputs) and their durations are included in service-time samples.

---

## 1. Extraction Items

### E1 — Actual service times (per activity, with resource split where justified)
- **Base granularity: activity × resource.** Routing is deterministic per (variant, step-position), so every activity–resource combination is a stable, repeatable unit.
- **High-volume dual-resource activities — split only where the difference is real and measurable:** run a resource-difference test (e.g., two-sample test + effect size) for:
  - `/vgr/pick_up_and_transport` (vgr_1: 85, vgr_2: 42)
  - `/hbw/store_empty_bucket` (hbw_2: 36, hbw_1: 1)
  - `/ov/burn` (ov_1: 21, ov_2: 12)
  - `/mm/mill` (mm_1: 15, mm_2: 4)
  - `/mm/deburr` (mm_1: 21, mm_2: 4)
  - `/wt/pick_up_and_transport` (wt_1: 27, wt_2: 14)
  - `/sm/sort` (sm_1: 10, sm_2: 6)
  - `/sm/transport` (sm_1: 13, sm_2: 8)
  Keep the activity × resource split only where the difference is statistically significant **and** practically meaningful (assumed criterion: non-overlapping 95% CIs and >10% relative mean difference); otherwise report a single activity-level estimate.
- **Low-sample combinations (assumed threshold n < 10): pool within resource class** (i.e., collapse to the activity level across resources of the same class). Affected: `/mm/mill@mm_2` (4), `/mm/deburr@mm_2` (4), `/mm/drill@mm_2` (7), `/mm/transport_from_to@mm_1` (1) + `@mm_2` (2), `/dm/cylindrical_drill@dm_2` (4), `/dm/lower@dm_2` (4), `/pm/punch_gill@pm_1` (3), `/pm/punch_recesses@pm_1` (5), `/pm/punch_ribbing@pm_1` (5), `/hbw/store_empty_bucket@hbw_1` (1).
- **Single-resource activities** (activity level = activity × resource level, no pooling): `/hbw/unload` (38), `/hbw/store` (14), `/hbw/get_empty_bucket` (15), `/ov/temper` (14), `/hw/human_review` (30).
- **All 461 instances included**, including the 9 failed attempts (a failed attempt is a real processing time; the failure itself is captured by E3). Failed-attempt durations are reported separately for transparency.

### E2 — Planned durations (separate set, for comparison/validation)
- Parse `planned_operation_time` to seconds (22 distinct values, 5–222 s).
- Extract per activity; check whether the planned value varies by resource for the same activity — if so, extract per activity × resource.
- **Purpose: validation only** (planned-vs-actual ratio and bias per activity). Not a simulation input; the simulation uses the actual-duration distributions from E1.

### E3 — Failure and rework parameters (explicit, not deferred to manual modeling)
- **Failure probability per activity** from all 9 failed instances. Topology attributes 7 (4× `/wt/pick_up_and_transport` retries, 1× `/vgr/pick_up_and_transport`, 2× `/hbw/unload`); the agent must attribute the remaining 2 and report the full per-activity table.
- **Zero-failure activities:** pooled resource-class rate with Laplace smoothing (assumed; flagged as small-sample).
- **Retry delay:** time from failed completion to retry start on the same resource. 4 observed retry events (WF_104_8 ×2, WF_109_6, WF_1107_7); all observed retries succeeded → retry success probability = 1.0 (flagged, n=4).
- The 3 failure-terminated cases are **not** rework — they are covered by the per-variant early-exit parameters already in the spec.

### E4 — Arrival process (two-regime burst/gap, NOT Poisson)
- **Use ALL 38 case releases**, including the 3 failure-only cases — arrivals are real system inputs.
- The agent re-derives the burst segmentation from raw release (`scheduled`) timestamps and verifies the topology's segmentation:
  - **Burst IATs** (within burst): 14 bursts, mean 2.4 s, cv 0.98.
  - **Gap IATs** (between bursts): mean 394.7 s, cv 0.91, max 1,337 s.
  - **Burst sizes:** 14 observations, range 1–9, mean 2.7.
- 37 IATs from 38 releases (first release at t0 = window start). Do not use the mixed mean IAT (140.3 s) and do not drop gaps as outliers.

### E5 — Distribution fitting and review
- Fit distributions to: service times (per final E1 grouping), burst IATs, gap IATs, burst sizes, retry delays.
- **Small-sample caution:** 14 gaps, 14 burst sizes, 4 retry delays → prefer empirical/nonparametric or simple parametric fits with goodness-of-fit checks; flag every fit with n < 15 as provisional.

---

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | Start/end exist for 461/461 instances. Extracts E1 (actual service times with the split/pool rules), E2 (planned durations as a separate validation set), E3 (failure probabilities + retry delays). |
| inter-arrival-times-agent | **Yes** | 38 releases with a confirmed two-regime burst/gap structure (14 bursts, size ≤9, gaps up to 1,337 s). Extracts E4 (burst IATs, gap IATs, burst sizes) using all 38 cases. |
| quantities-quality-agent | **No** | No quantity or quality columns exist in the log (no batch sizes, defect counts, or quality states); success/failure is fully covered by E3. |
| distribution-fitting-agent | **Yes** | Fits and validates distributions for all extracted samples (E5). Runs **after** the durations and inter-arrival agents, which produce the samples. |

**Execution order:** durations-processing-times-agent ∥ inter-arrival-times-agent (independent) → distribution-fitting-agent.

---

## 3. What Is Skipped and Why

- **Queueing delay as a parameter — skipped.** Waiting is emergent in the model (hbw priority queue, vgr FIFO, 4 concurrent step pairs); the waiting-time decomposition from the topology is used for validation only.
- **Per-variant service times — skipped.** Resource assignment is deterministic per (variant, position); activity × resource is the correct granularity, and there is no evidence of variant-specific duration effects beyond the resource.
- **`complete_service_time` and the 10 other dropped columns — skipped** (already excluded in Phase 1 as redundant/documentation-only).
- **Case exclusions — none.** No censoring at either window edge; failure-terminated cases are real behavior, not artifacts.

---

## 4. Assumptions (autonomous mode)

1. Low-sample threshold: **n < 10** per activity × resource → pool within resource class.
2. "Real and measurable" resource difference: statistically significant (non-overlapping 95% CIs) **and** >10% relative mean difference; the agent reports both statistics and the split decision follows this rule.
3. Failed attempts are **included** in service-time samples (their durations are real processing times).
4. Zero-failure activities get a pooled, Laplace-smoothed class-level failure rate rather than 0.
5. Retry success probability = 1.0 (4/4 observed), flagged as small-sample.
6. First arrival at t0; IATs computed from consecutive `scheduled` timestamps.

---

## 5. QUESTIONS FOR USER

1. Is **n < 10** acceptable as the low-sample threshold for pooling within resource class?
2. Confirm the "real and measurable" criterion for splitting high-volume activities by resource (statistical significance + >10% relative mean difference).
3. Failed attempts included in service-time samples (assumed yes) — or should failed-attempt durations be excluded from the duration distributions?
4. Zero-failure activities: pooled smoothed failure rate (assumed) or literal zero probability?
5. The topology's open questions (hbw priority vs case_age; WF_1106/1107 sub-variant split; WF_103/1109 terminal steps) do **not** change this extraction set — all observed activity × resource combinations are covered either way — but please confirm the sub-variant decision does not require separate duration parameters for the same activity on the same resource.
