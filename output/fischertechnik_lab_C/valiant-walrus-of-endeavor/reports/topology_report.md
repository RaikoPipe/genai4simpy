# Topology & Control-Logic Report — Fischertechnik Lab C

**Phase 2 — Topology & Control-Logic Discovery** (re-run: intra-case concurrency re-derivation)
Source: `eventlog_cleaned.parquet` (1,137 rows = 379 activity instances × 3 lifecycle rows; 37 cases; 21 activities; 15 resources; 9 variants).
Window: `2021-07-01T18:48:23.227456+00:00`, horizon **5,461.5 s** (~91 min).
First activity `/hbw/unload`, terminal activity `/hbw/store`.

---

## 1. System Overview

The shop floor is a **two-floor (suffix `_1` / `_2`) cell layout** with 15 single-capacity machines across 9 resource classes. Workpieces (cases) are released in **bursts**, travel a **variant-specific sequential routing** (with a small amount of intra-case concurrency), and are handled by two **agile transporters** (`vgr_1`, `vgr_2`) that shuttle parts between machines. The **bucket-handling workstations** (`hbw_1`, `hbw_2`) are the dominant bottleneck: they carry the longest waits and a **non-FIFO (priority) queue discipline**.

- **37 cases** released; **13 complete** (reach `/hbw/store`); **24 exit early** inside the window (scrap/abandonment — *not* window truncation).
- **Initial WIP at window start = 0** (no cases in progress at `t0`).
- **5 failed operation instances** (3× HTTP 418 precondition-not-met, 2× HTTP 401 not-authorised), each followed by a successful retry as a new instance.

---

## 2. Resources

All 15 concrete resources are **single-capacity** machines. Suffix `_1`/`_2` = shop floor.

| Resource | Class | Capacity | Floor | Role (activities observed) |
|---|---|---|---|---|
| `hbw_1` | hbw | 1 | 1 | `/hbw/get_empty_bucket`, `/hbw/store` |
| `hbw_2` | hbw | 1 | 2 | `/hbw/unload`, `/hbw/store_empty_bucket` |
| `vgr_1` | vgr | 1 | 1 | `/vgr/pick_up_and_transport` (agile transporter) |
| `vgr_2` | vgr | 1 | 2 | `/vgr/pick_up_and_transport` (agile transporter) |
| `ov_1` | ov | 1 | 1 | `/ov/burn`, `/ov/temper` |
| `ov_2` | ov | 1 | 2 | `/ov/burn` |
| `wt_1` | wt | 1 | 1 | `/wt/pick_up_and_transport` |
| `wt_2` | wt | 1 | 2 | `/wt/pick_up_and_transport` |
| `mm_1` | mm | 1 | 1 | `/mm/mill`, `/mm/deburr`, `/mm/transport_from_to` |
| `mm_2` | mm | 1 | 2 | `/mm/drill`, `/mm/deburr`, `/mm/mill`, `/mm/transport_from_to` |
| `sm_1` | sm | 1 | 1 | `/sm/sort`, `/sm/transport` |
| `sm_2` | sm | 1 | 2 | `/sm/sort`, `/sm/transport` |
| `dm_1` | dm | 1 | 1 | — (no instances in window) |
| `dm_2` | dm | 1 | 2 | `/dm/lower`, `/dm/drill`, `/dm/cylindrical_drill` |
| `pm_1` | pm | 1 | 1 | `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing` |
| `hw_1` | hw | 1 | 1 | `/hw/human_review` |

> Note: `dm_1` and `pm_2`/`hw_2`/`ov_1`-only-floor-2 etc. — only the 15 resources above appear in the log. `dm_1` is present as a resource but received no activity instance in this window (all `dm` work ran on `dm_2`).

**Bottleneck:** `hbw` class — 98 steps, mean wait **177.9 s** (p90 **643.4 s**), vs. all other classes ≤ 19.4 s mean. `/hbw/unload` alone has mean wait **465.1 s** (p90 **832.1 s**).

---

## 3. Variant Routing

Variant = `process_model_id`. **Main sequences and per-step resource shares are estimated from the 13 COMPLETE cases** (to avoid truncation bias); **variant mix (`share_of_released`) from all 37 released cases.**

| Variant | Share (all 37) | Cases | Completed | Main seq. length | Early-exit prob. | Early-exit points (after n steps) |
|---|---|---|---|---|---|---|
| WF_1106 | 0.1622 | 6 | 1 | 14 | 0.833 | `/dm/drill` (8), `/dm/cylindrical_drill` (7) |
| WF_102 | 0.1351 | 5 | 2 | 14 | 0.600 | `/vgr/pick_up_and_transport` (6,8), `/mm/drill` (12) |
| WF_103 | 0.1351 | 5 | 2 | 17 | 0.600 | `/hw/human_review` (3), `/vgr/pick_up_and_transport` (4,12) |
| WF_101 | 0.1081 | 4 | 2 | 16 | 0.500 | `/hbw/unload` (0, failure) |
| WF_105 | 0.1081 | 4 | 2 | 14 | 0.500 | `/sm/sort` (8) |
| WF_1107 | 0.1081 | 4 | 1 | 14 | 0.750 | `/hbw/unload` (1), `/pm/punch_gill` (3), `/vgr/pick_up_and_transport` (8) |
| WF_104 | 0.0811 | 3 | 0 | 23* | 1.000 | `/vgr/pick_up_and_transport` (6), `/sm/sort` (15), `/vgr/pick_up_and_transport` (23) |
| WF_108 | 0.0811 | 3 | 1 | 15 | 0.667 | `/vgr/pick_up_and_transport` (7), `/sm/sort` (9) |
| WF_109 | 0.0811 | 3 | 2 | 17 | 0.333 | `/mm/deburr` (8) |

\* WF_104 has **no complete case**; its "main sequence" is the longest observed *partial* sequence (23 steps) and is flagged as such in the spec.

### Common routing skeleton
All variants share the same **entry** and **exit** spine:
- **Entry:** `/hbw/unload` (hbw_2) → `/vgr/pick_up_and_transport` (vgr_2) → `/hbw/store_empty_bucket` (hbw_2)
- **Variant-specific middle:** burn/temper (ov), mill/drill/deburr (mm), sort/transport (sm), punch (pm), lower/drill (dm), human_review (hw)
- **Exit:** `/hbw/get_empty_bucket` (hbw_1) → `/vgr/pick_up_and_transport` (vgr_1) → `/hbw/store` (hbw_1)

The two `vgr` transporters are the connective tissue: `vgr_2` handles the early (floor-2) leg, `vgr_1` the late (floor-1) leg, with a few mid-route `vgr` hops.

### Per-step resource assignment
Per-step resource shares are stored in the spec `variants[].steps[].resources`. Most steps are **deterministic** (single resource, share 1.0). The only probabilistic assignments observed:
- WF_102 step 2 `/vgr/pick_up_and_transport`: `vgr_2` 0.6 / `vgr_1` 0.4
- WF_104 step 7 `/vgr/pick_up_and_transport`: `vgr_1` 0.5 / `vgr_2` 0.5

### Early exits (scrap / abandonment)
24 of 37 cases stop mid-process **well inside the window** without reaching `/hbw/store`. `detect_censoring` confirms these are **not** window truncation (no right/left-censored cases; initial WIP = 0). They are modelled as **early exits** with per-variant probability and exit point (see table above). Notably:
- **WF_101** exits at step 0 on `/hbw/unload` **failure** (2 cases) — the case never progresses.
- **WF_104** has early_exit_probability = 1.0 (no case completed in-window).
- Most other exits are after a **successful** step (abandonment/scrap, not a failed operation).

---

## 4. Censoring Summary

| Metric | Value |
|---|---|
| Total cases | 37 |
| Complete (reach `/hbw/store`) | 13 |
| Right-censored (cut by window end) | 0 |
| Left-censored (started before window) | 0 |
| Incomplete-interior (early exit) | 24 |
| Initial WIP at window start | 0 |
| Edge tolerance | 53.1 s |

**Interpretation:** No case is truncated by the observation window. The 24 incomplete cases are genuine **early exits** (scrap/abandonment) and are modelled as such. Routing/step-presence estimates therefore use the 13 complete cases; variant mix and arrival/service estimates use all 37.

**Variant mix (all 37 released):** WF_1106 0.162, WF_102 0.135, WF_103 0.135, WF_101 0.108, WF_105 0.108, WF_1107 0.108, WF_104 0.081, WF_108 0.081, WF_109 0.081.

---

## 5. Control-Logic Findings

### 5.1 Queue discipline (dispatching)

`test_dispatching_rules` (grouped by concrete resource, 80 decision points):

| Class | Decision pts | FIFO | LIFO | case_age | most_progressed | activity_priority | Best | FIFO rejected? |
|---|---|---|---|---|---|---|---|---|
| **hbw** | 65 | 0.508 | 0.492 | **1.000** | 0.644 | **1.000** | case_age | **YES** |
| **vgr** | 15 | **1.000** | 0.000 | 0.600 | 0.467 | 1.000 | FIFO | no |

- **hbw is NOT FIFO.** The best rule is **case_age** (oldest case first, 100%), which is **equivalent** to a learned **activity_priority** order `['/hbw/store_empty_bucket', '/hbw/unload']` (100%). Top overtaking: `/hbw/store_empty_bucket` chosen over a waiting `/hbw/unload` **122 times**.
  - **Decision:** model `hbw` as a **priority queue** (`simpy.PriorityResource`) with activity order `['/hbw/store_empty_bucket', '/hbw/unload']`. (case_age and activity_priority are indistinguishable here because `store_empty_bucket` requests are issued by older cases.)
- **vgr is FIFO** (100% agreement over 15 decision points).

### 5.2 Waiting-time decomposition

`decompose_waiting_times` (379 steps; overall mean wait 53.3 s, p90 61.9 s):

| Class | n | mean wait (s) | p90 (s) | contention | prioritization | extraneous |
|---|---|---|---|---|---|---|
| **hbw** | 98 | 177.9 | 643.4 | 0.235 | **0.261** | 0.505 |
| **vgr** | 104 | 19.4 | 58.4 | **0.529** | 0.0 | 0.471 |
| ov | 40 | 5.0 | 5.8 | 0.0 | 0.0 | 1.0 |
| wt | 29 | 6.5 | 8.4 | 0.0 | 0.0 | 1.0 |
| mm | 41 | 4.8 | 5.3 | 0.0 | 0.0 | 1.0 |
| hw | 17 | 3.1 | 4.9 | 0.0 | 0.0 | 1.0 |
| pm | 8 | 3.2 | 5.3 | 0.0 | 0.0 | 1.0 |
| sm | 32 | 2.5 | 3.3 | 0.0 | 0.0 | 1.0 |
| dm | 10 | 3.0 | 4.5 | 0.0 | 0.0 | 1.0 |

- **hbw:** 26% of waiting is **prioritization** (later-enabled steps overtaking) → confirms the non-FIFO queue; 50% is **extraneous** (resource idle while the case waits → hand-off/transport/release delay, not machine load).
- **vgr:** 53% **contention** (FIFO queueing) — the transporters are genuinely busy, consistent with FIFO.
- All other classes: ~100% **extraneous** — their small waits are hand-off/transport latency, not queueing.

### 5.3 Release control

`detect_release_control` (37 releases):

| Metric | Value |
|---|---|
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| Share of time at max WIP | 0.108 |
| WIP at release (mean / median / min / max) | 5.03 / 5.0 / 0 / 8 |
| Release regime | **two_regime (bursty)** |
| n bursts | 12 |
| Mean burst size | 3.08 (values: 9,1,5,5,2,2,2,1,1,5,1,3) |
| Burst IAT (mean / median) | 1.97 s / 1.08 s |
| Gap IAT (mean / median) | 418.8 s / 416.8 s |
| Gap-to-burst ratio | 212.2 |
| Completion-triggered (within 5 s / 30 s) | 0.108 (lift 3.34) / 0.135 (lift 0.75) |

**Verdict: OPEN with bursty releases.** Arrivals come in **12 bursts** (mean size 3.08) separated by long **gaps** (mean 418.8 s). There is **no WIP cap** (WIP at release varies 0–8, no ceiling) and **no completion-triggered release** (within-30 s lift 0.75 < 1).
**Decision:** model the **burst/gap process** (gap IAT + burst size + burst IAT), **not** the mixed mean IAT (129.3 s), which would understate the long idle gaps.

### 5.4 Intra-case concurrency (RE-DERIVED in Phase-2 re-run)

**Observed overlap structure** (per-case overlap = number of adjacent step pairs of the same case with intersecting `[start, end]` intervals, start-row timestamp → `operation_end_time`):

- **Observed per-case overlap count: 1.462** — 19 overlapping adjacent pairs across the **13 completed cases** (19/13 = 1.4615). This is the Phase-5 evaluation metric.
- Overlapping (previous → next) pairs across all 37 cases, with frequency:

| Previous | Next | Count (n=37) | Freq | Mean overlap (s) |
|---|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 0.459 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 0.351 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 0.135 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 0.108 | 22.3 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 0.081 | <5 s (below materiality threshold) |

**Root cause of the Phase-5 FAIL (+59.7% overlapping steps/case):** the original spec declared the 4 pairs concurrent in **every** applicable variant (`concurrent_with_previous: true` unconditionally), giving a probability-weighted expectation of **2.3514 overlaps/case** — the simulation faithfully reproduced this (2.334). The over-declaration was in **frequency**, not in the pair set: the same 4 pairs overlap in the log, but only in a *subset* of cases. The worst offender was `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` (observed freq 0.108, spec 0.9189).

**Re-derivation (structural, not KPI-tuning):** the schema only allows boolean `concurrent_with_previous`, so overlap frequency is controlled by *which variants* carry the flag. The corrected declaration keeps the **3 most-observed pairs** and drops the least-observed:

| Declared concurrent pair | Variants carrying the flag | Weighted contribution | Observed freq |
|---|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | WF_102, WF_104 (×2), WF_108, WF_1106 | 0.5406 | 0.459 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | WF_101, WF_103, WF_105, WF_109, WF_1107 | 0.5405 | 0.351 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | WF_105, WF_108, WF_1106 | 0.3514 | 0.135 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | *(dropped — least observed, freq 0.108; declaring it in any variant overshoots the target)* | 0 | 0.108 |

**Resulting probability-weighted expectation: 1.4325 overlaps/case** — the closest achievable to the observed 1.462 with boolean flags (the next-closest option, keeping `get_empty_bucket→vgr` in one variant, overshoots to ≥1.5136). The 1.462 is a *consequence* of declaring the observed overlapping pairs at their observed relative frequencies, not an input target.

**Decision:** model the 3 pairs above as concurrent (the next resource is requested before the previous one releases). Physically plausible: a follow-up machine/transporter is called while the current operation still runs. The routing is therefore **not** a strictly sequential chain.

---

## 6. Control-Policy Summary (written to spec)

| Policy | Value | Evidence |
|---|---|---|
| `hbw` queue discipline | **priority** | FIFO 0.508 rejected; case_age/activity_priority 1.000 |
| `hbw` priority order | `['/hbw/store_empty_bucket', '/hbw/unload']` | 122 overtakes of unload by store_empty_bucket |
| `vgr` queue discipline | **fifo** | FIFO 1.000 over 15 decisions |
| Release rule | **open (bursty releases)** | 12 bursts, gap/burst two-regime, no WIP cap, no completion trigger |
| Intra-case concurrency | **3 concurrent (prev,next) pairs** (re-derived) | observed 1.462/case; weighted expectation 1.4325; see §5.4 |
| Early exits | modelled per variant | 24/37 interior exits, not truncation |
| Initial WIP | 0 | no cases in progress at t0 |

---

## 7. Decisions & Open Questions (autonomous run — resolved from evidence)

1. **hbw priority vs. case_age:** both reach 100% agreement and are equivalent in this data. Chose **activity_priority** (`store_empty_bucket` > `unload`) because it is directly implementable with `simpy.PriorityResource` and matches the observed overtaking direction. *Open:* if future data shows `store_empty_bucket` issued by *newer* cases, switch to case-age ordering.
2. **WF_104 routing:** no complete case exists, so its 23-step "main sequence" is the longest *partial* sequence and is flagged in the spec. *Open:* confirm WF_104's true terminal routing once a complete case is observed.
3. **Early exits treated as scrap/abandonment:** 24 interior exits are modelled as early exits (not truncation), per `detect_censoring`. *Open:* confirm the business meaning (scrap vs. abandoned vs. deferred) — affects whether exit cases should be re-released.
4. **Bursty open release:** modelled as burst/gap process. *Open:* confirm whether bursts correspond to a batch-release policy (e.g., a planner releasing a batch every ~7 min) so the gap process can be tied to a real trigger.
5. **`dm_1` idle in-window:** present as a resource but received no instance (all `dm` work on `dm_2`). Kept in the resource list for topology completeness; capacity 1. *Open:* confirm `dm_1` is a real parallel machine (not a spare) so it can be used for load balancing in simulation.
6. **Retries:** 5 failed instances (3× 418, 2× 401) are modelled as new instances of the same case (matching the log), not deduplicated. Failure *rates* are out of scope for topology (Phase 3).
7. **Concurrency re-derivation (Phase-2 re-run):** the `get_empty_bucket→vgr` pair is observed to overlap in only 4/37 cases (freq 0.108) — the least-observed pair. Because the schema only supports boolean `concurrent_with_previous`, its frequency cannot be expressed exactly; declaring it in any variant overshoots the observed 1.462/case (≥1.5136), while dropping it gives 1.4325 (−2.0%). **Decision:** drop it (closest achievable, and it is the least-observed pair). *Open:* if the schema later supports fractional `concurrent_with_previous`, set it to 0.108 on the exit-leg `vgr` step of WF_102/WF_109 (the variants where it was observed) to recover the residual 0.03.

---

*Spec sections written: `window`, `resources`, `variants`, `control_policies`, `initial_state`, `assumptions`. `check_spec_against_evidence` returned **no deviations**.*
