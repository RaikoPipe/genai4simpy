# Extraction Plan — Fischertechnik Lab C (Phase 3 → Phase 4)

**Basis:** `eventlog_cleaned.parquet` (1,137 rows = 379 activity instances × 3 lifecycle rows; 37 cases; 21 activities; 15 resources; 9 variants; window 5,461.5 s, 2021-07-01 18:48:23 → 20:19:24 UTC). All 379 instances have complete `scheduled`/`start`/`complete` rows; `end_missing = 0`.

---

## 1. Parameter Extractions Needed

### 1.1 Service times per activity — YES (primary extraction)

- **Definition (fixed):** service time = `operation_end_time` − `time:timestamp` on the **`start` row** of each instance. `complete_service_time` (scheduled → complete) is **not** a service time — it includes queueing and is used only as a validation target. `planned_operation_time` is the nominal duration (constant per activity) — used as a sanity-check prior, never as an observed value.
- **Grouping strategy:**
  - **Level 1 — per activity** (all 21 activities): the base estimate for every activity.
  - **Level 2 — per activity × resource**, only for the 8 activities the topology shows running on **both** machines of a class (resource-specific behaviour is plausible there):
    | Activity | Resources |
    |---|---|
    | `/vgr/pick_up_and_transport` | vgr_1, vgr_2 |
    | `/ov/burn` | ov_1, ov_2 |
    | `/mm/mill` | mm_1, mm_2 |
    | `/mm/deburr` | mm_1, mm_2 |
    | `/mm/transport_from_to` | mm_1, mm_2 |
    | `/sm/sort` | sm_1, sm_2 |
    | `/sm/transport` | sm_1, sm_2 |
    | `/wt/pick_up_and_transport` | wt_1, wt_2 |
  - All other activities are deterministically bound to a single resource (share 1.0 in the spec), so per-activity = per-resource for them; no Level-2 split.
- **Sample-size rule:** a Level-2 cell is reported only if n ≥ 10; otherwise fall back to the Level-1 (activity) estimate and flag the cell as low-confidence. Overall n per activity ranges roughly 2 (e.g. `/pm/*`, `/dm/lower`) to ~104 (`/vgr/pick_up_and_transport`), so several activities will rely on small-n handling (see §1.4).
- **Exclusions from service-time fitting:**
  - The **5 failed instances** (3× HTTP 418 precondition-not-met, 2× HTTP 401 not-authorised) are **excluded** from service-time distributions — their durations measure time-to-failure, not processing time. They are used only for failure-rate estimation (§1.2).
  - **Retries are included**: each successful retry is a normal new instance and contributes a regular service-time observation (matches the log's retry-as-new-instance semantics).
  - **No censored cases to exclude**: `detect_censoring` found 0 right- and 0 left-censored cases; the 24 interior early exits are scrap/abandonment, not truncation, and their completed steps are valid observations.
- **Queue times are NOT extracted as parameters.** Waiting (mean 53.3 s; hbw mean 177.9 s, p90 643.4 s) is emergent from resource contention + the hbw priority queue / vgr FIFO queue already fixed in `control_policies`. The hbw "extraneous" wait share (50%) is a **Phase-5 validation target**, not an input.

### 1.2 Failure probabilities per activity — YES (secondary extraction)

- Extract per-activity failure counts and rates from the 5 failed instances (374/379 success overall ≈ 1.3%).
- Expected locations (to be confirmed by the agent from `response_status_code` on `complete` rows): `/hbw/unload` (2 failures — the two WF_101 cases that exit at step 0) and `/vgr/pick_up_and_transport` (3 failures — the WF_104_18 retry chain).
- With only 5 failures, report **counts + rates with uncertainty**, not point estimates. Modelling intent: small per-attempt failure probability on the affected activities, with automatic retry as a new instance (matching the log). Activities with 0 observed failures get rate 0 (no invented failures).
- Do **not** split failure rates by resource (n too small); activity level only.

### 1.3 Arrival / release process — YES

- **Process shape (fixed by topology):** OPEN release with **bursty arrivals** — 37 releases in **12 bursts** (mean size 3.08), within-burst IAT mean 1.97 s (median 1.08 s), inter-burst gap IAT mean 418.8 s (median 416.8 s), gap-to-burst ratio ≈ 212. No WIP cap, no completion-triggered release.
- **Extract (three components, not the mixed mean IAT of 129.3 s, which would understate idle gaps):**
  1. **Burst size** distribution (12 observations: 9,1,5,5,2,2,2,1,1,5,1,3).
  2. **Within-burst IAT** (25 observations).
  3. **Inter-burst gap IAT** (11 observations).
- **Variant mix:** confirm the 9-variant release mix already in the spec (WF_1106 0.162, WF_102 0.135, WF_103 0.135, WF_101 0.108, WF_105 0.108, WF_1107 0.108, WF_104 0.081, WF_108 0.081, WF_109 0.081) from all 37 released cases. **No per-variant arrival process** — 37 releases is far too few to split across 9 variants, and no evidence of variant-specific release timing.
- First release coincides with window start (t0); initial WIP = 0, so the arrival process is the sole case source.

### 1.4 Quantities / quality statistics — NOT NEEDED

- The log contains **no quantity or quality outcome columns**. `parameters` is a nested routing/positioning dict (start/end positions, slot, quantity flag, NFC flag) — an input parameter, not an outcome; `human_workstation_green_button_pressed` was dropped in Phase 1 as sparse and not needed. Nothing to extract.

### 1.5 Distribution review — YES

- Fit candidate distributions to: (a) service times per activity (and per activity × resource where n ≥ 10), (b) per-attempt failure indicators (Bernoulli), (c) the three arrival components (burst size, burst IAT, gap IAT).
- **Small-sample policy:** for cells with n < 10, prefer a simple parametric family (e.g. lognormal/gamma for durations, geometric/negative-binomial for burst size, exponential for IATs) with parameters floored at the observed minimum, and flag the estimate as low-confidence; report empirical CDF alongside. Compare fitted means against `planned_operation_time` (nominal) as a plausibility check — large deviations should be reported, not silently corrected.
- Deliverable: one recommended distribution + parameters + fit statistic per extraction cell, plus the fallback rule applied.

---

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | **YES** | 379 instances with complete start/end. Scope: service times per activity (21) + per activity × resource for the 8 dual-machine activities (§1.1); per-activity failure counts/rates from the 5 failed instances (§1.2). Exclude the 5 failed instances from duration fitting; include retries; no censored cases to drop. |
| **inter-arrival-times-agent** | **YES** | 37 releases, bursty open release. Scope: burst size, within-burst IAT, inter-burst gap IAT (§1.3); confirm 9-variant release mix. No per-variant arrival modelling. |
| **quantities-quality-agent** | **NO** | No quantity or quality outcome columns exist in the log (see §1.4); nothing to extract. |
| **distribution-fitting-agent** | **YES** | Scope: fit distributions to all extracted samples (service times, failure indicators, arrival components) with the small-sample policy of §1.5; plausibility check against `planned_operation_time`; flag low-confidence cells. |

**Execution order:** durations + inter-arrival agents in parallel (independent inputs) → distribution-fitting agent on their outputs.

---

## 3. Decisions & Assumptions (autonomous run)

1. **Failed instances excluded from service-time fitting, retained for failure rates.** Their durations are time-to-failure, not processing time; mixing them would bias the duration distribution low.
2. **Retries included as normal observations** (new instances in the log; no deduplication), consistent with the spec assumption.
3. **No censored cases exist**, so no case-level exclusions are needed; the 24 early-exit cases contribute all their completed steps.
4. **Level-2 (activity × resource) splits limited to the 8 dual-machine activities** identified in the topology; single-resource activities get no split. Cells with n < 10 fall back to activity level.
5. **Queue/wait times are not extracted** — emergent from the fixed queue disciplines (hbw priority, vgr FIFO); hbw extraneous wait (50% of its waiting) is a Phase-5 validation target.
6. **Arrival modelled as burst/gap process**, not the mixed mean IAT (129.3 s), per the topology verdict.
7. **Failure rates reported as counts + rates with uncertainty** (only 5 failures); no failures invented for activities with zero observed failures.
8. **`dm_1` received no instances in-window** — no service-time estimate exists for it; it remains in the resource list for topology completeness only.

## 4. Phase-5 Validation Targets (carried forward)

- Reproduce the waiting-time decomposition: hbw mean wait ≈ 177.9 s (p90 ≈ 643 s), vgr ≈ 19.4 s, other classes ≤ ~7 s.
- Reproduce the hbw priority overtaking pattern (`store_empty_bucket` over `unload`, 122 overtakes) and vgr FIFO behaviour.
- Reproduce bursty release cadence (12 bursts / ~91 min, gap ≈ 419 s) and WIP profile (time-averaged ≈ 6.1, max 9).
- Compare fitted service-time means against `planned_operation_time` per activity.
