# Topology Report — fischertechnik_lab_A (luminous-cordial-zebra)

**Phase 2 — Topology & Control-Logic Discovery**
Window: 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (T = 3183.2 s) · 18 cases · 192 activity instances · 9 variants · 15 resources

---

## 1. System Overview

A two-line workpiece-processing cell. Each case (workpiece batch) is unloaded from a bucket at `hbw_2`, transported by a VGR, processed through a variant-specific sequence of machine operations (burn, temper, mill, drill, deburr, sort, transport, punch, lower, cylindrical drill), reviewed at a human workstation, and returned to the warehouse via the canonical end sequence at `hbw_1`.

- **First activity** (case start): `/hbw/unload` at `hbw_2` (17/18 cases; WF_104_20 starts mid-line with a VGR transport — see §4).
- **Terminal activity** (case completion): `/hbw/store` at `hbw_1`.
- **Two processing lines**: line 1 (`ov_1, mm_1, sm_1, wt_1, pm_1`) and line 2 (`ov_2, mm_2, sm_2, wt_2, dm_2`), plus shared `hbw_1/hbw_2`, `vgr_1/vgr_2`, `hw_1`.

## 2. Resources

| Resource | Class | Capacity | Role |
|---|---|---|---|
| hbw_1 | hbw | 1 | Warehouse (return side): get_empty_bucket, store |
| hbw_2 | hbw | 1 | Warehouse (inbound side): unload, store_empty_bucket |
| vgr_1 | vgr | 1 | VGR — all transports except the first of a case |
| vgr_2 | vgr | 1 | VGR — first transport of a case (exceptions: WF_104_20, WF_108_17) |
| ov_1 / ov_2 | ov | 1 each | Laser: burn, temper (line 1 / line 2) |
| mm_1 / mm_2 | mm | 1 each | Milling: mill, deburr, drill, transport_from_to |
| sm_1 / sm_2 | sm | 1 each | Sorting machine: sort, transport |
| wt_1 / wt_2 | wt | 1 each | Workpiece transport |
| pm_1 | pm | 1 | Punching: punch_recesses, punch_gill, punch_ribbing |
| dm_2 | dm | 1 | Drilling: lower, cylindrical_drill |
| hw_1 | hw | 1 | Human review workstation |

All capacities = 1 (single concrete resource per class observed; no parallel servers evidenced).

## 3. Censoring & Case Completeness

| Category | Count | Cases |
|---|---|---|
| Complete (reach `/hbw/store`) | 3 | WF_101_30, WF_102_31, WF_1106_22 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior (end inside window, no terminal activity) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| Left-censored / initial WIP | 0 | — |

**Interpretation (binding context decision):** the 12 "incomplete interior" cases are **not** scrap/abandonment. Per the authoritative context, the end-of-process warehouse-return sequence (`hbw_1/get_empty_bucket`, `hbw_1/store`, associated VGR transports) is **canonical for every variant** and any absence is **time-window truncation**. Every incomplete case ends at or just before the return sequence (last step is `human_review`, a return VGR transport, or `get_empty_bucket`), with a terminal `complete` transition and no pending scheduled events — consistent with the log simply ending before the return finished. Consequently **no early-exit branches are modelled** (this overrides the `detect_censoring` "incomplete_interior" flag; logged as a justified deviation).

The 4 named incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are **excluded from routing inference only** and retained for arrival/service-time estimation.

**Consequence:** only 3 complete cases exist, so per-variant routing is estimated from the longest observed (partial) sequence + canonical tail. Per-variant confidence is **low** (n = 1–2 cases per variant) — flagged for the fitting phase.

## 4. Variant Routing (9 variants)

Variant mix (all 18 released cases): WF_101/102/103/105/1106/1107 ≈ 0.133 each (2 cases), WF_104/108/109 ≈ 0.067 each (1 case).

Common skeleton: `hbw_2/unload → vgr_2 transport → hbw_2/store_empty_bucket → vgr_1 transport → [variant core] → hw_1/human_review → vgr_1 → hbw_1/get_empty_bucket → vgr_1 → hbw_1/store`.

| Variant | p | Core (between first vgr_1 transport and human_review) | Line |
|---|---|---|---|
| WF_101 | 0.133 | ov_1/burn → ov_1/temper → mm_1/mill → mm_1/deburr → sm_1/sort | 1 |
| WF_102 | 0.133 | wt_2 → mm_2/drill → sm_2/transport → dm_2/lower → (store_empty_bucket) | 2 |
| WF_103 | 0.133 | ov_1/burn → ov_1/temper → wt_1 → mm_1/mill → mm_1/deburr → sm_1/transport → pm_1/punch_recesses | 1 |
| WF_104 | 0.067 | **cross-line**: vgr_2 → hbw_2/store_empty_bucket → ov_2/burn → wt_2 → mm_2/mill → sm_2/sort → vgr_2 → vgr_1 → wt_1 → mm_1/deburr → sm_1/transport → pm_1/punch_gill | 2→1 |
| WF_105 | 0.133 | ov_1/burn → wt_1 → mm_1/deburr → sm_1/sort | 1 |
| WF_108 | 0.067 | ov_2/burn → wt_2 → mm_2/drill → mm_2/deburr → sm_2/sort → vgr_2 → vgr_1 | 2 |
| WF_109 | 0.067 | ov_1/burn → ov_1/temper → wt_1 → mm_1/mill → mm_1/deburr → sm_1/transport → pm_1/punch_ribbing | 1 |
| WF_1106 | 0.133 | ov_2/burn → wt_2 → hbw_1/get_empty_bucket → mm_2/transport_from_to → sm_2/transport → dm_2/cylindrical_drill | 2 |
| WF_1107 | 0.133 | ov_1/burn → wt_1 → mm_1/drill → sm_1/transport → pm_1/punch_ribbing | 1 |

Notes:
- **WF_104** has no `/hbw/unload` and routes line 2 → line 1 (two-stage design, intentional per context; cross-line routing allowed for WF_104 only).
- **WF_1106** main sequence from the single complete case (WF_1106_22); WF_1106_21 (store_empty_bucket, no burn) is an alternative routing not modelled as a branch (n=1).
- **VGR role rule**: vgr_2 = first transport, vgr_1 = rest; documented exceptions honored (WF_104_20, WF_108_17 use vgr_2 for a second transport).
- **Sorting ejection position** is stochastic: uniform over {1,2,3}.

## 5. Control Logic

### 5.1 Queue discipline
| Class | FIFO agreement | Best rule | Decision |
|---|---|---|---|
| hbw | 0.559 (34 decisions) | **activity_priority 0.971** | **Priority queue**: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| vgr | 1.0 (10 decisions) | FIFO | FIFO |
| all others | — | no contention (100% extraneous waiting) | plain capacity-1, FIFO |

FIFO is **rejected for hbw**: the warehouse prioritizes return-side operations (store, store_empty_bucket) over new-case unloads — 55 overtakes of `/hbw/unload` by `/hbw/store_empty_bucket` observed.

### 5.2 Waiting-time decomposition (192 steps)
- Overall: mean wait 79.1 s, p90 139.4 s; **64% extraneous** (resource idle while case waits), 20% contention, 15% prioritization.
- **hbw** is the dominant delay source: mean 289 s, p90 924 s (64% extraneous — hand-off/transport/release, not queueing).
- **vgr**: mean 26.4 s, 46% contention (real queueing on the two VGRs).
- All machine classes (mm, ov, sm, wt, pm, dm, hw): 100% extraneous, waits < 11 s p90 — no machine-side queueing.

### 5.3 Release control
- **Verdict: open (bursty releases)** — no WIP cap, no completion trigger (0% of releases within 5 s/30 s of a completion; lift 0.0).
- Two-regime arrivals: **burst IAT** mean 1.59 s (n=11, median 0.91 s), **gap IAT** mean 377.46 s (n=6, median 299.4 s); burst sizes [8,1,1,2,2,3,1], mean 2.57. Max WIP 12, time-averaged WIP 7.09.
- Model the gap process between bursts; do not use the mixed mean IAT (134 s).

### 5.4 Intra-case concurrency
Material overlap (50% of cases; up to ~40 s mean overlap) — next step requested before previous releases its resource:
- `/hbw/store_empty_bucket` → `/ov/burn` (4 cases, 38.7 s)
- `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` (3 cases, 35.1 s)
- `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` (2 cases, 26.5 s)

Modelled as concurrent steps (request next resource before releasing current), not a strictly sequential chain.

### 5.5 Failures
8 failed attempts (7× HTTP 418 precondition, 1× HTTP 401 auth) across 7 cases. Per context these are **retryable**: the operation retries under a new event_id and eventually succeeds; the workpiece continues. Failure/retry rates are out of scope for topology.

## 6. Initial State
- WIP at window start: **0** (no left-censored cases). Simulation starts empty.
- Excluded from routing estimation: WF_104_21, WF_108_18, WF_109_16, WF_1107_17.

## 7. Deviations from Tool Evidence (justified, logged)
1. **No early exits** despite 12/18 cases ending mid-process inside the window — context file: return sequence is canonical, absence = truncation. (Overrides `detect_censoring` incomplete_interior flag.)
2. **Canonical tail appended** to truncated variants' sequences (tool `main_sequence` = longest observed partial sequence, missing the return tail).
3. **WF_1107_17 added** to `excluded_from_estimation` (context names 4 cases; tool carried 3).

## 8. Open Questions / Low-Confidence Items
- Per-variant routing rests on 1–2 cases per variant (3 complete cases total) — routing probabilities and step presence are low-confidence; pooling or longer observation recommended before fitting.
- WF_1106 alternative routing (WF_1106_21: store_empty_bucket, no burn) unmodelled (n=1).
- hbw priority order learned from 34 decision points; the store > store_empty_bucket > get_empty_bucket > unload ranking is leave-one-out validated (97%) but the underlying policy (e.g. "return before new intake") should be confirmed with the process owner.
- Burst/gap arrival parameters estimated from 7 bursts / 6 gaps — small sample.
