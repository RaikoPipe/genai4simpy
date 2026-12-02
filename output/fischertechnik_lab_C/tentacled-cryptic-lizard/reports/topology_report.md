# Topology & Control-Logic Report — fischertechnik_lab_C

Run dir: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/tentacled-cryptic-lizard/`
Window: 2021-07-01 18:48:23 → 20:19:24 UTC (5461.5 s ≈ 91 min) · 37 cases · 379 activity instances · 9 variants · 21 activities · 15 resources

## 1. System Topology

Two parallel production lines (tracks) plus shared material-handling and single-instance shop-floor stations:

- **Line 1**: `ov_1` (oven), `mm_1` (mill), `wt_1` (workpiece transport), `sm_1` (sorting/transport)
- **Line 2**: `ov_2`, `mm_2`, `wt_2`, `sm_2`
- **Shared at the exchange point**: `vgr_1`/`vgr_2` (vertical gantry robots) and `hbw_1`/`hbw_2` (high-bay warehouses)
- **Single-instance, unpaired**: `pm_1` (punch, shop-floor-1 only), `hw_1` (human review, shop-floor-1 only), `dm_2` (drill-mill, shop-floor-2 only)

### Resources (all capacity 1)

| Resource | Class | Role (from data) |
|---|---|---|
| hbw_2 | hbw | Raw-material warehouse: `/hbw/unload` (37×), `/hbw/store_empty_bucket` (34×) |
| hbw_1 | hbw | Finished-goods warehouse: `/hbw/get_empty_bucket` (14×), `/hbw/store` (13×, terminal) |
| vgr_2 | vgr | Initial pick-up from hbw_2 for **every** case (36×) |
| vgr_1 | vgr | All subsequent transports, line-1/finishing side (68×) |
| ov_1 / ov_2 | ov | Oven: burn (14/18), temper (8, line-1 only) |
| mm_1 / mm_2 | mm | Mill: mill (7/4), deburr (14/5), drill (0/8), transport_from_to (1/2) |
| wt_1 / wt_2 | wt | Workpiece transport (14/15) |
| sm_1 / sm_2 | sm | Sorting/transport: sort (6/7), transport (9/10) |
| pm_1 | pm | Punch: gill (4), recesses (2), ribbing (2) — shop-floor-1 only |
| hw_1 | hw | Human review (17) — shop-floor-1 only |
| dm_2 | dm | Drill-mill: drill (4), cylindrical_drill (2), lower (4) — shop-floor-2 only |

**Line assignment is consistent within a case's machining block**: WF_101/103/105/109/1107 → line 1; WF_102/104/108/1106 → line 2. Every case starts at hbw_2 (vgr_2) and ends at hbw_1 (vgr_1), so the two lines are linked only for workpiece exchange via the shared vgr/hbw pool.

## 2. Variant Routing (complete cases)

| Variant | p (released) | Complete | Main sequence (abridged) | Early exit (scrap) |
|---|---|---|---|---|
| WF_101 | 0.108 | 2/4 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket → vgr → vgr → store | 0.5 (2/4, at `/hbw/unload`, failure) |
| WF_102 | 0.135 | 2/5 | unload → vgr → store_empty_bucket → burn → wt → drill → sm/transport → dm/lower → vgr → human_review → get_empty_bucket → vgr → vgr → store | 0 |
| WF_103 | 0.135 | 2/5 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm/transport → pm/punch_recesses → vgr → human_review → get_empty_bucket → vgr → vgr → store | 0.333 (1/3, at `/vgr`, failure) |
| WF_104 | 0.081 | 0/3 | unload → vgr → store_empty_bucket → burn → wt → sort → vgr → vgr → wt → deburr → sm/transport → pm/punch_gill → vgr → human_review → **rework: vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → vgr** (no complete case; longest partial sequence) | 0 (rework loop, not scrap) |
| WF_105 | 0.108 | 2/4 | unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store | 0 |
| WF_108 | 0.081 | 1/3 | unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → vgr → get_empty_bucket → vgr → store | 0 |
| WF_109 | 0.081 | 2/3 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm/transport → pm/punch_ribbing → vgr → human_review → get_empty_bucket → vgr → vgr → store | 0 |
| WF_1106 | 0.162 | 1/6 | unload → vgr → store_empty_bucket → burn → wt → mm/transport_from_to → sm/transport → dm/drill → vgr → human_review → vgr → get_empty_bucket → vgr → store | 0 |
| WF_1107 | 0.108 | 1/4 | unload → vgr → store_empty_bucket → vgr → burn → mm/transport_from_to → sm/transport → pm/punch_gill → vgr → human_review → get_empty_bucket → vgr → vgr → store | 0.333 (1/3, at `/vgr`, failure) |

Common skeleton: `hbw_2/unload → vgr_2 pick → hbw_2/store_empty_bucket → [line machining block] → vgr_1 → hw_1/human_review → hbw_1/get_empty_bucket → vgr_1 → hbw_1/store`.

**WF_104 rework loop**: after `/hw/human_review` the case returns to line 2 for a second burn → mill → sort cycle (observed in WF_104_18, 23 steps). Modelled as a genuine quality-rework cycle in the main sequence, not an early exit.

**WF_1106 conditional routing**: single process model with alternatives — `dm/drill` vs `dm/cylindrical_drill`, optional `wt` and `mm/transport_from_to` (step presence from complete cases: drill 1.0, cylindrical_drill 0.0; the 5 incomplete cases show the alternatives).

## 3. Censoring Summary

- **No window-edge censoring**: 0 right-censored, 0 left-censored, initial WIP = 0.
- **24 of 37 cases end inside the window without `/hbw/store`** — these are NOT window truncation. Classified via `lifecycle:state`:
  - **4 real scrap** (last activity ends in `failure`): WF_101_26, WF_101_28 (`/hbw/unload`, "workpiece not in HBW"); WF_103_27, WF_1107_13 (`/vgr`, NFC mismatch). → modelled as early exits.
  - **19 missing data** (last activity ends in `success` but no terminal step): dropped from routing/variant-mix estimation, NOT modelled as early exits (per context-file decision).
  - **1 mid-case failure that continues**: WF_104_17 fails a `/vgr` step at step 14 but continues to step 15 — a transient failure, not a terminal scrap.
- Routing probabilities and step presence estimated from the 13 complete cases only.

## 4. Control-Logic Findings

### Queue discipline (test_dispatching_rules, 80 decision points)
- **hbw: FIFO rejected** (50.8% agreement). Best rule: `case_age` (100%), equivalent `activity_priority` (100%); learned priority order `[/hbw/store_empty_bucket, /hbw/unload]` — the short bucket-return step overtakes the long unload 122 times. → modelled as `simpy.PriorityResource`.
- **vgr: FIFO** (100% agreement over 15 decisions).
- All other classes: no contention observed (waiting while idle), discipline not identifiable.

### Waiting-time decomposition (decompose_waiting_times, 379 steps)
- Overall mean wait 53.3 s; **hbw dominates**: mean 177.9 s (p90 643 s), 26% prioritization (overtaking), 50% extraneous (resource idle — hand-off/transport/release), 24% contention.
- **vgr**: mean 19.4 s, 53% contention (genuine FIFO queueing), 47% extraneous.
- All other classes (dm, hw, mm, ov, pm, sm, wt): 100% extraneous — waiting is upstream (transport/hand-off), not resource-limited.

### Release control (detect_release_control, 37 releases)
- **Verdict: open (bursty releases)** — no WIP cap, not completion-triggered (within-5 s lift 3.3 but within-30 s lift 0.75 < 1).
- Two-regime arrivals: 12 bursts, mean size 3.08 (values 1–9), burst IAT mean 1.97 s, gap IAT mean 418.8 s (gap/burst ratio 212). Max WIP 9, time-avg WIP 6.07.
- Burst/gap parameters are arrival-distribution inputs (Phase 3), not topology.

### Intra-case concurrency (detect_intra_case_concurrency)
- Material: 1.05 overlapping steps/case (1.46 in complete cases), 81% of cases affected. The next step is requested before the previous releases its resource.
- Modelled concurrent (previous → next) pairs:
  - `/hbw/store_empty_bucket` → `/ov/burn` (17×, mean overlap 35.5 s)
  - `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` (13×, 28.8 s)
  - `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` (5×, 17.2 s)
  - `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` (4×, 22.3 s)

## 5. Deviations from Tool Defaults (all justified, logged)

The deterministic early-exit estimator counts **all** incomplete cases as early exits (e.g. WF_104 1.0, WF_1106 0.83). Per the context-file decision, only failure-ending cases are real scrap; the 19 success-ending incomplete cases are missing data. Corrected early-exit probabilities: WF_101 0.5, WF_103 0.333, WF_1107 0.333, all others 0. `check_spec_against_evidence` flags exactly these 8 variants; each is a logged, justified override (source: context_file + `lifecycle:state` evidence).

## 6. Assumptions (recorded in spec `assumptions`)

1. Two lines (ov/mm/wt/sm ×2) are separate capacity pools; a case stays on one line for its machining block.
2. vgr and hbw are shared at the exchange point (vgr_2 = raw-material side, vgr_1 = finishing side; hbw_2 = raw, hbw_1 = finished goods) — confirmed from data, not per-track.
3. pm_1, hw_1 (shop-floor-1) and dm_2 (shop-floor-2) are single-instance, unpaired.
4. All 15 resources capacity 1.
5. hbw priority queue `[/hbw/store_empty_bucket, /hbw/unload]`; vgr FIFO.
6. Open bursty release (no controller).
7. Early exits only for failure-ending cases; success-ending incomplete cases = missing data.
8. WF_104 rework loop modelled as a rework cycle (no complete case → longest partial sequence used).
9. WF_1106 = single model with conditional routing.
10. Initial WIP 0; no observed case ids/timestamps used as model inputs.

## 7. Open Questions

None unresolvable from data + context. Noted for Phase 3 (distribution fitting):
- Burst/gap arrival parameters (mean burst size 3.08, burst IAT 1.97 s, gap IAT 418.8 s) need a fitted distribution.
- WF_104 has no complete case; its rework-loop tail (steps 15–23) is inferred from one partial case (WF_104_18) — the terminal `hbw_1/store` step is assumed by analogy with all other variants.
- WF_1106's conditional routing (drill vs cylindrical_drill) is based on 1 complete case + 5 partial cases; branch probabilities are not estimable from this window.
