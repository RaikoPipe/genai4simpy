# Topology Report — Fischertechnik Lab B

**Window:** 2021-06-30 15:24:34 → 17:03:37 UTC (5,943.7 s ≈ 1 h 39 min) · 38 cases, 461 activity instances, 20 activities, 15 resources, 9 failures.
**First activity:** `/hbw/unload` · **Terminal activity:** `/hbw/store`

## 1. Resources

| Class | Resources | Capacity | Role in flow |
|---|---|---|---|
| hbw | hbw_1, hbw_2 | 1 each | Unload (hbw_2), store empty bucket (hbw_2), get empty bucket (hbw_1), store finished part (hbw_1) |
| vgr | vgr_1, vgr_2 | 1 each | Pick-up & transport (vgr_2 at start, vgr_1 mid/end) |
| ov | ov_1, ov_2 | 1 each | Burn, temper |
| wt | wt_1, wt_2 | 1 each | Pick-up & transport |
| mm | mm_1, mm_2 | 1 each | Mill, deburr, drill, transport_from_to |
| sm | sm_1, sm_2 | 1 each | Transport, sort |
| dm | dm_2 | 1 | Lower, cylindrical drill |
| pm | pm_1 | 1 | Punch gill / recesses / ribbing |
| hw | hw_1 | 1 | Human review (green button) |

All 15 resources have capacity 1. Usage (instances): vgr_1 85, hbw_2 74, vgr_2 42, mm_1 37, ov_1 35, hw_1 30, hbw_1 30, wt_1 27, sm_1 23, mm_2 17, sm_2 14, wt_2 14, pm_1 13, ov_2 12, dm_2 8.

## 2. Censoring / window edges

- **No case overlaps a window edge**: 0 left-censored, 0 right-censored, initial WIP at window start = 0.
- **24 of 38 cases end inside the window without `/hbw/store`** — these are **not** truncation (per context and data: they end well inside the window). They are modelled as **early exits**: 19 stop after a *successful* `/hw/human_review` (part taken away / abandoned), 3 after a successful `/ov/burn` or `/sm/sort`, and 3 terminate immediately after a **failure with no recovery** (WF_104_9, WF_102_16, WF_102_17) and are excluded from routing estimation.
- Note: context calls WF_102_16 a "single event" artifact, but the data shows 9 instances (27 rows) ending in a `/vgr/pick_up_and_transport` failure at 16:10:46 — excluded under the failure-termination rule instead.
- Routing/variant-mix estimation therefore uses the **14 complete cases**; variant mix from all 38 released cases (unbiased, no edge censoring).

## 3. Variant routings (9 variants)

| Variant | Share | Cases | Completed | Main sequence (abridged) | Early exit |
|---|---|---|---|---|---|
| WF_101 | 0.158 | 6 | 2 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket → vgr → vgr → store | p=0.667, after 12 steps (0.75) / 15 (0.25) |
| WF_102 | 0.132 | 5 | 2 | unload → vgr → burn → wt → drill → sm/transport → dm/lower → vgr → human_review → vgr → get_empty_bucket → vgr → store (alt: + store_empty_bucket, 1 case) | p=0.60, after 0/8/10 steps |
| WF_103 | 0.132 | 5 | 0 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm/transport → pm/punch_recesses → vgr → human_review (partial; no complete case) | p=1.0, after 5 (0.2) / 13 (0.8) |
| WF_104 | 0.132 | 5 | 2 | unload → vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → wt → deburr → sm/transport → pm/punch_gill → vgr → human_review → vgr → get_empty_bucket → vgr → store (alt: − store_empty_bucket, 1 case) | p=0.60, after 0/4/14 steps |
| WF_105 | 0.105 | 4 | 2 | unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store (alt: vgr order swapped, 1 case) | p=0.50, after 8 steps |
| WF_108 | 0.079 | 3 | 2 | unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → get_empty_bucket → vgr → vgr → store | p=0.333, after 10 steps |
| WF_109 | 0.105 | 4 | 0 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm/transport → pm/punch_ribbing → vgr → human_review (partial; no complete case) | p=1.0, after 13 steps |
| WF_1106 | 0.105 | 4 | 2 | unload → vgr → store_empty_bucket → burn → wt → mill → sm/transport → dm/cylindrical_drill → vgr → human_review → get_empty_bucket → vgr → vgr → store (alt: mm/transport_from_to instead of mm/mill, 1 case) | p=0.50, after 8 (0.5) / 10 (0.5) |
| WF_1107 | 0.053 | 2 | 2 | unload → vgr → store_empty_bucket → vgr → burn → wt → mm/transport_from_to → sm/transport → pm/punch_ribbing → vgr → human_review → get_empty_bucket → vgr → vgr → store (alt: mm/mill + pm/punch_recesses, 1 case) | p=0.0 |

- All variants start `/hbw/unload` (hbw_2) and end `/hbw/store` (hbw_1); `/hbw/get_empty_bucket` (hbw_1) precedes the final store in 100% of complete cases (context calls it conditional — data binding, modelled as always present).
- `/hbw/store_empty_bucket` (hbw_2) is present in 100% of complete cases except WF_102 (50%) and WF_104 (50%) — captured as an alternative sequence.
- **Failures (9):** 6× `/wt/pick_up_and_transport` (WF_104_8 ×3, WF_109_6, WF_1107_7) each followed by an immediate retry on the same resource → modelled as retry-on-same-resource with delay. 2× `/hbw/store_empty_bucket` (WF_102_15, WF_104_8) not retried — case proceeded. 3× terminal failures (no recovery) — cases excluded.

## 4. Control logic

### 4.1 Queue discipline
- **hbw: FIFO rejected** (50% agreement over 66 decision points). Best rule: **case_age 98.5%**, equivalent **activity_priority 97%** (leave-one-out). Learned priority order: **`/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`** (110 overtakes of `/hbw/unload` by `/hbw/store_empty_bucket`). → model with `simpy.PriorityResource`.
- **vgr: FIFO consistent** (100% over 21 decision points).
- All other classes: no contention (waiting while resource idle), discipline not identifiable.

### 4.2 Waiting-time decomposition (461 steps, mean wait 41.0 s)
- Overall: contention 29.5%, **prioritization 22.6%**, extraneous 47.9%.
- **hbw** (n=104, mean wait 144.8 s, p90 525.3 s): contention 27.5%, **prioritization 28.3%** — the non-FIFO overtaking is material; `/hbw/unload` waits longest (mean 385.6 s, p90 700 s) because it has the lowest priority.
- **vgr** (n=127, mean 23.0 s): contention 49.5%, extraneous 50.5% (hand-off/transport delay, not queueing).
- All other classes: 100% extraneous (resource idle while case waits — hand-off/transport/release delay, not resource contention).

### 4.3 Release control
- **Verdict: open (bursty releases).** 38 releases, max WIP 9, time-avg WIP 5.91; WIP at release mean 5.0 (min 0, max 8) — no WIP cap.
- Two-regime inter-arrival: **14 bursts** (mean size 2.7, burst IAT mean 2.4 s) separated by **gaps** (mean 394.7 s, median 294.1 s; gap-to-burst ratio 161.5).
- Completion-triggered release **not** supported: share of releases within 5 s of a completion = 2.6% (lift 0.86 < 1); within 30 s = 23.7% (lift 1.39, weak).
- → model arrivals as burst/gap process, not a single mean IAT.

### 4.4 Intra-case concurrency
- 68.4% of cases have overlapping steps; 1.57 overlapping steps per completed case (material).
- Top overlapping (previous → next) pairs: `/hbw/store_empty_bucket` → `/ov/burn` (12×, mean overlap 34.5 s), `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` (11×, 25.3 s), `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` (6×, 31.4 s), `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` (5×, 20.7 s), `/hbw/store_empty_bucket` → `/wt/pick_up_and_transport` (3×, 21.7 s).
- Physically plausible: the next resource is requested while the previous machine still works. → model these 5 pairs as concurrent (request next resource before releasing the current one), not a strictly sequential chain.

## 5. Spec sections written
`window`, `resources` (15 × capacity 1), `variants` (9, with alternative sequences, per-step resources, early exits), `control_policies` (hbw priority queue, vgr FIFO, open bursty release, 5 concurrent pairs), `initial_state` (WIP 0, no excluded cases in initial state), `assumptions` (12 entries). `check_spec_against_evidence`: **0 deviations**.

## 6. Open questions
See QUESTIONS FOR USER in the analyst reply.
