# Extraction Plan Report — fischertechnik_lab_B / magnificent-unbeatable-echidna

**Phase 3 — Extraction Planning**
Source: `work_files/eventlog_cleaned.parquet` (1383 rows = 461 activity instances × 3 lifecycle rows; 38 cases; 20 activities; 15 resources; 9 variants).
Window: 2021-06-30 15:24:34.013 → 17:03:37.726 UTC (T = 5943.7 s). No left/right censoring, 0 initial WIP.

The spec currently has `log_schema`, `window`, `resources`, `variants`, `control_policies`, `initial_state`, `assumptions`. The sections still to be filled are **`activities`** (service-time distributions + failure probabilities) and **`arrivals`** (release process). This plan covers exactly those.

---

## 1. What must be extracted

| Spec target | Content | Source in log |
|---|---|---|
| `activities` — service times | Per-activity (× resource where applicable) service-time distributions | `operation_end_time` − `time:timestamp` of the `start` row (verified non-negative, 0–218.7 s, all 461 instances) |
| `activities` — failure probabilities | Per-activity failure probability (per attempt) | `lifecycle:state` = `failure` (9 of 461 instances: 7×418 precondition not met, 2×401 not authorised); retries appear as new instances |
| `arrivals` — release process | Bursty open release process: between-burst gaps, burst sizes, within-burst IATs, variant mix | First `scheduled` row per case (38 releases; 14 bursts, mean size 2.7, mean within-burst IAT 2.44 s, mean gap 394.7 s) |
| Quantities / quality | — | **No quantity or quality columns exist** in the cleaned log (`parameters` holds position/slot metadata, not quantities) |

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | Start/end timestamps exist for all 461 instances; per-activity service-time distributions and per-activity failure probabilities are required for spec `activities`. |
| inter-arrival-times-agent | **Yes** | Release process is open and bursty (14 bursts, gap-to-burst ratio ≈ 162); a single mean IAT would misrepresent it. Spec `arrivals` needs gap / burst-size / within-burst IAT processes. |
| quantities-quality-agent | **No** | The cleaned log contains no quantity (batch size, piece count) or quality (defect, inspection result) columns; nothing to extract. |
| distribution-fitting-agent | **Yes** (after 1–2) | Must review and finalise every distribution written into spec `activities` + `arrivals`, handle small-sample cells, and sanity-check against `planned_operation_time`. |

## 3. Extraction details

### 3.1 durations-processing-times-agent → spec `activities`

**Service-time definition:** `operation_end_time` − `time:timestamp` of the instance's `start` row (authoritative; the dropped `complete_service_time` column is inconsistent on 12 instances and must not be used).

**Grouping strategy — per activity × resource only where an activity is served by more than one machine** (the spec's variant routings assign concrete machines per step, so the simulation needs machine-level distributions there). Single-machine activities are grouped per activity.

Per activity × resource (9 activities, 16 cells):

| Activity | Resource cells (n instances) |
|---|---|
| /vgr/pick_up_and_transport | vgr_1 (85), vgr_2 (42) |
| /hbw/store_empty_bucket | hbw_2 (36), hbw_1 (1) |
| /ov/burn | ov_1 (21), ov_2 (12) |
| /wt/pick_up_and_transport | wt_1 (27), wt_2 (14) |
| /mm/deburr | mm_1 (21), mm_2 (4) |
| /mm/mill | mm_1 (15), mm_2 (4) |
| /mm/transport_from_to | mm_1 (1), mm_2 (2) |
| /sm/transport | sm_1 (13), sm_2 (8) |
| /sm/sort | sm_1 (10), sm_2 (6) |

Per activity (single machine, 10 activities): /hbw/unload (hbw_2, 38), /hbw/get_empty_bucket (hbw_1, 15), /hbw/store (hbw_1, 14), /ov/temper (ov_1, 14), /pm/punch_recesses (pm_1, 5), /pm/punch_ribbing (pm_1, 5), /pm/punch_gill (pm_1, 3), /dm/cylindrical_drill (dm_2, 4), /dm/lower (dm_2, 4), /hw/human_review (hw_1, 30).

*Note:* the column-mapping report counts 20 distinct activities while the topology resource table accounts for 19 names covering all 461 instances; the agent must enumerate distinct `concept:name` values from the log and include any additional activity found.

**Small-sample rule:** cells with n < 5 (e.g. /mm/transport_from_to, /pm/punch_gill, /dm/*, /hbw/store_empty_bucket on hbw_1) are pooled to the activity level for fitting and flagged for the distribution-fitting-agent.

**Failure probabilities:** per activity (and per activity × resource where n is adequate), p_failure = failed instances / total instances, estimated per attempt (retries are separate instances, so this is the per-attempt failure rate). Activities with 0 failures get p_failure = 0.

**Exclusions:**
- **Failed instances (9) are excluded from the service-time fit** — a 418 "precondition not met" or 401 "not authorised" operation did not perform real processing, so its duration does not represent the activity's service time. They are used only for failure-probability estimation.
- No censored cases to exclude (0 left/right censoring, 0 initial WIP).
- Early-exiting cases (24 of 38) are **not** excluded: every one of their instances has a complete `start`→`complete` span; early-exit probabilities already live in spec `variants`.

**Out of scope here:** waiting times (scheduled→start) are not extracted as parameters — queueing is modelled via the spec's queue disciplines (hbw priority, vgr FIFO, others default FIFO). The "extraneous" waits on non-hbw/vgr machines noted in the topology report are a later-phase (transport/hand-off) concern.

### 3.2 inter-arrival-times-agent → spec `arrivals`

- **Release time per case** = timestamp of the case's first `scheduled` row (queue entry); 38 releases.
- **Extract the burst structure, not a single IAT:**
  1. Between-burst gap process (13 gaps; mean ≈ 395 s) — the dominant time scale.
  2. Burst-size distribution (14 bursts; mean 2.7, max 9).
  3. Within-burst IAT distribution (mean ≈ 2.44 s).
- **Variant mix:** verify the empirical variant mix (9 variants) against the probabilities already in spec `variants`; report any deviation.
- No release controller or WIP cap was detected (lift < 1), so the process stays **open**; no completion-triggered component to extract.

### 3.3 quantities-quality-agent

**Not deployed.** No quantity or quality columns exist in the cleaned log; there is nothing to extract. (If a quantities/quality report is ever required, it would need a new data source.)

### 3.4 distribution-fitting-agent (runs after 3.1 and 3.2)

- Review every candidate distribution from the two agents; select families (e.g. constant, exponential, gamma, lognormal) with goodness-of-fit checks and finalise parameters.
- **Small-sample handling:** for cells with n < 5, decide between the pooled activity-level fit and a robust fallback (e.g. constant at the mean), and flag the choice in the spec.
- **Sanity check:** compare fitted service times against `planned_operation_time` (nominal durations, 22 unique values) as a plausibility reference — planned ≠ observed, so deviations are expected, but orders-of-magnitude mismatches must be investigated.
- Finalise spec `activities` (service-time distributions + failure probabilities) and spec `arrivals` (gap / burst-size / within-burst IAT processes + variant mix).

## 4. Assumptions (autonomous mode)

1. Service time = `operation_end_time` − `start`-row timestamp; timestamps are ground truth (the 12 inconsistent `complete_service_time` values are ignored).
2. Failed instances are excluded from service-time fitting but included in failure-probability estimation; failure probability is per attempt.
3. Per activity × resource grouping is used only for the 9 activities served by multiple machines, because the spec's variant routings bind each step to a concrete machine; single-machine activities are grouped per activity.
4. Cells with n < 5 are pooled to activity level and flagged for the fitting agent.
5. Release time = first `scheduled` row per case; the arrival process is open and bursty (no WIP cap, no completion trigger).
6. Waiting times are not extracted as parameters (queueing is handled by the spec's queue disciplines).
7. The 20-vs-19 activity-name discrepancy is resolved by enumerating distinct activity names from the log during extraction.
