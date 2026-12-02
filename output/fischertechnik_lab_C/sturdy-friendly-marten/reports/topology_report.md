# Topology & Control-Logic Report — fischertechnik_lab_C (run: sturdy-friendly-marten)

**Window:** 2021-07-01 18:48:23.23 → 20:19:24.73 UTC (horizon ≈ 5,461.5 s)
**Data:** 379 activity instances, 37 cases, 21 activities, 15 resources, 9 process-model variants (WF_101…WF_1107).
**First activity:** `/hbw/unload` · **Terminal activity:** `/hbw/store`

---

## 1. Censoring / Truncation Handling

`detect_censoring` found **no window-edge truncation**:
- Right-censored: **0** · Left-censored: **0** · Initial WIP at window start: **0**
- Complete cases (reached `/hbw/store`): **13 / 37**
- Interior incomplete cases (no terminal activity): **24**

All 24 incomplete cases end **≥ 146 s before the window end** (nearest: WF_103_28 at 146 s), so they are **not** window truncation — they are **early exits** (scrap / abandonment). Every one has a recorded final `lifecycle:state`, so the context rule "drop 1–2 stubs ending on a non-terminal activity with no complete/failure" has **nothing to drop** (no missing-data stubs exist).

Split by final state:
- **5 failure-ending → true scrap:** WF_101_26, WF_101_28 (both `/hbw/unload` failure), WF_103_27, WF_104_17, WF_1107_13 (all `/vgr/pick_up_and_transport` failure).
- **19 success-ending → early exit / abandonment** (workpiece removed after a successful step, e.g. after `/dm/drill`, `/sm/sort`, `/mm/deburr`, `/pm/punch_gill`, `/hw/human_review`).

**Consequence:** routing probabilities, step-presence and per-variant sequences are estimated from **complete cases only** (the tools do this); early exits are modelled as mid-process stops. Arrival/service-time estimation may use all cases. No case ids or timestamps are hard-coded into the spec.

---

## 2. Resource Inventory & Capacities

15 concrete resources, all **capacity 1**, in 9 classes. Two parallel tracks (suffix `_1` / `_2`) plus single-instance and shared stations.

| Resource | Class | Track | Activities (n instances) |
|---|---|---|---|
| `hbw_2` | hbw | **shared – infeed** | `/hbw/unload` (37), `/hbw/store_empty_bucket` (34) |
| `hbw_1` | hbw | **shared – outfeed** | `/hbw/get_empty_bucket` (14), `/hbw/store` (13) |
| `vgr_2` | vgr | **shared – infeed transport** | `/vgr/pick_up_and_transport` (36) |
| `vgr_1` | vgr | **shared – main/outfeed transport** | `/vgr/pick_up_and_transport` (68) |
| `ov_1` | ov | track 1 | `/ov/burn`, `/ov/temper` (22) |
| `ov_2` | ov | track 2 | `/ov/burn` (18) |
| `mm_1` | mm | track 1 | `/mm/deburr`, `/mm/mill`, `/mm/transport_from_to` (22) |
| `mm_2` | mm | track 2 | `/mm/deburr`, `/mm/drill`, `/mm/mill`, `/mm/transport_from_to` (19) |
| `wt_1` | wt | track 1 | `/wt/pick_up_and_transport` (14) |
| `wt_2` | wt | track 2 | `/wt/pick_up_and_transport` (15) |
| `sm_1` | sm | track 1 | `/sm/sort`, `/sm/transport` (15) |
| `sm_2` | sm | track 2 | `/sm/sort`, `/sm/transport` (17) |
| `pm_1` | pm | **single (shop-floor-1 only)** | `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` (8) |
| `dm_2` | dm | **single (shop-floor-2 only)** | `/dm/drill`, `/dm/cylindrical_drill`, `/dm/lower` (10) |
| `hw_1` | hw | **single** | `/hw/human_review` (17) |

**Track / sharing resolution (context question):** `ov`/`mm`/`wt`/`sm` are confirmed paired per track. `pm_1` and `hw_1` are single-instance (shop-floor-1), `dm_2` single-instance (shop-floor-2). **`hbw` and `vgr` are SHARED between both tracks at the exchange point, not per-track** — the data shows a functional infeed/outfeed split rather than a track split:
- `hbw_2` serves **infeed** (`/hbw/unload`, `/hbw/store_empty_bucket`) for both tracks; `hbw_1` serves **outfeed** (`/hbw/get_empty_bucket`, `/hbw/store`) for both.
- `vgr_2` does **infeed** transport (first pick after unload); `vgr_1` does the **main/outfeed** transport (the bulk, 68 vs 36 instances).
Both tracks are fed and drained by these shared stations, so they are modelled as shared single-capacity resources, not as per-track pairs.

---

## 3. Process Variants & Routings

9 variants. Shares below are over **released** cases (all 37). Main sequences are from **complete cases**; per-step resources are the observed resource shares. Early-exit probabilities are the share of that variant's cases that stop before `/hbw/store`.

| Variant | Share | Completed | Early-exit P | Main sequence (complete cases) |
|---|---|---|---|---|
| WF_101 | 0.108 | 2/4 | 0.50 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket → vgr → vgr → store |
| WF_102 | 0.135 | 2/5 | 0.60 | unload → vgr → store_empty_bucket → burn → wt → drill → sm/transport → dm/lower → vgr → human_review → get_empty_bucket → vgr → vgr → store |
| WF_103 | 0.135 | 2/5 | 0.60 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm/transport → pm/punch_recesses → vgr → human_review → get_empty_bucket → vgr → vgr → store |
| WF_104 | 0.081 | 0/3 | 1.00 | (no complete case) longest partial: unload → vgr → store_empty_bucket → burn → wt → sort → vgr → vgr → wt → deburr → sm/transport → pm/punch_gill → vgr → human_review → vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → vgr — **contains a rework loop** |
| WF_105 | 0.108 | 2/4 | 0.50 | unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store |
| WF_108 | 0.081 | 1/3 | 0.67 | unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → vgr → get_empty_bucket → vgr → store |
| WF_109 | 0.081 | 2/3 | 0.33 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm/transport → pm/punch_ribbing → vgr → human_review → get_empty_bucket → vgr → vgr → store |
| WF_1106 | 0.162 | 1/6 | 0.83 | unload → vgr → store_empty_bucket → burn → wt → mm/transport_from_to → sm/transport → dm/drill → vgr → human_review → vgr → get_empty_bucket → vgr → store |
| WF_1107 | 0.108 | 1/4 | 0.75 | unload → vgr → store_empty_bucket → vgr → burn → mm/transport_from_to → sm/transport → pm/punch_gill → vgr → human_review → get_empty_bucket → vgr → vgr → store |

**Common skeleton:** every variant starts `unload (hbw_2) → vgr (vgr_2) → store_empty_bucket (hbw_2)`, then a track-specific machining block (burn/temper/mill/deburr/drill/sort/transport/punch on the `_1` or `_2` machines), then converges on `human_review (hw_1) → get_empty_bucket (hbw_1) → vgr (vgr_1) → store (hbw_1)`.

**Early exits (modelled):**
- WF_101: 2 cases fail at `/hbw/unload` (step 0) → scrap at infeed.
- WF_102: exits after 6/8/12 steps at `/vgr/pick_up_and_transport` or `/mm/drill`.
- WF_103: exits after 3/4/12 steps at `/hw/human_review` or `/vgr/pick_up_and_transport`.
- WF_104: all 3 exit (after 6/15/23 steps) — see rework note.
- WF_105: both exit after 8 steps at `/sm/sort`.
- WF_108: exits after 7/9 steps at `/vgr/pick_up_and_transport` or `/sm/sort`.
- WF_109: exits after 8 steps at `/mm/deburr`.
- WF_1106: exits after 7/8 steps at `/dm/drill` or `/dm/cylindrical_drill`.
- WF_1107: exits after 1/3/8 steps at `/hbw/unload`, `/vgr/pick_up_and_transport` or `/pm/punch_gill`.

**Variant-specific notes:**
- **WF_104 rework loop (context: quality rework):** the longest partial sequence shows the part going through `human_review`, then a **second** `store_empty_bucket → burn → wt → mill → sort` block — i.e. a failed human review sends the part back for reprocessing. No WF_104 case completes within the window, so its main sequence is the longest observed partial sequence (flagged in the spec).
- **WF_1106 conditional routing (context: single process model):** observed cases differ in the mm/dm operations (`/mm/drill`, `/dm/cylindrical_drill`, `/mm/mill`, `/mm/deburr`, `/mm/transport_from_to`); the complete-case main sequence uses `mm/transport_from_to → sm/transport → dm/drill`.
- **Track assignment is variant-driven:** WF_101/103/105/109/1107 route through the `_1` machines; WF_102/104/108/1106 route through the `_2` machines (with shared hbw/vgr at both ends).

---

## 4. Control-Logic Findings

### 4.1 Queue discipline / dispatching (`test_dispatching_rules`, per resource)
- **`hbw`: FIFO REJECTED.** Over 65 decision points (32 with mixed activities): `case_age` **100%** and `activity_priority` **100%** vs FIFO **50.8%**. Learned activity priority: **`/hbw/store_empty_bucket` > `/hbw/unload`** (empty-bucket return on `hbw_2` overtakes new-part infeed; 122 overtakes observed). → Model `hbw` as a **priority queue** with that order.
- **`vgr`: FIFO consistent** (100% over 15 decision points, no mixed-activity points).
- All other classes: no mixed-activity contention → **FIFO**.

### 4.2 Waiting-time causes (`decompose_waiting_times`)
- Overall mean wait 53.3 s (p90 61.9 s); shares: contention 25.5%, prioritization 22.5%, extraneous 52.0%.
- **`hbw`** is the dominant bottleneck: mean wait **177.9 s** (p90 **643.4 s**), with 26.1% of waiting from later-enabled steps overtaking (non-FIFO) and 50.5% while the resource is idle (hand-off/transport/release). `/hbw/unload` alone: mean wait 465.1 s (p90 832.1 s).
- **`vgr`**: mean wait 19.4 s, 52.9% contention (FIFO queueing), 0% prioritization.
- `ov`, `wt`, `dm`, `hw`, `mm`, `pm`, `sm`: 100% of waiting is extraneous (resource idle while the case waits) → delay is hand-off/transport/release, not resource contention.

### 4.3 Release control (`detect_release_control`)
- **Verdict: open (bursty releases).** 37 releases, max WIP 9, time-avg WIP 6.07.
- Two-regime inter-arrival: **12 bursts** (mean burst size **3.08**, burst IAT mean **1.97 s**, median 1.08 s) separated by **gaps** (mean **418.8 s**, median 416.8 s). Gap-to-burst ratio ≈ 212.
- No WIP cap and no completion-triggered release (within-5 s lift 3.34 but within-30 s lift 0.75 < 1 → not completion-triggered).
- → Model an **open arrival stream with a burst/gap process** (gap IAT ~419 s, burst size ~3, burst IAT ~2 s), not a single mixed mean IAT.

### 4.4 Intra-case concurrency (`detect_intra_case_concurrency`)
- Material: **1.05 overlapping steps/case** (1.46 for completed cases), **81.1%** of cases have overlap, 10.3% of steps overlap.
- Top overlapping (previous → next) pairs, modelled as concurrent:
  1. `/hbw/store_empty_bucket` → `/ov/burn` (17×, mean overlap 35.5 s)
  2. `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` (13×, 28.8 s)
  3. `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` (5×, 17.2 s)
  4. `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` (4×, 22.3 s)
- Interpretation: the next resource is requested **before** the previous step releases its resource (follow-up prepared while the machine still works). → Model these pairs as concurrent SimPy processes, not a strictly sequential chain.

---

## 5. Spec Sections Written

- **window** — t0, horizon 5461.5 s, first `/hbw/unload`, terminal `/hbw/store`.
- **resources** — 15 resources, capacity 1, classes as in §2.
- **variants** — 9 variants with probabilities, per-step resources, `concurrent_with_previous` flags, and early-exit probabilities/points.
- **control_policies** — `hbw`: priority (order `store_empty_bucket` > `unload`); `vgr`: FIFO; release `open (bursty releases)`; intra-case concurrency pairs as in §4.4; evidence numbers recorded.
- **initial_state** — WIP at start 0, no in-progress cases, no excluded cases.
- **assumptions** — 8 modelling assumptions (censoring, early-exit split, resource sharing, queue discipline, release, concurrency, WF_104 rework, WF_1106 conditional routing).

`check_spec_against_evidence` → **no deviations**.

---

## 6. Open Questions / Assumptions to Confirm

1. **hbw/vgr sharing** — resolved as *shared with infeed/outfeed split* (hbw_2/vgr_2 infeed, hbw_1/vgr_1 outfeed) rather than per-track. If the physical layout instead gives each track its own hbw/vgr, the resource list and per-step resource shares would need to be re-paired. (Data supports shared: both tracks use the same hbw_1/hbw_2/vgr_1/vgr_2.)
2. **WF_104 rework loop** — modelled as a linear longest-partial sequence with a second burn/mill/sort block; no WF_104 case completes, so the exact rework trigger (failed `human_review`) and loop exit are inferred from the context statement, not observed end-to-end.
3. **Early-exit semantics** — the 19 success-ending interior cases are treated as abandonment/early removal (workpiece leaves after a successful step). If some of these are actually *missing downstream data* rather than real early exits, their early-exit probabilities would be overstated.
4. **Burst release** — burst/gap parameters are descriptive of this 91-minute window; a longer horizon would be needed to confirm the gap process is stationary.
