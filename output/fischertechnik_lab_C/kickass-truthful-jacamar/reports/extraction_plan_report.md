# Extraction Plan Report — fischertechnik_lab_C

**Basis:** `work_files/eventlog_cleaned.parquet` (1,137 rows × 12 cols; 379 activity instances, 37 cases, 21 activities, 15 resources; window 2021-07-01 18:48:23 → 20:19:24 UTC, 5,461.5 s).
**Spec status:** `log_schema`, `window`, `resources`, `variants`, `control_policies`, `initial_state`, `assumptions` are written. `activities` and `arrivals` are **not yet populated** — this plan drives their creation in Phase 4.
**Censoring:** 0 right-censored, 0 left-censored cases; WIP at t0 = 0. **No cases are excluded from estimation.**

---

## 1. Parameter Extractions Needed

### 1.1 Service times per activity (→ spec `activities`)

- **Definition (authoritative):** service time = `operation_end_time` − `time:timestamp` on the `start` row of each instance (3-row lifecycle layout linked by `identifier:id`). `complete_service_time` (scheduled → complete) is **not** used — it includes queueing delay. `planned_operation_time` is the nominal duration; it is used only as a sanity benchmark, never as an observed value.
- **Grouping strategy:**
  - **Per activity × resource** for the 8 activities that run on two machines (topology shows resource-specific splits): `/vgr/pick_up_and_transport` (vgr_1: 68, vgr_2: 36), `/ov/burn` (ov_1: 14, ov_2: 18), `/mm/deburr` (mm_1: 14, mm_2: 5), `/mm/mill` (mm_1: 7, mm_2: 4), `/mm/transport_from_to` (mm_1: 1, mm_2: 2), `/wt/pick_up_and_transport` (wt_1: 14, wt_2: 15), `/sm/sort` (sm_1: 6, sm_2: 7), `/sm/transport` (sm_1: 9, sm_2: 10).
  - **Per activity** for the 13 single-machine activities: `/hbw/unload`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`, `/hbw/store`, `/ov/temper`, `/mm/drill`, `/dm/drill`, `/dm/cylindrical_drill`, `/dm/lower`, `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing`, `/hw/human_review`.
  - **Per-variant cross-check** (routing differs across the 9 variants): for every activity appearing in ≥2 variants, report the service-time distribution split by `process_model_id`. If a variant split shows a materially different distribution (e.g. `/vgr/pick_up_and_transport` on vgr_2, `/ov/burn`, `/sm/sort`, `/mm/deburr`), the spec `activities` entry is split per variant; otherwise one entry per activity(×resource) with a note.
- **Failure probabilities per activity:** extract per-activity failure counts/rates from `lifecycle:state` on `complete` rows, with `response_status_code` breakdown (418 precondition not met, 401 not authorised). Observed: 5/379 failures — 2× `/hbw/unload` (401), 3× `/vgr/pick_up_and_transport` (418). All 5 are terminal (no retry instance follows in-window), so per the topology decision **no retry mechanism is modelled**; failures are subsumed by the per-variant early-exit probabilities already in spec `variants`. The per-activity rates are extracted for reporting/validation, not as separate model parameters.
- **Exclusions from service-time fitting:**
  - The **5 failed instances** (0 s service time — immediate rejection, no service performed).
  - The **2 zero-time `/hw/human_review` instances** (0 s, state success — likely an instant pass path). Excluded from the human_review fit; the agent must flag them so the model can decide between a mixture (instant vs. timed review) and a single distribution over the remaining 15 instances.
  - No censored cases to exclude (none exist).
- **Also extracted (for validation, not as parameters):** queueing delay = `time:timestamp`(start row) − `time:timestamp`(scheduled row), per activity — used to check the model's emergent waits (notably `/hbw/unload`, observed mean 465 s) against the hbw priority-queue policy.

### 1.2 Arrival / release process (→ spec `arrivals`)

- **Release time of a case** = `time:timestamp` of its first `scheduled` row (37 releases).
- **Observed structure (topology, to be re-derived and confirmed by the agent):** open, bursty releases — 12 bursts, sizes [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] (mean 3.08); inter-burst gaps mean 418.8 s (median 416.8, min 33.3, max 989.3); intra-burst spacing mean 1.97 s (median 1.08).
- **Extraction:**
  1. Sort the 37 release times; compute the 36 consecutive spacings.
  2. **Burst segmentation:** classify a spacing as intra-burst if < 10 s, else as an inter-burst gap (observed separation is clean: max intra-burst spacing ≪ min inter-burst gap 33.3 s). Verify the segmentation reproduces 12 bursts; if not, adjust the threshold and log the decision.
  3. Extract three samples: **11 inter-burst gaps**, **26 intra-burst inter-arrival times**, **12 burst sizes**.
- **Fitting targets:** continuous distribution for the gap process; continuous distribution for intra-burst IAT; discrete distribution for burst size (e.g. geometric / negative binomial).
- **Explicitly not extracted:** the mixed mean IAT (≈129 s) — it conflates gaps and intra-burst spacing and must never be used as the arrival parameter.

### 1.3 Quantities / quality statistics

- **Failure rates:** overall (5/379), per activity, per variant, with status-code split (418 vs 401).
- **Early-exit rates per variant:** recompute from case-level outcomes (last instance of each case; 24/37 cases end mid-process) and cross-check against the values already in spec `variants` (`early_exit_probability`, `early_exit_after`). Flag any discrepancy. Note the small-sample caveat (1–3 exits per variant; WF_104 degenerate — no complete case).
- **Throughput:** 13 completed cases in 5,461.5 s (≈ 0.85 cases/h); completed vs. exited per variant; time-avg WIP 6.07, max WIP 9.
- **Variant mix:** released-case counts per variant (basis of the spec `variants` probabilities).

### 1.4 Distribution review (always)

- For every continuous sample (service times per activity×resource, inter-burst gaps, intra-burst IATs) and the discrete burst-size sample: fit candidate families, report fit statistics, select the best-supported distribution, and record the chosen parameters.
- Small samples (e.g. `/mm/transport_from_to` n=3, `/pm/punch_recesses` n=2, `/pm/punch_ribbing` n=2, `/dm/cylindrical_drill` n=2) get a **low-confidence flag**; for n < 5 the plan is to fall back to a fixed duration = sample mean (or `planned_operation_time` if the sample is degenerate) and log the decision.

---

## 2. Sub-Agent Task Descriptions

### 2.1 durations-processing-times-agent
**Task:** Compute observed service times for all 21 activities. For each instance, take the `start` row (lifecycle:transition = `start`) and compute `operation_end_time` − `time:timestamp`. Group by activity × resource for the 8 dual-machine activities listed in §1.1; by activity for the 13 single-machine activities. Produce per group: n, mean, median, p10/p90, min/max, and a per-variant breakdown for activities appearing in ≥2 variants. **Data slice:** all 379 instances with a `complete` row; **exclude** the 5 failed instances (state = `failure`, 0 s) and the 2 zero-time `/hw/human_review` instances from fitting (report them separately). Compare each group's mean against `planned_operation_time` and report deviations. Also compute per-activity queueing delay (start-row timestamp − scheduled-row timestamp) for validation only.

### 2.2 inter-arrival-times-agent
**Task:** Extract the release process. For each of the 37 cases, take the `time:timestamp` of its first `scheduled` row (case release time). Sort, compute the 36 consecutive spacings, segment into bursts using the 10 s intra/inter threshold (verify 12 bursts; adjust and log if needed). Output: the 11 inter-burst gap values, the 26 intra-burst IAT values, and the 12 burst sizes, each with summary statistics. **Data slice:** first `scheduled` row per case only (37 rows); no exclusions (no censored cases). Do **not** report the mixed mean IAT as a parameter.

### 2.3 quantities-quality-agent
**Task:** Compute quality and quantity statistics. (a) Failure rates: overall, per activity, per variant, split by `response_status_code` (418/401), from `lifecycle:state` on `complete` rows. (b) Early exits: for each case identify the last instance; classify the case as completed (reached `/hbw/store`) or early-exited; per variant compute exit rate, exit points (after which activity / step index), and cross-check against spec `variants` `early_exit_probability` / `early_exit_after`. (c) Throughput: completed cases per hour, per-variant completion counts, WIP over time (max, time-average). **Data slice:** all 1,137 rows / 379 instances / 37 cases; no exclusions.

### 2.4 distribution-fitting-agent
**Task:** Fit distributions to all extracted samples and select parameters for the spec. Inputs: (a) service-time samples per activity×resource (and per activity) from the durations agent, with the 7 zero-time instances already excluded; (b) inter-burst gaps, intra-burst IATs, and burst sizes from the arrival agent. Candidate families: lognormal, gamma, Weibull, exponential for continuous samples; geometric / negative binomial for burst size. Report per sample: candidate fits, KS statistic and AIC, selected distribution with parameters, and a low-confidence flag for n < 5 (fallback: fixed duration = sample mean, logged). **Data slice:** the sample files produced by the other three agents (no raw-log access needed).

---

## 3. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | Service times exist (start/end rows present for all 379 instances); needed for spec `activities` across 21 activities, 8 of which need per-machine splits. |
| inter-arrival-times-agent | **Yes** | Release process is bursty (12 bursts, gap ≈ 419 s, intra-burst ≈ 2 s); gap process, intra-burst IAT, and burst size must be extracted separately for spec `arrivals`. |
| quantities-quality-agent | **Yes** | Failure columns (state, status code) and case-level outcomes exist; failure rates, per-variant early-exit rates, and throughput are required and must cross-check spec `variants`. |
| distribution-fitting-agent | **Yes** | All extracted samples (service times, gaps, intra-burst IATs, burst sizes) need distribution selection and parameter estimation for the spec. |

**Execution order:** durations, inter-arrival, and quantities agents run in parallel on the cleaned log; distribution-fitting-agent runs after them on their sample outputs.

## 4. Decisions & Assumptions (logged)

1. Service time measured from the `start` row only; `complete_service_time` (queue-inclusive) and `planned_operation_time` (nominal) are never used as observed durations.
2. The 5 failed instances and 2 zero-time human_review instances are excluded from service-time fitting; the human_review zero-time cases are flagged for a possible instant-pass mixture.
3. No retry mechanism is extracted (none observed in-window); per-activity failure rates are reported but subsumed by per-variant early-exit probabilities.
4. Burst segmentation threshold = 10 s (clean separation: max intra-burst ≪ min inter-burst gap 33.3 s); the arrival agent must verify it reproduces 12 bursts.
5. Per-variant service-time splits are a cross-check, not the default grouping; spec `activities` entries split per variant only where the data shows a material variant effect.
6. Samples with n < 5 fall back to fixed duration = sample mean, flagged low-confidence (affects `/mm/transport_from_to`, `/pm/punch_recesses`, `/pm/punch_ribbing`, `/dm/cylindrical_drill`).
7. Queueing delays are extracted for validation only — they are emergent in the model (hbw priority queue, FIFO elsewhere), not input parameters.
