# Topology Report — Fischertechnik Lab B (Miniature Artificial Pillbug)

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (t₀) | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5 943.7 s (~99 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |
| Total cases | 38 |
| Complete cases | 14 |
| Incomplete (interior) cases | 24 |
| Right-censored | 0 |
| Left-censored | 0 |
| Initial WIP | 0 |

## 2. Resources

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Handling base (station 1) |
| `hbw_2` | hbw | 1 | Handling base (station 2) |
| `vgr_1` | vgr | 1 | Vacuum gripper (station 1) |
| `vgr_2` | vgr | 1 | Vacuum gripper (station 2) |
| `ov_1` | ov | 1 | Oven (station 1) |
| `ov_2` | ov | 1 | Oven (station 2) |
| `wt_1` | wt | 1 | Water tank (station 1) |
| `wt_2` | wt | 1 | Water tank (station 2) |
| `mm_1` | mm | 1 | Milling machine (station 1) |
| `mm_2` | mm | 1 | Milling machine (station 2) |
| `sm_1` | sm | 1 | Sorting machine (station 1) |
| `sm_2` | sm | 1 | Sorting machine (station 2) |
| `pm_1` | pm | 1 | Punch machine (station 1) |
| `dm_2` | dm | 1 | Drill machine (station 2) |
| `hw_1` | hw | 1 | Human workstation (station 1) |

**Shop-floor pattern:** Most resource classes have two instances (station 1 and 2). Station 2 handles the first half of processing (unload, burn, initial milling/drilling), while station 1 handles the second half (finishing, review, storage). Exceptions: `pm` and `hw` have only one instance each; `dm` has only station 2.

## 3. Product Variants and Routing

9 variants observed. Variant mix from all 38 released cases:

| Variant | Share | Cases | Completed | Early Exit Prob. | Main Sequence Length |
|---|---|---|---|---|---|
| WF_101 | 15.8% | 6 | 2 | 66.7% | 16 steps |
| WF_102 | 13.2% | 5 | 2 | 60.0% | 13 steps |
| WF_103 | 13.2% | 5 | 0 | 100% | 13 steps |
| WF_104 | 13.2% | 5 | 2 | 60.0% | 19 steps |
| WF_105 | 10.5% | 4 | 2 | 50.0% | 14 steps |
| WF_108 | 7.9% | 3 | 2 | 33.3% | 15 steps |
| WF_109 | 10.5% | 4 | 0 | 100% | 13 steps |
| WF_1106 | 10.5% | 4 | 2 | 50.0% | 14 steps |
| WF_1107 | 5.3% | 2 | 2 | 0% | 15 steps |

### Common Routing Pattern

All variants share a common backbone:

1. **Unload** (`/hbw/unload` on `hbw_2`) — start of every case
2. **Transport** (`/vgr/pick_up_and_transport` on `vgr_2`) — move to processing
3. **Store empty bucket** (`/hbw/store_empty_bucket` on `hbw_2`) — optional in some variants
4. **Burn** (`/ov/burn`) — thermal processing (station 1 or 2 depending on variant)
5. **Variant-specific processing** — milling, drilling, sorting, punching, tempering
6. **Human review** (`/hw/human_review` on `hw_1`) — quality check
7. **Store** (`/hbw/store` on `hbw_1`) — terminal activity

### Variant-Specific Differences

- **WF_101**: Includes `/ov/temper` and `/mm/mill` + `/mm/deburr` + `/sm/sort`
- **WF_102**: Includes `/mm/drill` + `/sm/transport` + `/dm/lower`
- **WF_103**: Includes `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/sm/transport`, `/pm/punch_recesses` (no complete cases)
- **WF_104**: Longest variant (19 steps), includes `/mm/mill`, `/sm/sort`, `/mm/deburr`, `/sm/transport`, `/pm/punch_gill`
- **WF_105**: Shorter variant, includes `/mm/deburr` + `/sm/sort` only
- **WF_108**: Includes `/mm/drill`, `/mm/deburr`, `/sm/sort`
- **WF_109**: Includes `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/sm/transport`, `/pm/punch_ribbing` (no complete cases)
- **WF_1106**: Includes `/mm/mill`, `/sm/transport`, `/dm/cylindrical_drill`
- **WF_1107**: Includes `/mm/transport_from_to` or `/mm/mill`, `/sm/transport`, `/pm/punch_ribbing` or `/pm/punch_recesses`

### Early Exits

24 of 38 cases (63%) exit before reaching `/hbw/store`. These are **not** window truncation — they end well inside the observation window. Early exits occur at:

| Exit Activity | Cases | Interpretation |
|---|---|---|
| `/hw/human_review` (success) | 10 | Failed quality review → scrap |
| `/ov/burn` (success) | 2 | Failed during burning → scrap |
| `/sm/sort` (success) | 2 | Failed during sorting → scrap |
| `/dm/cylindrical_drill` (success) | 1 | Failed during drilling → scrap |
| `/vgr/pick_up_and_transport` (failure) | 1 | Transport failure |
| `/hbw/unload` (failure) | 2 | Unload failure |

## 4. Queue Disciplines

### hbw (Handling Base) — **PRIORITY** (NOT FIFO)

- **FIFO agreement**: 50% over 66 decision points → **rejected**
- **Best rule**: `case_age` (98.5% agreement), equivalent to `activity_priority` (97%)
- **Learned priority order**: `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`
- **Top overtaking**: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences)
- **Waiting decomposition**: 28% prioritization (overtaking), 27.5% contention, 44.2% extraneous

### vgr (Vacuum Gripper) — **FIFO**

- **FIFO agreement**: 100% over 21 decision points
- **Waiting decomposition**: 49.5% contention, 0% prioritization, 50.5% extraneous

### Other Resource Classes

All other classes (dm, hw, mm, ov, pm, sm, wt) show 0% contention and 0% prioritization. Waiting is entirely extraneous (hand-off/transport delays). Default to FIFO.

## 5. Waiting Time Decomposition

| Resource Class | Steps | Mean Wait (s) | P90 Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|---|---|
| hbw | 104 | 144.8 | 525.3 | 27.5% | 28.3% | 44.2% |
| vgr | 127 | 23.0 | 65.0 | 49.5% | 0% | 50.5% |
| wt | 41 | 4.7 | 5.7 | 0% | 0% | 100% |
| ov | 47 | 5.0 | 6.3 | 0% | 0% | 100% |
| mm | 54 | 4.9 | 5.9 | 0% | 0% | 100% |
| sm | 37 | 2.3 | 3.0 | 0% | 0% | 100% |
| hw | 30 | 2.9 | 4.7 | 0% | 0% | 100% |
| dm | 8 | 2.3 | 2.8 | 0% | 0% | 100% |
| pm | 13 | 1.9 | 2.4 | 0% | 0% | 100% |

**Key finding:** `hbw` is the only bottleneck with material contention and prioritization. `vgr` shows moderate contention but is FIFO-consistent. All other resources are effectively non-bottlenecks (100% extraneous waiting = delays from hand-off/transport, not queueing).

## 6. Release Control

- **Verdict**: Open (bursty releases)
- **Max WIP**: 9 cases
- **Time-averaged WIP**: 5.91
- **WIP at release**: mean 5.0, std 2.3, range [0, 8]
- **Burst pattern**: 14 bursts, mean burst size 2.7
  - Burst IAT: mean 2.4 s (cases within a burst are close together)
  - Gap IAT: mean 394.7 s (long gaps between bursts)
- **Completion-triggered**: Only 2.6% of releases within 5s of completion (no lift over chance). Not completion-triggered.

**Interpretation:** Cases are released in bursts (likely batch loading), not continuously. The system does not enforce a strict WIP cap (WIP at release varies from 0 to 8). Model as open arrival with burst/gap process.

## 7. Intra-Case Concurrency

68.4% of cases show at least one pair of overlapping steps. Mean 1.57 overlapping steps per completed case.

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

**Interpretation:** The next step is often requested before the previous step completes. This is physically plausible: while `hbw` is still storing the empty bucket, the `vgr` is already being called to transport the workpiece to the next station. Model these as concurrent steps (not strictly sequential).

## 8. Censoring Summary

- **No right-censored cases**: All cases that started within the window either completed or exited early.
- **No left-censored cases**: No cases were in progress at window start.
- **24 incomplete interior cases**: These are genuine early exits (scrap/abandonment), not window truncation. They end well inside the observation window.
- **Routing estimation**: Based on 14 complete cases only.
- **WF_103 and WF_109**: No complete cases; routing inferred from longest observed partial sequences.

## 9. Control-Logic Summary

| Aspect | Finding | Evidence |
|---|---|---|
| Queue discipline (hbw) | Priority (case_age/activity_priority) | FIFO rejected at 50% agreement; case_age at 98.5% |
| Queue discipline (vgr) | FIFO | 100% agreement over 21 decisions |
| Queue discipline (others) | FIFO (default, no contention) | 0% contention at all other resources |
| Release control | Open (bursty) | 14 bursts, mean size 2.7, no WIP cap |
| Intra-case concurrency | 5 concurrent pairs | 68.4% of cases show overlap |
| Early exits | 63% of cases exit before terminal | Scrap/abandonment at various activities |

## 10. Modelling Assumptions

1. All 15 resources have capacity 1 (single-unit machines).
2. hbw uses priority queue with order: `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`.
3. vgr uses FIFO queue discipline.
4. All other resource classes default to FIFO (no contention observed).
5. Release control is open with bursty arrivals (14 bursts, mean size 2.7).
6. Intra-case concurrency modelled for 5 activity pairs.
7. Early exits modelled as mid-process termination (scrap/abandonment).
8. WF_103 and WF_109 routing based on longest partial sequences (no complete cases).
9. No initial WIP at window start.
10. 24 incomplete cases excluded from routing estimation but included in arrival/service time estimation.
