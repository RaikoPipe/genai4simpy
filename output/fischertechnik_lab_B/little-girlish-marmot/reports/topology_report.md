# Topology Report — Fischertechnik Lab B

## 1. Dataset Overview

| Property | Value |
|---|---|
| Source file | `work_files/eventlog_cleaned.parquet` |
| Rows (cleaned) | 1,383 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Observation window | 5,943.71 s (~99 min) |
| Window start | 2021-06-30T15:24:34.013477+00:00 |
| Success outcomes | 452 |
| Failure outcomes | 9 |

## 2. Censoring Analysis

| Metric | Value |
|---|---|
| Complete cases | 14 / 38 (36.8%) |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete interior (early exits) | 24 |
| Initial WIP at window start | 0 |
| Inferred first activity | `/hbw/unload` |
| Inferred terminal activity | `/hbw/store` |

**Key finding:** No cases overlap the window edges. All 24 incomplete cases terminate well inside the observation window — these are genuine early exits (scrap/abandonment), not truncation artifacts. Only 14 cases reach `/hbw/store`. Routing and variant-mix estimates use complete cases only.

## 3. Resources

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Human-button workstation (store, get_empty_bucket) |
| `hbw_2` | hbw | 1 | Human-button workstation (unload, store_empty_bucket) |
| `vgr_1` | vgr | 1 | Vertical gripper robot (pick_up_and_transport) |
| `vgr_2` | vgr | 1 | Vertical gripper robot (pick_up_and_transport) |
| `ov_1` | ov | 1 | Oven (burn, temper) |
| `ov_2` | ov | 1 | Oven (burn) |
| `mm_1` | mm | 1 | Milling machine (mill, deburr, transport_from_to) |
| `mm_2` | mm | 1 | Milling machine (mill, drill) |
| `sm_1` | sm | 1 | Sorting/transport machine (sort, transport) |
| `sm_2` | sm | 1 | Sorting/transport machine (sort, transport) |
| `wt_1` | wt | 1 | Water table (pick_up_and_transport) |
| `wt_2` | wt | 1 | Water table (pick_up_and_transport) |
| `pm_1` | pm | 1 | Punch machine (punch_gill, punch_recesses, punch_ribbing) |
| `dm_1` | dm | 1 | Drill machine (unused in data) |
| `dm_2` | dm | 1 | Drill machine (lower, cylindrical_drill) |
| `hw_1` | hw | 1 | Human workstation (human_review) |

**Note:** `dm_1` appears in the resource list but has no observed activity instances. All resources are single-server (capacity 1).

## 4. Variant Routing

### 4.1 Variant Mix (all cases)

| Variant | Cases | Share | Completed | Early Exit Prob. |
|---|---|---|---|---|
| WF_101 | 6 | 15.8% | 2 | 66.7% |
| WF_102 | 5 | 13.2% | 2 | 60.0% |
| WF_103 | 5 | 13.2% | 0 | 100% |
| WF_104 | 5 | 13.2% | 2 | 60.0% |
| WF_105 | 4 | 10.5% | 2 | 50.0% |
| WF_108 | 3 | 7.9% | 2 | 33.3% |
| WF_109 | 4 | 10.5% | 0 | 100% |
| WF_1106 | 4 | 10.5% | 2 | 50.0% |
| WF_1107 | 2 | 5.3% | 2 | 0% |

### 4.2 Main Routing Sequences (from complete cases)

**WF_101** (16 steps, 100% main sequence):
```
hbw/unload → vgr/pick_up_and_transport → hbw/store_empty_bucket → vgr/pick_up_and_transport
→ ov/burn → ov/temper → wt/pick_up_and_transport → mm/mill → mm/deburr → sm/sort
→ vgr/pick_up_and_transport → hw/human_review → hbw/get_empty_bucket → vgr/pick_up_and_transport
→ vgr/pick_up_and_transport → hbw/store
```
Early exits: after `/hw/human_review` (75%), after `/vgr/pick_up_and_transport` (25%).

**WF_102** (13 steps main, 14 steps alternate):
```
hbw/unload → vgr/pick_up_and_transport → ov/burn → wt/pick_up_and_transport → mm/drill
→ sm/transport → dm/lower → vgr/pick_up_and_transport → hw/human_review → vgr/pick_up_and_transport
→ hbw/get_empty_bucket → vgr/pick_up_and_transport → hbw/store
```
Alternate: includes `/hbw/store_empty_bucket` after first vgr step.
Early exits: after `/hbw/unload` (33%, failure), after `/hw/human_review` (33%), after `/vgr/pick_up_and_transport` (33%, failure).

**WF_103** (13 steps, no complete cases — longest partial):
```
hbw/unload → vgr/pick_up_and_transport → hbw/store_empty_bucket → vgr/pick_up_and_transport
→ ov/burn → ov/temper → wt/pick_up_and_transport → mm/mill → mm/deburr → sm/transport
→ pm/punch_recesses → vgr/pick_up_and_transport → hw/human_review
```
Early exits: after `/ov/burn` (20%), after `/hw/human_review` (80%).

**WF_104** (19 steps main, 18 steps alternate):
```
hbw/unload → vgr/pick_up_and_transport → hbw/store_empty_bucket → ov/burn → wt/pick_up_and_transport
→ mm/mill → sm/sort → vgr/pick_up_and_transport → vgr/pick_up_and_transport → wt/pick_up_and_transport
→ mm/deburr → sm/transport → pm/punch_gill → vgr/pick_up_and_transport → hw/human_review
→ vgr/pick_up_and_transport → hbw/get_empty_bucket → vgr/pick_up_and_transport → hbw/store
```
Alternate: omits `/hbw/store_empty_bucket` after first vgr step.
Early exits: after `/hbw/unload` (33%, failure), after `/ov/burn` (33%), after `/hw/human_review` (33%).

**WF_105** (14 steps main, 14 steps alternate):
```
hbw/unload → vgr/pick_up_and_transport → hbw/store_empty_bucket → vgr/pick_up_and_transport
→ ov/burn → wt/pick_up_and_transport → mm/deburr → sm/sort → vgr/pick_up_and_transport
→ hw/human_review → vgr/pick_up_and_transport → hbw/get_empty_bucket → vgr/pick_up_and_transport
→ hbw/store
```
Alternate: different vgr sequence before store.
Early exits: after `/sm/sort` (100% of exits).

**WF_108** (15 steps, 100% main sequence):
```
hbw/unload → vgr/pick_up_and_transport → hbw/store_empty_bucket → ov/burn → wt/pick_up_and_transport
→ mm/drill → mm/deburr → sm/sort → vgr/pick_up_and_transport → vgr/pick_up_and_transport
→ hw/human_review → hbw/get_empty_bucket → vgr/pick_up_and_transport → vgr/pick_up_and_transport
→ hbw/store
```
Early exits: after `/hw/human_review` (100% of exits).

**WF_109** (13 steps, no complete cases — longest partial):
```
hbw/unload → vgr/pick_up_and_transport → hbw/store_empty_bucket → vgr/pick_up_and_transport
→ ov/burn → ov/temper → wt/pick_up_and_transport → mm/mill → mm/deburr → sm/transport
→ pm/punch_ribbing → vgr/pick_up_and_transport → hw/human_review
```
Early exits: after `/hw/human_review` (100%).

**WF_1106** (14 steps main, 14 steps alternate):
```
hbw/unload → vgr/pick_up_and_transport → hbw/store_empty_bucket → ov/burn → wt/pick_up_and_transport
→ mm/mill → sm/transport → dm/cylindrical_drill → vgr/pick_up_and_transport → hw/human_review
→ hbw/get_empty_bucket → vgr/pick_up_and_transport → vgr/pick_up_and_transport → hbw/store
```
Alternate: uses `/mm/transport_from_to` instead of `/mm/mill`.
Early exits: after `/dm/cylindrical_drill` (50%), after `/hw/human_review` (50%).

**WF_1107** (15 steps main, 15 steps alternate):
```
hbw/unload → vgr/pick_up_and_transport → hbw/store_empty_bucket → vgr/pick_up_and_transport
→ ov/burn → wt/pick_up_and_transport → mm/transport_from_to → sm/transport → pm/punch_ribbing
→ vgr/pick_up_and_transport → hw/human_review → hbw/get_empty_bucket → vgr/pick_up_and_transport
→ vgr/pick_up_and_transport → hbw/store
```
Alternate: uses `/mm/mill` + `/pm/punch_recesses` instead of `/mm/transport_from_to` + `/pm/punch_ribbing`.
No early exits (both cases complete).

### 4.3 Common Structural Patterns

All variants share a common backbone:
1. **Entry**: `hbw/unload` → `vgr/pick_up_and_transport` → (optional `hbw/store_empty_bucket`)
2. **Processing**: `ov/burn` → transport → machining (mm/sm/dm/pm)
3. **Quality**: `hw/human_review`
4. **Exit**: `hbw/get_empty_bucket` → `vgr/pick_up_and_transport` → `hbw/store`

The `/hbw/store_empty_bucket` step is conditional (present in ~50-100% of variants depending on routing).

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Best Rule | Agreement | FIFO Rejected? | Priority Order |
|---|---|---|---|---|
| **hbw** | case_age | 98.5% | **Yes** (50%) | `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload` |
| **vgr** | FIFO | 100% | No | — |
| Other classes | FIFO (default) | — | No contention | — |

**hbw priority queue:** The hbw workstation serves `/hbw/store` (completion) first, then `/hbw/get_empty_bucket`, then `/hbw/store_empty_bucket`, and finally `/hbw/unload` (new arrivals). This is equivalent to a case_age policy (oldest case first) and explains the 28% prioritization share in waiting times.

### 5.2 Waiting Time Decomposition

| Resource Class | Steps | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|---|
| hbw | 104 | 144.8 | 27.5% | 28.3% | 44.2% |
| vgr | 127 | 23.0 | 49.5% | 0% | 50.5% |
| mm | 54 | 4.9 | 0% | 0% | 100% |
| ov | 47 | 5.0 | 0% | 0% | 100% |
| wt | 41 | 4.7 | 0% | 0% | 100% |
| sm | 37 | 2.3 | 0% | 0% | 100% |
| hw | 30 | 2.9 | 0% | 0% | 100% |
| dm | 8 | 2.3 | 0% | 0% | 100% |
| pm | 13 | 1.9 | 0% | 0% | 100% |

**Overall:** 29.5% contention, 22.6% prioritization, 47.9% extraneous (resource idle while case waits).

**Key findings:**
- `hbw` is the main bottleneck: mean wait 144.8s, with significant contention (27.5%) and prioritization (28.3%).
- `vgr` has moderate contention (49.5%) but no prioritization — FIFO is consistent.
- All other resources show 0% contention — waiting is entirely extraneous (hand-off/transport delays).

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 38 |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| WIP at release (mean ± std) | 5.0 ± 2.3 |
| Release regime | Two-regime (bursts + gaps) |
| Number of bursts | 14 |
| Mean burst size | 2.7 |
| Burst IAT (mean) | 2.4 s |
| Gap IAT (mean) | 394.7 s |
| Completion-triggered (within 30s) | 23.7% (lift 1.39 over chance) |

Releases come in bursts of 1-9 cases (mean 2.7), separated by long gaps (mean ~395s). There is a modest lift for releases within 30s of a completion (1.39x over chance), but the verdict is "open" — no strict WIP cap or completion-triggered policy is enforced.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 68.4% (26/38) |
| Steps with overlap | 8.0% |
| Overlapping steps per completed case | 1.57 |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

**Interpretation:** The next step is often requested before the previous one completes its resource hold. This is physically plausible: while `hbw/store_empty_bucket` is running, the system pre-requests the next processing station (`ov/burn` or `wt/pick_up_and_transport`). These 5 concurrent pairs are modeled in the spec.

## 6. Failure Events

9 failure outcomes observed across the dataset. Per context guidance, failures are modeled as retry-on-same-resource with a delay. Failure points include:
- `/hbw/unload` (failure) — cases WF_102, WF_104
- `/vgr/pick_up_and_transport` (failure) — case WF_102
- `/hw/human_review` (failure) — case WF_109

## 7. Spec Sections Written

The following spec sections have been written to `simulation_spec.json`:

- **window**: t0, horizon, terminal/first activities
- **resources**: 15 resources across 9 classes, all capacity 1
- **variants**: 9 variants with full routing sequences, resource mappings, early exits, and concurrency flags
- **control_policies**: hbw priority queue, vgr FIFO, open bursty release, 5 concurrent pairs
- **initial_state**: 0 WIP at start, no excluded cases
- **assumptions**: 15 documented modelling assumptions

## 8. Deviations from Evidence

No deviations detected. The spec is fully consistent with the discovery tool evidence (`check_spec_against_evidence` returned 0 deviations).
