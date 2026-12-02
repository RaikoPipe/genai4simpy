# Topology Report — Fischertechnik Lab C

## 1. Dataset Summary

| Attribute | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Observation window | 2021-07-01 18:48:23 → 20:19:24 UTC (~91 min, 5461.5 s) |
| Total rows | 1,137 |
| Activity instances | 379 |
| Unique cases (workpieces) | 37 |
| Unique activities | 21 |
| Unique resources | 15 |
| Product variants | 9 |
| Complete cases | 13 |
| Incomplete interior cases | 24 |
| Initial WIP at window start | 0 |

## 2. Resources

15 concrete resources across 9 resource classes, split between two shop floors (`_1` and `_2` suffixes).

| Resource | Class | Shop Floor | Capacity |
|---|---|---|---|
| `hbw_1` | hbw | 1 | 1 |
| `hbw_2` | hbw | 2 | 1 |
| `vgr_1` | vgr | 1 | 1 |
| `vgr_2` | vgr | 2 | 1 |
| `ov_1` | ov | 1 | 1 |
| `ov_2` | ov | 2 | 1 |
| `mm_1` | mm | 1 | 1 |
| `mm_2` | mm | 2 | 1 |
| `sm_1` | sm | 1 | 1 |
| `sm_2` | sm | 2 | 1 |
| `wt_1` | wt | 1 | 1 |
| `wt_2` | wt | 2 | 1 |
| `dm_2` | dm | 2 | 1 |
| `pm_1` | pm | 1 | 1 |
| `hw_1` | hw | 1 | 1 |

**Resource class glossary:**
- `hbw` — High Bay Warehouse (storage/retrieval)
- `vgr` — Vehicle/Gantry Robot (transport)
- `ov` — Oven (heat treatment: burn, temper)
- `mm` — Milling Machine (mill, deburr, drill, transport)
- `sm` — Sorting Machine (sort, transport)
- `wt` — Work Transporter (pick up and transport)
- `dm` — Drilling Machine (drill, lower, cylindrical_drill)
- `pm` — Punching Machine (punch_gill, punch_ribbing, punch_recesses)
- `hw` — Human Workstation (human_review)

**Shop floor split:** Shop floor 1 hosts `hbw_1, vgr_1, ov_1, mm_1, sm_1, wt_1, pm_1, hw_1`. Shop floor 2 hosts `hbw_2, vgr_2, ov_2, mm_2, sm_2, wt_2, dm_2`. All variants start on shop floor 2 (`hbw_2`), process through floor-specific machines, then converge on shop floor 1 for final review and storage.

## 3. Product Variants and Routing

9 variants identified by `process_model_id`. Variant probabilities are from all 37 released cases.

| Variant | Probability | Cases | Completed | Steps (main) | Early Exit Prob. |
|---|---|---|---|---|---|
| WF_101 | 0.108 | 4 | 2 | 16 | 0.50 |
| WF_102 | 0.135 | 5 | 2 | 14 | 0.60 |
| WF_103 | 0.135 | 5 | 2 | 17 | 0.60 |
| WF_104 | 0.081 | 3 | 0 | 23* | 1.00 |
| WF_105 | 0.108 | 4 | 2 | 14 | 0.50 |
| WF_108 | 0.081 | 3 | 1 | 15 | 0.67 |
| WF_109 | 0.081 | 3 | 2 | 17 | 0.33 |
| WF_1106 | 0.162 | 6 | 1 | 14 | 0.83 |
| WF_1107 | 0.108 | 4 | 1 | 14 | 0.75 |

*WF_104 has no complete cases; main sequence is the longest observed partial path.

### Common Routing Pattern

All variants share a common backbone:
1. **Entry:** `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` (all on shop floor 2)
2. **Processing:** Variant-specific machining sequence (burn, temper, mill, deburr, drill, punch, sort, transport)
3. **Exit:** `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store` (all on shop floor 1)

### Variant-Specific Processing Steps

| Variant | Key Processing Activities | Shop Floor |
|---|---|---|
| WF_101 | burn → temper → mill → deburr → sort | 1 |
| WF_102 | burn → drill → lower | 2 |
| WF_103 | burn → temper → mill → deburr → transport → punch_recesses | 1 |
| WF_104 | burn → sort → deburr → transport → punch_gill → burn → mill → sort (repeated cycle) | 1 & 2 |
| WF_105 | burn → deburr → sort | 1 |
| WF_108 | burn → drill → deburr → sort | 2 |
| WF_109 | burn → temper → mill → deburr → transport → punch_ribbing | 1 |
| WF_1106 | burn → transport_from_to → transport → drill | 2 |
| WF_1107 | burn → transport_from_to → transport → punch_gill | 1 |

### Early Exits

Many variants exhibit early exits (cases stopping mid-process, not window truncation):

| Variant | Early Exit Probability | Exit Points |
|---|---|---|
| WF_101 | 50% | `/hbw/unload` (failure, 2 cases) |
| WF_102 | 60% | `/vgr/pick_up_and_transport` (success), `/mm/drill` (success) |
| WF_103 | 60% | `/hw/human_review`, `/vgr/pick_up_and_transport` |
| WF_104 | 100% | `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_105 | 50% | `/sm/sort` (success) |
| WF_108 | 67% | `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_109 | 33% | `/mm/deburr` (success) |
| WF_1106 | 83% | `/dm/drill`, `/dm/cylindrical_drill` |
| WF_1107 | 75% | `/pm/punch_gill`, `/vgr/pick_up_and_transport`, `/hbw/unload` |

## 4. Censoring Analysis

- **Right-censored cases:** 0 (no cases cut by window end)
- **Left-censored cases:** 0 (no cases started before window)
- **Incomplete interior cases:** 24 (cases that stopped mid-process well inside the window)
- **Complete cases:** 13

The 24 incomplete interior cases are NOT window truncation — they represent real early exits (scrap, abandonment, or process termination). Routing and variant-mix estimates use only the 13 complete cases.

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---|---|---|
| `hbw` | **Priority** (case_age) | FIFO agreement: 50.8% (rejected). Best rule: case_age (100%). Priority order: `/hbw/store_empty_bucket` > `/hbw/unload`. 65 decision points. |
| `vgr` | **FIFO** | FIFO agreement: 100%. 15 decision points. |
| All others | FIFO (default) | No contention observed (0% contention share). |

The `hbw` priority behavior is driven by `/hbw/store_empty_bucket` overtaking `/hbw/unload` in 122 observed overtaking events. This is physically plausible: returning an empty bucket to the warehouse is prioritized over unloading a new workpiece, as the empty bucket is needed for downstream processes.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| `hbw` | 177.9 | 24.2% | 26.9% | 48.9% |
| `vgr` | 19.4 | 58.2% | 0.0% | 41.8% |
| `mm` | 4.8 | 0.0% | 0.0% | 100% |
| `ov` | 5.0 | 0.0% | 0.0% | 100% |
| `sm` | 2.5 | 0.0% | 0.0% | 100% |
| `wt` | 6.5 | 0.0% | 0.0% | 100% |
| `dm` | 3.0 | 0.0% | 0.0% | 100% |
| `pm` | 3.2 | 0.0% | 0.0% | 100% |
| `hw` | 3.1 | 0.0% | 0.0% | 100% |

- **hbw:** Dominant bottleneck. 27% of waiting is due to prioritization (later-enabled steps overtaking). 49% is extraneous (resource idle while case waits — hand-off/transport delay).
- **vgr:** Only resource class with material contention (58%). 42% extraneous.
- **All other resources:** 100% extraneous waiting — delays are caused by upstream hand-off/transport, not by resource contention.

### 5.3 Release Control

- **Verdict:** Open (bursty releases)
- **Max WIP:** 9
- **Time-averaged WIP:** 6.09
- **Burst pattern:** 12 bursts, mean burst size 3.1 (range: 1–9)
- **Gap IAT:** mean 418.8 s (median 416.8 s)
- **Burst IAT:** mean 2.0 s (median 1.1 s)
- **Completion-triggered:** Only 8.1% of releases within 5s of completion (lift 2.5× over chance, but not dominant)

Cases arrive in bursts of 1–9 cases spaced ~2 seconds apart, with long gaps (~7 minutes) between bursts. This is not completion-triggered or WIP-capped.

### 5.4 Intra-Case Concurrency

81.1% of cases exhibit at least one overlapping step pair. Key concurrent pairs:

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 36.9 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 30.0 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.0 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 23.8 |

The dominant pattern: while the warehouse is still storing the empty bucket, the next processing step (burn or transport) is already requested. This is physically plausible — the system pre-requests downstream resources while upstream operations are still running.

**Modelled concurrent pairs:**
- `/hbw/store_empty_bucket` || `/ov/burn`
- `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`

## 6. Summary of Modelling Decisions

1. **Priority queue at `hbw`:** Implemented as `simpy.PriorityResource` with `/hbw/store_empty_bucket` (priority 1) > `/hbw/unload` (priority 2).
2. **FIFO at `vgr`:** Standard FIFO queue.
3. **Open bursty arrivals:** Model with burst/gap process (not Poisson).
4. **Intra-case concurrency:** Two concurrent pairs modelled as parallel resource requests.
5. **Early exits:** Modelled per variant with observed probabilities and exit points.
6. **No initial WIP:** System starts empty at t₀.
7. **Failures:** 5 failed instances (1.3%) are retried; not modelled as separate topology elements.

## 7. Spec Sections Written

The following sections have been written to `simulation_spec.md`:
- `resources` — 15 resources across 9 classes
- `variants` — 9 variants with full routing, resource assignments, and early exits
- `control_policies` — queue disciplines, priority orders, release rule, concurrency
- `initial_state` — empty system, no excluded cases
- `assumptions` — 12 modelling assumptions documented
