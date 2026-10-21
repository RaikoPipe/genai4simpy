# Topology Report — Fischertechnik Lab A

**Generated from:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases)
**Observation window:** 2021-07-06 15:08:27 → 16:01:31 UTC (~53 min, 3183 s)

---

## 1 Resources

15 concrete resources across 9 resource classes. Each resource has capacity 1.

| Resource | Class | Full Name | Instances | Activity Count | Shop Floor |
|----------|-------|-----------|-----------|----------------|------------|
| `hbw_1` | hbw | Handling Base Workstation | 2 | 42 | _1 |
| `hbw_2` | hbw | Handling Base Workstation | 2 | 96 | _2 |
| `vgr_1` | vgr | Vertical Gantry Robot | 2 | 111 | _1 |
| `vgr_2` | vgr | Vertical Gantry Robot | 2 | 54 | _2 |
| `mm_1` | mm | Milling Machine | 2 | 42 | _1 |
| `mm_2` | mm | Milling Machine | 2 | 21 | _2 |
| `ov_1` | ov | Oven | 2 | 39 | _1 |
| `ov_2` | ov | Oven | 2 | 15 | _2 |
| `sm_1` | sm | Sorting Machine | 2 | 27 | _1 |
| `sm_2` | sm | Sorting Machine | 2 | 18 | _2 |
| `wt_1` | wt | Water Tank | 2 | 24 | _1 |
| `wt_2` | wt | Water Tank | 2 | 18 | _2 |
| `pm_1` | pm | Punching Machine | 1 | 15 | _1 |
| `dm_2` | dm | Drilling Machine | 1 | 12 | _2 |
| `hw_1` | hw | Human Workstation | 1 | 42 | _1 |

### Resource Topology Notes

- **Shop floor split:** Resources with suffix `_1` handle later-stage activities (post-processing, final transport, storage). Resources with suffix `_2` handle early-stage activities (unloading, initial transport, primary machining).
- **Shared resources:** `hbw` (2 instances) and `vgr` (2 instances) are the most heavily utilized resource classes. `hbw_2` is the busiest single resource (96 activity instances).
- **Single-instance resources:** `pm_1`, `dm_2`, `hw_1` have only one instance observed.
- **No contention** was detected on `dm`, `hw`, `mm`, `ov`, `pm`, `sm`, or `wt` (100% extraneous waiting — delays are hand-off/transport, not resource busy).

---

## 2 Activities

20 distinct activities observed:

| Activity | Resource Class | Instances | Description |
|----------|---------------|-----------|-------------|
| `/vgr/pick_up_and_transport` | vgr | 165 | Material transport between stations |
| `/hbw/unload` | hbw | 51 | Unload raw material |
| `/hbw/store_empty_bucket` | hbw | 45 | Store empty bucket |
| `/wt/pick_up_and_transport` | wt | 42 | Water tank transport |
| `/hw/human_review` | hw | 42 | Human quality review |
| `/ov/burn` | ov | 39 | Oven burn/cure process |
| `/hbw/get_empty_bucket` | hbw | 33 | Retrieve empty bucket |
| `/mm/deburr` | mm | 27 | Deburring operation |
| `/sm/transport` | sm | 27 | Sorting machine transport |
| `/mm/mill` | mm | 18 | Milling operation |
| `/sm/sort` | sm | 18 | Sorting operation |
| `/ov/temper` | ov | 15 | Oven tempering |
| `/mm/drill` | mm | 12 | Drilling operation |
| `/hbw/store` | hbw | 9 | Final storage (terminal) |
| `/dm/lower` | dm | 6 | Drilling machine lower |
| `/pm/punch_recesses` | pm | 6 | Punch recesses |
| `/mm/transport_from_to` | mm | 6 | Milling machine transport |
| `/dm/cylindrical_drill` | dm | 6 | Cylindrical drilling |
| `/pm/punch_ribbing` | pm | 6 | Punch ribbing |
| `/pm/punch_gill` | pm | 3 | Punch gill |

---

## 3 Product Variants

9 variants observed, each with ~11.1% share of released cases. Only 3 variants have complete cases (reach `/hbw/store`).

### Variant Summary

| Variant | Cases | Complete | Share | Steps (main) | Early Exit Prob. | Exit Point |
|---------|-------|----------|-------|-------------|------------------|------------|
| WF_101 | 2 | 1 | 13.3% | 15 | 50% | After `/hw/human_review` (step 12) |
| WF_102 | 2 | 1 | 13.3% | 13 | 50% | After `/hw/human_review` (step 10) |
| WF_103 | 2 | 0 | 13.3% | 14 | 100% | After `/vgr/pick_up_and_transport` or `/hbw/get_empty_bucket` |
| WF_104 | 1 | 0 | 6.7% | 15 | 100% | After `/vgr/pick_up_and_transport` (step 15) |
| WF_105 | 2 | 0 | 13.3% | 12 | 100% | After `/vgr/pick_up_and_transport` or `/hw/human_review` |
| WF_108 | 1 | 0 | 6.7% | 13 | 100% | After `/hbw/get_empty_bucket` (step 13) |
| WF_109 | 1 | 0 | 6.7% | 14 | 100% | After `/hbw/get_empty_bucket` (step 14) |
| WF_1106 | 2 | 1 | 13.3% | 14 | 50% | After `/vgr/pick_up_and_transport` (step 9) |
| WF_1107 | 2 | 0 | 13.3% | 13 | 100% | After `/hbw/get_empty_bucket` or `/hbw/store_empty_bucket` |

### Complete Variant Routings (from complete cases only)

#### WF_101 (15 steps)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/mm/mill` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

#### WF_102 (13 steps)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/wt/pick_up_and_transport` → `/mm/drill` → `/sm/transport` → `/dm/lower` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

#### WF_1106 (14 steps)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/mm/transport_from_to` → `/sm/transport` → `/dm/cylindrical_drill` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

### Common Structural Patterns

- **Start:** All variants begin with `/hbw/unload` (except WF_104, which is missing this step — likely left-censored).
- **Early phase:** `hbw_2` and `vgr_2` dominate early activities (unload, initial transport, store empty bucket).
- **Mid phase:** Processing activities (burn, temper, mill, deburr, drill, sort, punch) on `_1` or `_2` resources depending on variant.
- **Late phase:** `vgr_1` handles most transport in the second half; `hw_1` for human review; `hbw_1` for final bucket operations.
- **End:** Complete variants terminate at `/hbw/store` on `hbw_1`.

---

## 4 Censoring Analysis

| Metric | Value |
|--------|-------|
| Total cases | 18 |
| Complete cases (reach `/hbw/store`) | 3 (16.7%) |
| Right-censored (cut by window end) | 3: WF_104_21, WF_108_18, WF_109_16 |
| Left-censored | 0 |
| Incomplete interior (stop mid-process) | 12 |
| Initial WIP at window start | 0 |

**Key finding:** Only 3/18 cases are complete. The 12 incomplete interior cases are NOT window truncation — they stop mid-process well inside the observation window. These represent real early exits (scrap, abandonment, or process termination after human review). The 3 right-censored cases are excluded from routing estimation.

---

## 5 Control Logic

### 5.1 Queue Disciplines

| Resource Class | Best Rule | Agreement | FIFO Rejected? | Priority Order |
|---------------|-----------|-----------|----------------|----------------|
| `hbw` | activity_priority | 97.1% | **Yes** (55.9%) | `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| `vgr` | FIFO | 100% | No | — |
| All others | FIFO (default) | N/A | No | — |

**Evidence:** `hbw` has 34 decision points. The top overtaking pattern is `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (55 occurrences). This means storing empty buckets is prioritized over unloading new material.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|------------|----------------|------------|
| `hbw` | 289.0 | 18.1% | 17.6% | **64.3%** |
| `vgr` | 26.4 | 45.6% | 0.0% | 54.4% |
| `mm` | 6.2 | 0.0% | 0.0% | 100% |
| `ov` | 6.2 | 0.0% | 0.0% | 100% |
| `wt` | 5.5 | 0.0% | 0.0% | 100% |
| `sm` | 2.7 | 0.0% | 0.0% | 100% |
| `hw` | 3.9 | 0.0% | 0.0% | 100% |
| `pm` | 3.2 | 0.0% | 0.0% | 100% |
| `dm` | 4.1 | 0.0% | 0.0% | 100% |

**Key findings:**
- `hbw` has the longest waits (mean 289s, p90 924s), but 64% is extraneous (resource idle while case waits) — delays are hand-off/transport, not resource contention.
- `vgr` has moderate contention (46%) — genuine resource busy delays.
- All other resources have 100% extraneous waiting — no genuine contention.

### 5.3 Release Control

| Metric | Value |
|--------|-------|
| Verdict | **Open (bursty releases)** |
| Total releases | 17 |
| Max WIP | 12 |
| Time-averaged WIP | 6.87 |
| Release pattern | 6 bursts, mean size 2.8 |
| Burst IAT | 1.6s (mean) |
| Gap IAT | 453s (mean) |
| Completion-triggered | 0% (no lift over chance) |

Releases come in bursts (up to 8 cases within seconds), separated by long gaps (up to 1433s). Not completion-triggered and not WIP-capped.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|--------|-------|
| Cases with overlap | 50% (9/18) |
| Overlapping steps per case (all) | 0.722 |
| Overlapping steps per completed case | 1.667 |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|-------------------|---------------|-------|-----------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 2 | 26.5 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 1 | 27.4 |
| `/hbw/get_empty_bucket` | `/mm/transport_from_to` | 1 | 31.2 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 1 | 30.1 |

**Interpretation:** The next step of a case is often requested before the previous step releases its resource. The dominant pattern is `/hbw/store_empty_bucket` overlapping with downstream activities. This is physically plausible: the system requests the next resource while the current machine is still working.

---

## 6 Early Exits

12/18 cases (67%) never reach the terminal activity `/hbw/store`. These are real process terminations, not window truncation:

- **After human review:** WF_101, WF_102, WF_105 cases exit after `/hw/human_review` (approved/rejected and removed from system)
- **After transport failures:** WF_103, WF_104, WF_1106 cases exit after `/vgr/pick_up_and_transport` failures
- **After bucket operations:** WF_108, WF_109, WF_1107 cases exit after `/hbw/get_empty_bucket` or `/hbw/store_empty_bucket`

Early exit probabilities are modelled per variant in the simulation spec.

---

## 7 Failure Modes

8 failed activity instances observed (4.2% of 192):
- **HTTP 418 (I'm a teapot):** 7 occurrences — precondition not met (e.g., resource not ready)
- **HTTP 401 (Unauthorized):** 1 occurrence — authentication failure

Failed instances are retried with new `identifier:id` values. Retries appear as additional activity instances in the same case.

---

## 8 Modelling Assumptions

1. Only 3/18 cases are complete; routing for 6 variants is based on partial cases and may be incomplete.
2. Early exits are modelled as cases stopping mid-process after human_review or transport failures.
3. `hbw` uses activity_priority queue discipline with order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`.
4. `vgr` uses FIFO; all other resource classes default to FIFO (no contention detected).
5. Release pattern is open with bursty arrivals (6 bursts, mean size 2.8).
6. Intra-case concurrency: `/hbw/store_empty_bucket` overlaps with `/ov/burn` and `/vgr/pick_up_and_transport`.
7. 64% of `hbw` waiting is extraneous (hand-off/transport delays dominate).
8. WF_104 is missing the initial `/hbw/unload` step (left-censored or data gap).
9. Resource suffixes `_1` and `_2` denote two shop-floor instances with stage-based division of labor.
10. Failed activity instances are retried; these are not modelled as separate topology elements.

---

## 9 Spec Sections Written

| Section | Location |
|---------|----------|
| `window` | simulation_spec.json |
| `resources` | simulation_spec.json (15 resources, 9 classes) |
| `variants` | simulation_spec.json (9 variants with routings) |
| `control_policies` | simulation_spec.json (queue disciplines, concurrency, release) |
| `initial_state` | simulation_spec.json (WIP=0, 3 excluded cases) |
| `assumptions` | simulation_spec.json (10 assumptions) |
