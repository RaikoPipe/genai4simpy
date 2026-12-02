# Topology & Control-Logic Report — fischertechnik_lab_C (run: lumpy-realistic-spider)

**Scope.** Discovery of the process topology and control logic from the cleaned event log
(1137 rows × 14 cols; 379 activity instances; 37 cases across 9 process models; 21 activities;
15 resources; 5 failures). Observation window: t0 = 2021-07-01 18:48:23.227 UTC, horizon ≈ 5461.5 s (~91 min).
First activity `/hbw/unload`, terminal activity `/hbw/store`. Numbers below are copied verbatim from the
deterministic discovery tools; the typed spec (`simulation_spec.json`) is the single source of truth.

---

## 1. Censoring & window edges

| Metric | Value |
|---|---|
| Cases | 37 |
| Complete (end on `/hbw/store`) | 13 |
| Right-censored (cut by window end) | 0 |
| Left-censored (started before window) | 0 |
| Initial WIP at window start | 0 |
| Interior-incomplete (end inside window, non-terminal) | 24 |

**No window-edge truncation.** All 37 cases were released inside the window and none is cut by the
window end. The 24 interior-incomplete cases are **not** window truncation. Disambiguated via
`lifecycle:state`:

- **5 end on `failure`** → real scrap (modelled as per-activity failure probability):
  2× `/hbw/unload` (WF_101_26, WF_101_28), 3× `/vgr/pick_up_and_transport` (WF_103_27, WF_104_17, WF_1107_13).
- **19 end on `success`** at a non-terminal activity → **missing data** (log truncation), excluded from
  routing/step-presence estimation per the context file.

Routing, step-presence and variant mix are therefore estimated from the **13 complete cases only**.
Variant probabilities use the share of all 37 released cases.

---

## 2. Resources (15, all capacity 1)

| Resource | Class | Track / role | Notes |
|---|---|---|---|
| ov_1 / ov_2 | ov | line 1 / line 2 | burn, temper |
| mm_1 / mm_2 | mm | line 1 / line 2 | mill, drill, deburr, transport_from_to |
| wt_1 / wt_2 | wt | line 1 / line 2 | pick_up_and_transport |
| sm_1 / sm_2 | sm | line 1 / line 2 | sort, transport |
| pm_1 | pm | shop-floor-1 only | punch_gill, punch_recesses, punch_ribbing (single-instance) |
| hw_1 | hw | shop-floor-1 only | human_review (single-instance) |
| dm_2 | dm | shop-floor-2 only | drill, cylindrical_drill, lower (single-instance) |
| hbw_1 | hbw | shared (outbound) | get_empty_bucket, store |
| hbw_2 | hbw | shared (inbound) | unload, store_empty_bucket |
| vgr_1 | vgr | shared pool | pick_up_and_transport (most steps) |
| vgr_2 | vgr | shared pool | pick_up_and_transport (first pick-up) |

**Two parallel production lines confirmed:** track 1 (ov_1/mm_1/wt_1/sm_1) and track 2
(ov_2/mm_2/wt_2/sm_2) are separate capacity pools. `pm_1`, `hw_1` are shop-floor-1 only; `dm_2` is
shop-floor-2 only (all single-instance). **hbw and vgr are shared at the exchange point** (verified):
hbw_1/hbw_2 and vgr_1/vgr_2 each serve both tracks. hbw is functionally split (hbw_2 = inbound
unload/store_empty_bucket; hbw_1 = outbound get_empty_bucket/store) but shares one queue discipline.

---

## 3. Variant routing (from 13 complete cases)

| Variant | p (of 37) | n cases | complete | main seq. length | main-seq share | early-exit p (failures-only) |
|---|---|---|---|---|---|---|
| WF_1106 | 0.1622 | 6 | 1 | 14 | 1.0 | 0.0 |
| WF_102 | 0.1351 | 5 | 2 | 14 | 0.5 | 0.0 |
| WF_103 | 0.1351 | 5 | 2 | 17 | 0.5 | 0.2 (step 3) |
| WF_101 | 0.1081 | 4 | 2 | 16 | 0.5 | 0.5 (step 0) |
| WF_105 | 0.1081 | 4 | 2 | 14 | 0.5 | 0.0 |
| WF_1107 | 0.1081 | 4 | 1 | 14 | 1.0 | 0.25 (step 3) |
| WF_104 | 0.0811 | 3 | 0 | 23 (partial) | — | 0.333 (step 15) |
| WF_108 | 0.0811 | 3 | 1 | 15 | 1.0 | 0.0 |
| WF_109 | 0.0811 | 3 | 2 | 17 | 1.0 | 0.0 |

Common skeleton: `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` →
`/vgr/pick_up_and_transport` → (variant-specific machining: ov burn/temper, mm mill/drill/deburr,
pm punch, dm drill, sm sort/transport) → `/hw/human_review` → `/hbw/get_empty_bucket` →
`/vgr/pick_up_and_transport` → `/hbw/store`.

- **WF_104** has **no complete case**; its 23-step sequence is the longest observed partial sequence and
  contains a **rework loop** (a second `/ov/burn` + `/wt` + `/mm/mill` + `/sm/sort` cycle after
  `/hw/human_review`), consistent with the context's quality-rework-loop interpretation. Its terminal
  step is `/vgr/pick_up_and_transport` (partial), not `/hbw/store`.
- **WF_1106** is a single process model with **conditional routing**: the complete case shows `/dm/drill`,
  while success-terminated cases show `/dm/drill` (3) or `/dm/cylindrical_drill` (2) at the same position.
  The drill-vs-cylindrical_drill branch is not resolvable from complete cases (left to Phase 3/4).
- Per-step resource shares are recorded in the spec (e.g. WF_102 step 2 `/vgr/pick_up_and_transport`
  splits vgr_2 0.6 / vgr_1 0.4; WF_104 step 7 splits vgr_1 0.5 / vgr_2 0.5).

---

## 4. Control logic

### 4.1 Queue discipline (test_dispatching_rules, by resource)
| Class | n decisions | FIFO | best rule | FIFO rejected? |
|---|---|---|---|---|
| **hbw** | 65 | 0.508 | case_age / activity_priority (1.0) | **yes** |
| vgr | 15 | 1.0 | FIFO | no |

- **hbw is NOT FIFO.** Best rule = case_age (100%), equivalent to activity_priority (100%) vs FIFO (51%)
  over 65 decision points; 122 overtakes of `/hbw/unload` by `/hbw/store_empty_bucket`. Modelled as
  `simpy.PriorityResource` with order `[/hbw/store_empty_bucket, /hbw/unload]` (empty-bucket handling
  prioritised over workpiece unloading).
- **vgr is FIFO** (100% over 15 decisions). All other classes (ov, mm, wt, sm, pm, dm, hw) show no
  contention and are modelled FIFO.

### 4.2 Waiting-time causes (decompose_waiting_times, n=379)
Overall mean wait 53.3 s (p90 61.9 s); shares: contention 0.267, prioritization 0.232, extraneous 0.501.
- **hbw**: mean wait 177.9 s (p90 643.4 s); prioritization share 0.269 → later-enabled steps overtake,
  confirming the non-FIFO queue. `/hbw/unload` alone: mean wait 465.1 s (p90 832.1 s).
- **vgr**: contention 0.582 (FIFO queueing, no overtaking).
- **ov, wt, mm, sm, pm, dm, hw**: 100% extraneous (resource idle while the case waits) → delay is
  hand-off/transport/release, not resource contention.

### 4.3 Release control (detect_release_control, n=37 releases)
Verdict: **open (bursty releases)** — no WIP cap, no completion trigger.
- max WIP 9, time-avg WIP 6.09; WIP at release mean 5.05 (min 0, max 8).
- Completion-triggered release not significant: within-5 s share 0.081 (lift 2.501), within-30 s share
  0.135 (lift 0.753 < 1).
- **Bursty arrivals**: 12 bursts (mean size 3.08, values up to 9) separated by gaps (mean 418.8 s,
  median 416.8 s) with intra-burst spacing (mean 1.97 s, median 1.08 s). Two-regime IAT
  (gap-to-burst ratio 212.2). **Arrival modelling must use the burst/gap process, not the mixed mean
  IAT (129.3 s).**

### 4.4 Intra-case concurrency (detect_intra_case_concurrency)
Material overlap: 1.054 overlapping steps/case (all), 1.462 (completed); 81.1% of cases have overlap.
Top pairs:
| previous → next | count | mean overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 17 | 36.9 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 13 | 30.0 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 5 | 20.0 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 4 | 23.8 |

The next resource is requested **before** `/hbw/store_empty_bucket` releases (physically: the follow-up
machine is called while the HBW still works). Modelled via `concurrent_with_previous` on the step after
`/hbw/store_empty_bucket` (pairs `/hbw/store_empty_bucket → /ov/burn` and `→ /vgr/pick_up_and_transport`).

---

## 5. Failures (real scrap)
5 failed instances, modelled as per-activity failure probability ending the case (excluded from
success-duration statistics):
| Activity | Resource | n | HTTP | Cause |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1 | 3 | 418 | NFC read mismatch |
| `/hbw/unload` | hbw_2 | 2 | 401 | workpiece not present in HBW |

Failure rates to fit in Phase 3/4: `/hbw/unload` 2/37, `/vgr/pick_up_and_transport` 3/104.
The 0.03 s `/hbw/unload` outlier is a data error, noted for Phase 4 (duration fitting).

---

## 6. Deviations from tool evidence (all justified)
`check_spec_against_evidence` flags 8 variants where the spec's `early_exit_probability` is lower than the
tool's. This is the **intended, justified override**: the tool counts success-terminated interior cases as
early exits, but the context file (authoritative for data semantics) classifies them as missing data; only
failure-terminated cases are real scrap. Early-exit probabilities were recomputed failures-only
(WF_101 0.5, WF_103 0.2, WF_104 0.333, WF_1107 0.25; others 0.0). Logged with `justification_source=context_file`.

---

## 7. Open questions
See **QUESTIONS FOR USER** below.
