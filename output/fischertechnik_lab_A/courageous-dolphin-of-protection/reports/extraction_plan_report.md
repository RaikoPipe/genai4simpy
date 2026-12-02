# Extraction Plan — Fischertechnik Lab A (Phase 3)

**Source data:** `work_files/eventlog_cleaned.parquet` (576 rows × 23 cols; 192 activity instances × 3 lifecycle rows `scheduled → start → complete`; 18 cases; 20 activities; 15 resources). Window 2021-07-06 15:08:27.9 → 16:01:31.1 UTC (T ≈ 3183.2 s).
**Inputs:** column_mapping_report.md, topology_report.md, spec sections (variants, control_policies, initial_state, resources).

---

## 1. Binding data semantics (from Phase 1/2, carried into all extractions)

- **Service duration** = `operation_end_time − time:timestamp` on the **start row only**. `complete_service_time` (includes queueing) is never used as a service time.
- **Event semantics:** one `event_id` = one attempt; the `complete` row is terminal. A retry is a **new `event_id`** that repeats the same activity/resource/case.
- **Failures:** 8 failed attempts (7× HTTP 418 precondition, 1× HTTP 401 auth), all retryable — the operation re-attempts and eventually succeeds; no case is dropped. 418 and 401 are treated as a **single unified retry mechanism**.
- **Exclusions:** the 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from **routing inference only**; they are **retained** for duration and arrival statistics (all their lifecycle rows are complete). No left censoring; initial WIP = 0.
- **Waiting times are not extracted** — queueing is emergent in the simulation. (The 64% "extraneous" hbw wait from Phase 2 is a modeling-stage flag, not an extraction target.)

---

## 2. Extraction A — Service / processing times per activity

**Goal:** one service-time distribution per spec `activity` (20 activities), plus per-activity failure rates.

### 2.1 Grouping strategy
- **Primary grouping: per activity**, pooling all instances of that activity across resources of the same class that perform the same activity (identical hardware). Pooling across different activities is **forbidden**.
- Pooled multi-resource activities (same activity, identical hardware pair):
  | Activity | Resources pooled |
  |---|---|
  | /vgr/pick_up_and_transport | vgr_1 + vgr_2 |
  | /ov/burn | ov_1 + ov_2 |
  | /mm/mill | mm_1 + mm_2 |
  | /mm/deburr | mm_1 + mm_2 |
  | /mm/drill | mm_1 + mm_2 |
  | /sm/sort | sm_1 + sm_2 |
  | /sm/transport | sm_1 + sm_2 |
  | /wt/pick_up_and_transport | wt_1 + wt_2 |
- **Per activity × resource only as a diagnostic, not as a separate fit:** the topology shows role-based VGR assignment (vgr_2 = first transport, vgr_1 = rest). Per the binding context, **one single transport-time distribution** is fitted for /vgr/pick_up_and_transport pooling vgr_1 + vgr_2; the per-resource split (vgr_1 vs vgr_2, first vs subsequent transports) is reported alongside as a diagnostic and **flagged for revisit at the modeling stage**.
- Single-resource activities (/hbw/unload, /hbw/store, /hbw/get_empty_bucket, /hbw/store_empty_bucket, /ov/temper, /mm/transport_from_to, /dm/lower, /dm/cylindrical_drill, /pm/punch_recesses, /pm/punch_ribbing, /pm/punch_gill, /hw/human_review) are estimated per activity as-is.

### 2.2 Failure / retry handling
- **Service-time samples: successful attempts only.** A failed attempt's measured span is a time-to-failure (precondition check at completion), not a time-to-completion; it is **excluded from the service-time fit** and reported separately as a diagnostic (time-to-failure per failed attempt).
- **Retry attempts** (new `event_id`, same activity) that complete successfully are ordinary service-time observations and enter the same activity pool.
- **Per-activity failure rate:** `p_fail(activity) = failed attempts / total attempts` at that activity (418 and 401 counted together as one retryable failure class). Rates are empirical (small counts) and passed to the distribution-fitting agent for review; activities with 0 failures get `p_fail = 0`.

### 2.3 Sample sizes & caveats
- 192 instances over 20 activities → several activities have n < 10 (e.g., /dm/lower, /dm/cylindrical_drill, /mm/transport_from_to, /pm/punch_gill). Pooling per §2.1 is mandatory, not optional. The fitting agent must prefer simple, low-parameter distributions for small-n activities and report confidence.

---

## 3. Extraction B — Arrival / release process

**Goal:** parameters for spec `arrivals`, modeled as a **two-phase process** (binding context):

1. **Phase 1 — initial burst:** the first 8 released cases arrive near-simultaneously. Extract the 7 intra-burst inter-arrival times (Phase 2 evidence: burst IAT mean ≈ 1.59 s).
2. **Phase 2 — steady state:** the remaining 10 cases (releases 9–18). Extract the 9 steady-state inter-arrival times as one stream.

- **Release time** = timestamp of the case's first `scheduled` row. All **18 cases** are included (the 4 incomplete cases are retained for arrival statistics per D2).
- **Diagnostic (not a separate fit):** Phase 2 found burst/gap sub-structure inside steady state (6 gaps, mean ≈ 377.5 s, gap-to-burst ratio ≈ 237). The inter-arrival agent must report this sub-structure so the distribution-fitting agent can decide whether steady state is best represented as a single IAT distribution or a burst/gap mixture. The mixed mean IAT (134.2 s) must **not** be used.
- Initial WIP = 0, so no left-censoring correction is needed.

---

## 4. Extraction C — Quantities and quality

### 4.1 Quantities (extract)
- The `quantity` column exists (33/576 rows; values 4, 6, 8, 10). Extract per activity where `parameter_quantity` is present:
  - Determine which activities carry it (expected: entry/exit handling such as /hbw/unload, /hbw/store).
  - Check whether quantity is **deterministic per variant/case** (record the mapping) or **variable** (fit a discrete distribution over {4, 6, 8, 10}).
- **`burn_workpiece_size` is context-dependent — handle separately by activity** (binding context):
  - At **/ov/burn**: categorical (regular/middle/large/maxi) and **deterministic per variant** → extract the variant → size mapping; no distribution.
  - At **drill steps** (/mm/drill, /dm/cylindrical_drill): numeric (30–60) → check within-activity variability; deterministic per variant → mapping, otherwise discrete/continuous distribution.

### 4.2 Quality (skip — no data)
- The log contains **no quality/defect/scrap column**. The 8 failures are retryable process (precondition/auth) failures, not quality defects, and no case is scrapped. **Quality statistics: not extractable; recorded as N/A.** No quality modeling is planned.

---

## 5. Extraction D — Distribution fitting review / finalisation

The distribution-fitting agent reviews and finalises every candidate from A–C:
- **Service times (20 activities):** candidate review per activity (constant/mean, exponential, uniform, lognormal, gamma — low-parameter preference for small n); confirm pooled fits are stable vs the per-resource diagnostic splits; finalise one distribution + parameters per activity for the spec `activities` section.
- **Arrivals:** finalise Phase-1 burst IAT representation (near-constant ≈ 1.6 s vs distribution) and Phase-2 steady-state IAT distribution (single vs burst/gap mixture, using the diagnostic from §3).
- **Quantities:** finalise deterministic mappings vs discrete distributions per §4.1.
- **Failure rates:** sanity-check per-activity empirical rates (small-count uncertainty); confirm the unified 418/401 retry mechanism is represented as a per-activity Bernoulli retry with eventual success.
- **Output:** a final parameter table (activity → distribution, parameters, n, fit quality; arrivals → two-phase parameters; quantities → mappings/distributions; failures → per-activity rates) ready to write into the spec.

---

## 6. Sub-agent deployment

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | 20 activities / 192 instances; per-activity service times with same-activity-only pooling, single pooled VGR transport distribution, failure/retry split (successful attempts for fits, per-activity failure rates). |
| inter-arrival-times-agent | **Yes** | 18 case releases; two-phase extraction (initial 8-case burst + 10-case steady state) with burst/gap sub-structure diagnostic. |
| quantities-quality-agent | **Yes (quantities only)** | `quantity` column present (33 rows) → quantity stats + `burn_workpiece_size` characterization (categorical at /ov/burn, numeric at drill steps). Quality: **skipped** — no quality/defect column exists in the log. |
| distribution-fitting-agent | **Yes** | Review/finalise all distributions and rates from A–C; small-sample handling; produce the final parameter table for the spec. |

---

## 7. Assumptions recorded (autonomous decisions)

1. **Failed attempts excluded from service-time fits** (time-to-failure ≠ time-to-completion); reported as diagnostics. Retries that succeed are normal observations.
2. **Single pooled VGR transport distribution** (vgr_1 + vgr_2) per binding context; per-resource split kept as diagnostic, flagged for revisit at the modeling stage.
3. **Steady-state arrivals fitted as one stream** per binding context; the observed burst/gap sub-structure is passed as a diagnostic to the fitting agent, which may recommend a mixture.
4. **Quality = N/A** (no column); failures are process failures, not quality defects.
5. **`planned_operation_time`** is reference only (superseded by actual durations; its within-activity variation is noted but not modeled).
6. Waiting times are emergent; the extraneous hbw wait (Phase 2, 64% of wait time) is a modeling-stage flag, not an extraction.
