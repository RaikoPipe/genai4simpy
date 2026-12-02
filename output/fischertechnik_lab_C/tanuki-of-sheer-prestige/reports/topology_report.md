# Topology Report — Fischertechnik Lab C

## 1. Dataset Overview

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Simulation window | 2021-07-01 18:48:23 → 20:19:24 UTC (~91 min) |
| Successful completions | 374 |
| Failed completions | 5 |

## 2. Censoring / Window Edge Analysis

| Metric | Value |
|---|---|
| Complete cases | 13 / 37 |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete interior (early exits) | 24 |
| Initial WIP at window start | 0 |
| Inferred first activity | `/hbw/unload` |
| Inferred terminal activity | `/hbw/store` |

**Key finding:** 24 cases end inside the window without reaching `/hbw/store`. These are genuine early exits (scrap, abandonment, or mid-process failures), not window truncation. Only 13 cases are complete and used for routing estimation.

## 3. Resources

15 concrete resources across 9 resource classes. Each resource has capacity 1.

| Resource | Class | Role |
|---|---|---|
| `hbw_1` | hbw | Horizontal Belt Workstation (shop floor 1) |
| `hbw_2` | hbw | Horizontal Belt Workstation (shop floor 2) |
| `vgr_1` | vgr | Vertical Gantry Robot (shop floor 1) |
| `vgr_2` | vgr | Vertical Gantry Robot (shop floor 2) |
| `mm_1` | mm | Milling Machine (shop floor 1) |
| `mm_2` | mm | Milling Machine (shop floor 2) |
| `ov_1` | ov | Oven (shop floor 1) |
| `ov_2` | ov | Oven (shop floor 2) |
| `wt_1` | wt | Work Table (shop floor 1) |
| `wt_2` | wt | Work Table (shop floor 2) |
| `sm_1` | sm | Sorting Machine (shop floor 1) |
| `sm_2` | sm | Sorting Machine (shop floor 2) |
| `dm_1` | dm | Drilling Machine (shop floor 1) |
| `dm_2` | dm | Drilling Machine (shop floor 2) |
| `pm_1` | pm | Punching Machine (shop floor 1) |
| `hw_1` | hw | Human Workstation |

**Resource sharing patterns:**
- `hbw` and `vgr` are the most contended resources (98 and 104 decision points respectively).
- Shop floor 1 and 2 are largely independent: variants tend to use either `_1` or `_2` resources consistently.
- `hw_1` is the sole human workstation (no `_2` counterpart).

## 4. Variant Routing

### Variant Mix (all cases)

| Variant | Share | Cases | Completed | Early Exit Prob. |
|---|---|---|---|---|
| WF_1106 | 16.2% | 6 | 1 | 83.3% |
| WF_102 | 13.5% | 5 | 2 | 60.0% |
| WF_103 | 13.5% | 5 | 2 | 60.0% |
| WF_101 | 10.8% | 4 | 2 | 50.0% |
| WF_105 | 10.8% | 4 | 2 | 50.0% |
| WF_1107 | 10.8% | 4 | 1 | 75.0% |
| WF_104 | 8.1% | 3 | 0 | 100% |
| WF_108 | 8.1% | 3 | 1 | 66.7% |
| WF_109 | 8.1% | 3 | 2 | 33.3% |

### Main Sequences (from complete cases)

**WF_101** (16 steps):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_102** (14 steps):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/drill → /sm/transport → /dm/lower → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_103** (17 steps):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_104** (23 steps, no complete cases — longest partial):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /sm/sort → ... → /vgr/pick_up_and_transport`

**WF_105** (14 steps):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_108** (15 steps):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_109** (17 steps):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_1106** (14 steps):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /dm/drill → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_1107** (14 steps):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /mm/transport_from_to → /sm/transport → /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

### Early Exit Summary

| Variant | Early Exit Prob. | Exit Points |
|---|---|---|
| WF_101 | 50% | `/hbw/unload` (failure) |
| WF_102 | 60% | `/vgr/pick_up_and_transport` (success), `/mm/drill` (success) |
| WF_103 | 60% | `/hw/human_review` (success), `/vgr/pick_up_and_transport` (failure/success) |
| WF_104 | 100% | `/vgr/pick_up_and_transport` (failure/success), `/sm/sort` (success) |
| WF_105 | 50% | `/sm/sort` (success) |
| WF_108 | 66.7% | `/vgr/pick_up_and_transport` (success), `/sm/sort` (success) |
| WF_109 | 33.3% | `/mm/deburr` (success) |
| WF_1106 | 83.3% | `/dm/drill` (success), `/dm/cylindrical_drill` (success) |
| WF_1107 | 75% | `/pm/punch_gill` (success), `/vgr/pick_up_and_transport` (failure), `/hbw/unload` (success) |

## 5. Queue Disciplines

### HBW (Horizontal Belt Workstation) — **PRIORITY**

| Rule | Agreement |
|---|---|
| case_age | 98.9% |
| activity_priority | 98.9% |
| LIFO | 59.8% |
| most_progressed | 72.3% |
| FIFO | 37.9% |

**FIFO is rejected.** The HBW queue follows a case_age / activity_priority discipline. Learned priority order:
1. `/hbw/store_empty_bucket` (highest priority)
2. `/hbw/store`
3. `/hbw/get_empty_bucket`
4. `/hbw/unload` (lowest priority)

Top overtaking pattern: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (122 occurrences).

### VGR (Vertical Gantry Robot) — **FIFO**

| Rule | Agreement |
|---|---|
| FIFO | 68.0% |
| LIFO | 32.0% |

FIFO is not rejected (68% agreement over 25 decisions). No mixed-activity overtaking detected.

### MM (Milling Machine) — **FIFO**

100% FIFO agreement over 3 decisions.

### Other Resources

All other resource classes (dm, hw, ov, pm, sm, wt) show 100% extraneous waiting (resource idle while case waits), indicating no queue contention. FIFO is the default assumption.

## 6. Waiting Time Decomposition

### Overall

| Cause | Share |
|---|---|
| Contention (resource busy with earlier cases) | 25.5% |
| Prioritization (resource busy with later cases — overtaking) | 22.5% |
| Extraneous (resource idle — hand-off/transport delay) | 52.0% |

Mean wait: 53.3 s; P90 wait: 61.9 s.

### By Resource Class

| Resource | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 19.4 | 52.9% | 0.0% | 47.1% |
| wt | 6.5 | 0.0% | 0.0% | 100% |
| ov | 5.0 | 0.0% | 0.0% | 100% |
| mm | 4.8 | 0.0% | 0.0% | 100% |
| pm | 3.2 | 0.0% | 0.0% | 100% |
| hw | 3.1 | 0.0% | 0.0% | 100% |
| dm | 3.0 | 0.0% | 0.0% | 100% |
| sm | 2.5 | 0.0% | 0.0% | 100% |

**Key findings:**
- HBW dominates waiting time (177.9 s mean) with significant prioritization (26%) and extraneous delays (50%).
- VGR has the highest contention share (53%) but short absolute waits (19.4 s mean).
- All other resources show 100% extraneous waiting — delays are due to hand-off/transport, not resource contention.

## 7. Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| Mean WIP at release | 5.03 (std: 1.91) |
| Release bursts | 12 |
| Mean burst size | 3.08 |
| Mean burst IAT | 1.97 s |
| Mean gap IAT | 418.83 s |
| Completion-triggered (within 5s) | 10.8% (lift: 3.3× over chance) |

Cases arrive in bursts of ~3 cases spaced ~2 s apart, with gaps of ~419 s between bursts. No strict WIP cap or completion-triggered release detected, though there is a modest lift for releases within 5 s of completions.

## 8. Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 81.1% |
| Steps overlapping | 10.3% |
| Overlapping steps per case (all) | 1.05 |
| Overlapping steps per completed case | 1.46 |

### Top Overlapping Pairs

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 |

**Interpretation:** The next step is often requested before the previous one completes. This is physically plausible: after storing an empty bucket, the system immediately triggers the next machine (oven or robot) while the HBW is still finishing its motion. Model these as concurrent steps.

## 9. Control Logic Summary

| Policy | Decision | Evidence |
|---|---|---|
| HBW queue discipline | Priority (case_age) | FIFO agreement: 37.9%; case_age: 98.9% |
| VGR queue discipline | FIFO | FIFO agreement: 68%; no mixed-activity overtaking |
| Other resources | FIFO (default) | No contention detected |
| Release rule | Open (bursty) | 12 bursts, mean size 3.08, gap IAT 419 s |
| Intra-case concurrency | 4 concurrent pairs | 81% of cases show overlap |
| Early exits | Modelled per variant | 24/37 cases exit mid-process |

## 10. Assumptions and Decisions

1. **Early exits are genuine process behavior** — 24 cases end mid-process well inside the observation window. These are modelled as variant-specific early exit probabilities.
2. **WF_104 routing is approximate** — no complete cases exist for this variant; the main sequence is the longest observed partial path.
3. **Shop floor independence** — variants consistently use either `_1` or `_2` resources, suggesting two largely independent production lines.
4. **Extraneous waiting at non-HBW/VGR resources** — 100% extraneous waiting suggests these delays are due to hand-off/transport between stations, not resource contention.
5. **Priority order at HBW** — derived from learned activity_priority rule: store_empty_bucket > store > get_empty_bucket > unload.
6. **Bursty arrivals** — modelled as open release with burst/gap parameters rather than a simple Poisson process.
