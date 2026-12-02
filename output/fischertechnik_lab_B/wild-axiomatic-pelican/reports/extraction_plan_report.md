# Extraction Plan — fischertechnik_lab_B (run wild-axiomatic-pelican)

## 1. Data Basis

- Cleaned event log: 1,383 rows → 461 activity instances (3 lifecycle rows each: `scheduled` / `start` / `complete`), 38 cases, 20 activities, 15 resources, 9 variants, window 2021-06-30 15:24:34 → 17:03:37 UTC (5,943.7 s).
- Outcomes: 452 success / 9 failure (7 × HTTP 418, 2 × HTTP 401).
- Censoring: **none** — 0 right-censored, 0 left-censored. The 24 cases ending without `/hbw/store` are early exits (quality gate / abandonment), not truncation.
- Time semantics: service time = `operation_end_time` − `time:timestamp` on the `start` row; waiting time = `start.ts` − `scheduled.ts`; release time of a case = `scheduled.ts` of its first `/hbw/unload`.
- Spec sections to be filled by this extraction: `activities` (service times, failure probabilities) and `arrivals` (release process).

## 2. Extraction 1 — Service / Processing Times per Activity + Failure Probabilities

**Agent:** durations-processing-times-agent

### 2.1 Sample construction
- One observation per activity instance: service time from the `start` row (461 instances).
- **Include** all instances from early-exit cases (early exit does not censor completed service times).
- **Include** retry instances as independent observations (a retry is a new instance of the same case; up to 6 observed for `/vgr/pick_up_and_transport` on WF_101_13).
- **Exclude from duration fitting:**
  - The 9 failed instances (state `failure`, HTTP 418/401) — their durations are censored at failure, not processing times. They feed failure-probability estimation instead.
  - `/hw/human_review` (30 instances) — event-driven (green-button); 6 of 30 have zero observed service time. Not a duration-driven step; excluded from service-time distribution fitting. Report its zero-time fraction and the waiting-time distribution at `hw_1` as diagnostics only.

### 2.2 Grouping strategy
- **Primary: per activity** (19 duration-bearing activities after excluding `/hw/human_review`).
- **Secondary: per activity × resource** only where the topology indicates resource-specific behaviour:
  - The floor split (`_2` machines for early steps, `_1` machines after human review) implies different physical positions/distances — most relevant for `/vgr/pick_up_and_transport` (127 instances; vgr_2 = first transport, vgr_1 = later transports), `/ov/burn` (ov_1 vs ov_2), `/hbw/*` (hbw_1 vs hbw_2), `/wt/pick_up_and_transport`, `/mm/*`, `/sm/*`.
  - Rule: report the activity × resource split only where each cell has n ≥ 10; otherwise pool into the per-activity estimate and flag the cell as low-sample.
- **Tertiary: per activity × variant** only where variant parameters plausibly change duration (e.g. burn size/thickness in `parameters` for `/ov/burn`; transport positions for `/vgr/pick_up_and_transport`), again gated on n ≥ 10 per cell. With 38 cases and 9 variants, most variant cells will be too small — expect the per-activity estimate to be the deliverable for most activities.
- **Planned vs observed:** compare fitted means against `planned_operation_time` (constant per activity, 22 distinct values) as a sanity check; the observed distribution is the deliverable.

### 2.3 Failure probabilities per activity
- Estimate P(failure) per activity from `complete` rows with `lifecycle:state = 'failure'`, broken down by `response_status_code` (418 vs 401).
- 9 failures across 461 instances → most activities have 0 observed failures. Use a small-sample correction (Laplace smoothing / rule of three for upper bounds) and report point estimate + upper bound per activity.
- Retry/abandonment: model as a retry loop until success or abandonment; abandonment probability estimated from the 3 cases that abandoned after a failed attempt (1 after `/vgr/pick_up_and_transport` failure, 2 after `/hbw/unload` failure).

## 3. Extraction 2 — Arrival / Release Process

**Agent:** inter-arrival-times-agent

### 3.1 Sample construction
- Release time per case = `scheduled.ts` of the first `/hbw/unload` instance → 38 release times (all 38 cases, including early exits — release is unaffected by later exit).
- Release control verdict (topology): **open, bursty, two-regime** — no WIP cap, no completion trigger.

### 3.2 Burst segmentation and extraction
- Segment the 38 releases into bursts using an inter-release threshold between the two regimes (burst IAT mean 2.44 s / median 1.44 s vs gap IAT mean 394.7 s / median 294.1 s; ratio ≈ 161× — a threshold around 60–120 s cleanly separates them; the agent should verify the threshold against the actual IAT histogram).
- Extract three distributions:
  1. **Burst size** — 14 bursts, sizes 1–9, mean 2.7.
  2. **Intra-burst inter-release time** — 38 − 14 = 24 observations, mean ≈ 2.44 s.
  3. **Inter-burst gap** — 13 gaps, mean ≈ 394.7 s, median ≈ 294.1 s.
- **Representation:** a two-regime burst/gap process (burst size + intra-burst IAT + gap). **Never** the mixed mean IAT (140.3 s) — it is a meaningless blend of the two regimes.
- Small-sample caveat: 14 bursts / 13 gaps / 24 intra-burst IATs — fits will be coarse; prefer empirical (ECDF) or simple parametric forms (e.g. geometric/Poisson for burst size, exponential/lognormal for gaps) with fit diagnostics.

## 4. Extraction 3 — Quantity / Quality Statistics

**Agent:** quantities-quality-agent

- **Variant mix:** from all 38 released cases (early exits included — exit does not change the variant): WF_101 15.8%, WF_102 13.2%, WF_103 13.2%, WF_104 13.2%, WF_105 10.5%, WF_109 10.5%, WF_1106 10.5%, WF_108 7.9%, WF_1107 5.3%.
- **Quality-gate / early-exit rates:** overall 24/38 = 63%. Per variant: P(early exit) and the exit point distribution (dominantly after successful `/hw/human_review` — 14 cases; plus `/sm/sort` 2, `/ov/burn` 1, `/dm/cylindrical_drill` 1, after-failure abandonment 3). These feed the per-variant `early_exit_probability` / `early_exit_after` fields already in the spec; the agent re-verifies them against the raw log.
- **Failure counts:** 9 failures by activity and by status code (7 × 418, 2 × 401) — cross-check with Extraction 1.
- **No quantity columns exist** (each case is a single part; no batch-size or output-quantity field in the log) — quantity statistics reduce to case counts and variant mix.
- **Routing detail:** `/hbw/store_empty_bucket` presence probability for WF_102/WF_104 (50% in complete cases) — re-verify for the spec's step probabilities.

## 5. Extraction 4 — Distribution-Fitting Review

**Agent:** distribution-fitting-agent (runs after 1–3)

- Review every fitted distribution from the three extraction agents:
  - 19 per-activity service-time distributions (+ any activity × resource / activity × variant splits that passed the n ≥ 10 gate).
  - Burst size, intra-burst IAT, inter-burst gap.
  - Failure probabilities (point + upper bound).
- Checks: fit quality (KS / AIC or equivalent), small-sample handling (many activities have n < 30 — recommend empirical/ECDF or conservative parametric forms where n is low), zero/near-zero durations (human review already excluded; flag any other near-zero clusters), and consistency of fitted means vs `planned_operation_time`.
- Deliverable: final distribution parameters (or ECDF tables) per activity for the `activities` spec section, and the burst/gap process parameters for the `arrivals` spec section.

## 6. Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | 461 instances with full start/end lifecycle; 19 duration-bearing activities; per-activity primary, per-activity × resource/variant where n ≥ 10; excludes 9 failed instances and event-driven `/hw/human_review`; also estimates per-activity failure probabilities (418/401) and retry-abandonment probability. |
| inter-arrival-times-agent | **Yes** | 38 case releases, open and bursty (14 bursts, mean size 2.7, burst IAT ≈ 2.44 s, gap ≈ 394.7 s); extract burst size + intra-burst IAT + inter-burst gap as a two-regime process. |
| quantities-quality-agent | **Yes** | Variant mix (9 variants, 38 cases), per-variant early-exit / quality-gate rejection rates (63% overall), failure counts by status code, `store_empty_bucket` presence probability. No quantity columns exist, so scope is mix + quality. |
| distribution-fitting-agent | **Yes** | Mandatory review step after extraction: fit diagnostics, small-sample handling (n < 30 for many activities; 14 bursts / 13 gaps), parametric-vs-empirical choice, planned-vs-observed sanity check. |

## 7. Exclusions & Edge Cases (summary)

| Item | Treatment |
|---|---|
| 9 failed instances (418/401) | Excluded from duration fitting; used for per-activity failure probabilities and retry/abandonment model. |
| `/hw/human_review` (30 instances, 6 zero-time) | Excluded from duration fitting; event-driven step; report zero-time fraction + hw_1 waiting times as diagnostics. |
| 24 early-exit cases | **Included** in arrival and service-time estimation; excluded from routing/sequence estimation (per topology verdict). |
| Right/left-censored cases | None — no case-level censoring exclusions needed. |
| Retry instances | Included as independent duration observations; retry loop + abandonment probability estimated separately. |
| `complete_service_time` column | Not used (unreliable for 43/461 instances); all durations recomputed from timestamps. |

## 8. Assumptions Made in This Plan

1. Service time is computed from the `start` row (`operation_end_time` − `time:timestamp`), per the confirmed log schema.
2. Failed-instance durations are censored and excluded from processing-time fitting (failure time ≠ processing time).
3. The burst/gap threshold for release segmentation is set by the agent from the IAT histogram (expected ≈ 60–120 s, well inside the 2.44 s vs 394.7 s bimodality).
4. Variant mix is estimated from all 38 released cases (early exits do not change variant), consistent with the topology report's mix table.
5. Per-activity × resource and × variant splits are reported only with n ≥ 10 per cell; otherwise pooled per-activity estimates are used.
6. Failure probabilities use small-sample correction (Laplace / rule of three) given 9 failures over 461 instances.
