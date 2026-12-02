# Quantities & Quality Report — fischertechnik_lab_B / celestial-fresh-asp

**Phase 4 deliverable** (quantities-quality-agent). Data basis: `eventlog_cleaned.parquet` (1,383 rows; 461 activity instances, 38 cases, 20 activities, 15 resources). Instance = one `identifier:id` with `scheduled`/`start`/`complete` rows; outcome from `lifecycle:state` on the `complete` row (452 `success` / 9 `failure`).

## 1. Quantities: SKIPPED (explicit)

**No quantity, batch-size, or demand columns exist in the log** — verified in the column mapping report (12 kept columns; none carries a per-instance quantity, batch size, or demand figure). Each case is a single work piece processed one-at-a-time through the line, so all quantities are implicitly 1. **No quantity parameters are extracted.**

## 2. Failure probability (quality)

### 2.1 Overall baseline

- **p_failure = 9 / 461 = 0.0195** (95% Wilson CI [0.0103, 0.0367]).
- Failures are real factory behavior (HTTP 418/401 on `complete` rows) and are kept in the log.

### 2.2 Per-activity failure counts (all 20 activities)

| Activity | Total | Failed | p_failure | 95% CI |
|---|---:|---:|---:|---|
| `/wt/pick_up_and_transport` | 41 | **4** | 0.0976 | [0.0386, 0.2255] |
| `/hbw/store_empty_bucket` | 37 | **2** | 0.0541 | [0.0150, 0.1770] |
| `/hbw/unload` | 38 | **2** | 0.0526 | [0.0146, 0.1729] |
| `/vgr/pick_up_and_transport` | 127 | **1** | 0.0079 | [0.0014, 0.0433] |
| `/ov/burn` | 33 | 0 | 0.0000 | [0.0000, 0.0899] |
| `/hw/human_review` | 30 | 0 | 0.0000 | [0.0000, 0.1004] |
| `/mm/deburr` | 25 | 0 | 0.0000 | [0.0000, 0.1185] |
| `/sm/transport` | 21 | 0 | 0.0000 | [0.0000, 0.1407] |
| `/mm/mill` | 19 | 0 | 0.0000 | [0.0000, 0.1554] |
| `/sm/sort` | 16 | 0 | 0.0000 | [0.0000, 0.1837] |
| `/hbw/get_empty_bucket` | 15 | 0 | 0.0000 | [0.0000, 0.1955] |
| `/hbw/store` | 14 | 0 | 0.0000 | [0.0000, 0.2093] |
| `/ov/temper` | 14 | 0 | 0.0000 | [0.0000, 0.2093] |
| `/mm/drill` | 7 | 0 | 0.0000 | [0.0000, 0.3885] |
| `/pm/punch_recesses` | 5 | 0 | 0.0000 | [0.0000, 0.4780] |
| `/pm/punch_ribbing` | 5 | 0 | 0.0000 | [0.0000, 0.4780] |
| `/dm/cylindrical_drill` | 4 | 0 | 0.0000 | [0.0000, 0.5280] |
| `/dm/lower` | 4 | 0 | 0.0000 | [0.0000, 0.5280] |
| `/mm/transport_from_to` | 3 | 0 | 0.0000 | [0.0000, 0.6080] |
| `/pm/punch_gill` | 3 | 0 | 0.0000 | [0.0000, 0.6080] |

**Small-sample caveat:** 16 of 20 activities show 0 observed failures, but with n ≤ 33 the upper CI bound reaches 0.09–0.61. "0 failures observed" is reported as p = 0 with this caveat — it does not prove a zero failure probability. The four activities with failures carry essentially all the quality risk; `/wt/pick_up_and_transport` alone accounts for 4 of 9 failures.

### 2.3 Activity × resource breakdown (supplementary)

The spec has **no `activities` section** (the durations agent's split/pool decisions are not recorded there), so the primary reporting level is per activity, per the task rule. Because the failures are strongly resource-asymmetric, the activity × resource split is reported as supplementary evidence:

| Activity × resource | Total | Failed | p_failure |
|---|---:|---:|---:|
| `/wt/pick_up_and_transport` × `wt_1` | 27 | 4 | 0.1481 |
| `/wt/pick_up_and_transport` × `wt_2` | 14 | 0 | 0.0000 |
| `/hbw/unload` × `hbw_2` | 38 | 2 | 0.0526 |
| `/hbw/store_empty_bucket` × `hbw_2` | 36 | 2 | 0.0556 |
| `/hbw/store_empty_bucket` × `hbw_1` | 1 | 0 | 0.0000 |
| `/vgr/pick_up_and_transport` × `vgr_1` | 85 | 1 | 0.0118 |
| `/vgr/pick_up_and_transport` × `vgr_2` | 42 | 0 | 0.0000 |

All 9 failures occurred on the "second" machine of each class (wt_1, hbw_2, vgr_1 — i.e., the machine that handles the later/second pass in the variant routes), while the twin machines (wt_2, hbw_1, vgr_2) show 0 failures. This pattern is consistent with a resource-specific (or pass-specific) failure mode rather than a uniform per-activity hazard.

### 2.4 Failure detail and retry behavior

| Instance | Case | Activity | Resource | Variant | Retried? | Retry delay |
|---|---|---|---|---|---|---|
| a_13354 | WF_102_15 | /hbw/store_empty_bucket | hbw_2 | WF_102 | No (case continued, step skipped) | — |
| a_13611 | WF_104_8 | /hbw/store_empty_bucket | hbw_2 | WF_104 | No (case continued, step skipped) | — |
| a_14015 | WF_104_8 | /wt/pick_up_and_transport | wt_1 | WF_104 | Yes | 69.1 s |
| a_14055 | WF_104_8 | /wt/pick_up_and_transport | wt_1 | WF_104 | Yes | 129.6 s |
| a_15150 | WF_104_9 | /hbw/unload | hbw_2 | WF_104 | No (case terminated) | — |
| a_15339 | WF_102_16 | /vgr/pick_up_and_transport | vgr_1 | WF_102 | No (case terminated) | — |
| a_16268 | WF_102_17 | /hbw/unload | hbw_2 | WF_102 | No (case terminated) | — |
| a_16539 | WF_109_6 | /wt/pick_up_and_transport | wt_1 | WF_109 | Yes | 73.9 s |
| a_17498 | WF_1107_7 | /wt/pick_up_and_transport | wt_1 | WF_1107 | Yes | 79.1 s |

- **7 distinct cases** were affected (WF_102_15, WF_102_16, WF_102_17, WF_104_8, WF_104_9, WF_109_6, WF_1107_7); WF_104_8 suffered 3 failures in one run.
- **4 of 9 failures were retried** on the same resource (all on wt_1) and then succeeded; retry delays 69.1–129.6 s, mean 87.9 s. **5 of 9 were not retried** — the extraction plan's expectation of ~6 retried / 3 unretried is corrected to 4 retried / 5 unretried.
- The 3 unretried failures that terminated their case (WF_102_16, WF_102_17, WF_104_9) match the failure-terminated cases already handled in Phase 2.

## 3. Modelling decisions (recorded in spec `assumptions`)

1. **Quantities skipped** — no quantity/batch/demand columns; all quantities implicitly 1.
2. **Failure model: retry-on-same-resource with delay** (context rule). No separate rework-loop parameters are needed. The delay parameter comes from the durations agent's retry-delay extraction (§3.1C of the plan); the observed pooled sample is n = 4 (wt_1 only), mean 87.9 s, min 69.1 s, max 129.6 s — **flagged low-confidence** (n < 10).
3. **Per-activity p_failure** is the primary parameter set (table §2.2); the activity × resource split (§2.3) is supplementary evidence for a resource-specific failure mode.
4. **Heterogeneous observed outcomes** (retry-then-succeed vs. skip vs. terminate) are collapsed into the single retry-on-same-resource mechanism per the context rule; the unretried/terminated cases are treated as failures whose retry did not occur within the observed window or was not logged.

## 4. Caveats

- n = 461 instances over a ~99-minute window; failure counts per activity are small (max 4). All per-activity estimates carry wide CIs (table §2.2).
- The retry-delay sample (n = 4) is wt_1-only and cannot be generalized to other resources; it is pooled across activities per the plan.
- The 9 failed instances are excluded from processing-time fitting (time-to-failure ≠ service time) and used only for failure probability and retry delay, per the extraction plan.
