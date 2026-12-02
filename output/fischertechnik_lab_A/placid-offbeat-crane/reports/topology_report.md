# Topology Report — Fischertechnik Lab A

**Generated from event log:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases)  
**Observation window:** 2021-07-06 15:08:27 → 15:61:51 UTC (~53 min, 3183 s)

---

## 1. Resources

| Resource | Class | Capacity | Role |
|----------|-------|----------|------|
| `hbw_1` | hbw | 1 | Horizontal banding workstation (shop floor 1) |
| `hbw_2` | hbw | 1 | Horizontal banding workstation (shop floor 2) |
| `vgr_1` | vgr | 1 | Vertical gripper robot (shop floor 1) |
| `vgr_2` | vgr | 1 | Vertical gripper robot (shop floor 2) |
| `ov_1` | ov | 1 | Oven (shop floor 1) |
| `ov_2` | ov | 1 | Oven (shop floor 2) |
| `mm_1` | mm | 1 | Milling machine (shop floor 1) |
| `mm_2` | mm | 1 | Milling machine (shop floor 2) |
| `sm_1` | sm | 1 | Sorting/transport machine (shop floor 1) |
| `sm_2` | sm | 1 | Sorting/transport machine (shop floor 2) |
| `wt_1` | wt | 1 | Transport trolley (shop floor 1) |
| `wt_2` | wt | 1 | Transport trolley (shop floor 2) |
| `pm_1` | pm | 1 | Punching machine (shop floor 1) |
| `dm_2` | dm | 1 | Drilling machine (shop floor 2) |
| `hw_1` | hw | 1 | Human workstation |

**Key structural finding:** Resources are paired by shop floor (`_1` / `_2`), except `pm` (only floor 1) and `dm` (only floor 2). The human workstation (`hw_1`) is shared across all variants.

---

## 2. Product Variants and Routings

**9 variants** observed, each with ~11.1% share of released cases. Only **3 variants** (WF_101, WF_102, WF_1106) have complete cases reaching `/hbw/store`.

### Variant Summary

| Variant | Probability | Steps | Complete Cases | Early Exit Prob. | Early Exit After |
|---------|-------------|-------|----------------|------------------|------------------|
| WF_101 | 0.1333 | 15 | 1/2 | 0.50 | Step 12 (`/hw/human_review`) |
| WF_102 | 0.1333 | 13 | 1/2 | 0.50 | Step 10 (`/hw/human_review`) |
| WF_103 | 0.1333 | 14 | 0/2 | 1.00 | Step 13 or 14 |
| WF_104 | 0.0667 | 15 | 0/1 | 1.00 | Step 15 |
| WF_105 | 0.1333 | 12 | 0/2 | 1.00 | Step 9 or 12 |
| WF_108 | 0.0667 | 13 | 0/1 | 1.00 | Step 13 |
| WF_109 | 0.0667 | 14 | 0/1 | 1.00 | Step 14 |
| WF_1106 | 0.1333 | 14 | 1/2 | 0.50 | Step 9 |
| WF_1107 | 0.1333 | 13 | 0/2 | 1.00 | Step 3 or 13 |

### Common Routing Pattern

All variants follow a similar macro-structure:
1. **Start:** `/hbw/unload` at `hbw_2` (except WF_104 which starts mid-process)
2. **Transport:** `/vgr/pick_up_and_transport` at `vgr_2`
3. **Processing:** Variant-specific machining steps (burn, temper, mill, deburr, drill, punch, sort)
4. **Quality gate:** `/hw/human_review` at `hw_1`
5. **End:** `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store` at `hbw_1`

### Variant-Specific Activities

| Activity | Variants using it | Resource |
|----------|-------------------|----------|
| `/ov/burn` | WF_101, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1107 | ov_1 or ov_2 |
| `/ov/temper` | WF_101, WF_103, WF_109 | ov_1 |
| `/mm/mill` | WF_101, WF_103, WF_104, WF_109 | mm_1 or mm_2 |
| `/mm/deburr` | WF_101, WF_103, WF_104, WF_105, WF_108 | mm_1 or mm_2 |
| `/mm/drill` | WF_102, WF_108, WF_1107 | mm_1 or mm_2 |
| `/sm/sort` | WF_101, WF_104, WF_105, WF_108 | sm_1 or sm_2 |
| `/sm/transport` | WF_102, WF_103, WF_104, WF_109, WF_1106, WF_1107 | sm_1 or sm_2 |
| `/pm/punch_recesses` | WF_103 | pm_1 |
| `/pm/punch_gill` | WF_104 | pm_1 |
| `/pm/punch_ribbing` | WF_109, WF_1107 | pm_1 |
| `/dm/lower` | WF_102 | dm_2 |
| `/dm/cylindrical_drill` | WF_1106 | dm_2 |
| `/wt/pick_up_and_transport` | WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107 | wt_1 or wt_2 |

### Early Exits

12 of 18 cases (67%) terminate before reaching `/hbw/store`. These are modelled as early exits (scrap/abandonment), not window truncation — they end well inside the observation window. The most common early exit point is after `/hw/human_review` (quality gate rejection).

---

## 3. Censoring Summary

| Category | Count | Cases |
|----------|-------|-------|
| Complete (reached `/hbw/store`) | 3 | WF_101_31, WF_102_32, WF_1106_21 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior (early exit) | 12 | All remaining cases |
| Left-censored | 0 | — |
| Initial WIP | 0 | — |

**Implication:** Routing estimates for 6 of 9 variants are based on partial cases only. The 3 right-censored cases are excluded from routing estimation.

---

## 4. Control Logic

### 4.1 Queue Discipline

| Resource Class | Best Rule | Agreement | FIFO Rejected? | Priority Order |
|---------------|-----------|-----------|----------------|----------------|
| **hbw** | activity_priority | 97.1% | **Yes** (55.9%) | `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| **vgr** | FIFO | 100% | No | — |
| Other classes | FIFO (default) | — | No contention | — |

**Evidence:** `hbw` has 34 decision points. The learned priority order explains 97.1% of observed service choices vs 55.9% for FIFO. The dominant overtaking pattern: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (55 instances). Model `hbw` resources as `simpy.PriorityResource`.

### 4.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|------------|----------------|------------|
| hbw | 289.0 | 18.1% | 17.6% | **64.3%** |
| vgr | 26.4 | 45.6% | 0.0% | 54.4% |
| mm | 6.2 | 0.0% | 0.0% | 100% |
| ov | 6.2 | 0.0% | 0.0% | 100% |
| wt | 5.5 | 0.0% | 0.0% | 100% |
| sm | 2.7 | 0.0% | 0.0% | 100% |
| hw | 3.9 | 0.0% | 0.0% | 100% |
| dm | 4.1 | 0.0% | 0.0% | 100% |
| pm | 3.2 | 0.0% | 0.0% | 100% |

**Key finding:** 64% of `hbw` waiting time is *extraneous* — the resource is idle while the case waits. This indicates hand-off/transport delays dominate, not resource contention. Only `vgr` shows material contention (45.6%).

### 4.3 Release Control

| Metric | Value |
|--------|-------|
| Verdict | **Open (bursty releases)** |
| Total releases | 18 |
| Max WIP | 12 |
| Time-averaged WIP | 7.09 |
| Number of bursts | 7 |
| Mean burst size | 2.57 |
| Gap IAT (mean) | 377.5 s |
| Burst IAT (mean) | 1.6 s |
| Completion-triggered share | 0% |

**Implication:** Cases arrive in bursts (up to 8 cases in one burst), not triggered by completions. Model as an open arrival stream with burst/gap inter-arrival structure.

### 4.4 Intra-Case Concurrency

50% of cases exhibit overlapping steps (a next step is requested before the previous one completes).

| Overlapping Pair | Count | Mean Overlap (s) |
|-----------------|-------|------------------|
| `/hbw/store_empty_bucket` → `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 2 | 26.5 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 1 | 27.4 |
| `/hbw/get_empty_bucket` → `/mm/transport_from_to` | 1 | 31.2 |
| `/hbw/store_empty_bucket` → `/wt/pick_up_and_transport` | 1 | 30.1 |

**Modelling decision:** 3 material concurrent pairs are modelled:
- `/hbw/store_empty_bucket` || `/ov/burn`
- `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
- `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`

This reflects the physical reality that downstream resources are requested while upstream activities are still running (pipelined hand-offs).

---

## 5. Confidence Notes and Limitations

1. **Thin complete-case data:** Only 3/18 cases reach the terminal activity. Routing for 6 variants is inferred from partial trajectories and may be incomplete.
2. **Early exits dominate:** 67% of cases terminate before completion. The simulation must model early exit probabilities per variant.
3. **Failure/retry not modelled:** 8 activity failures (4.2%) were observed with retries. The topology spec captures the successful routing but not the failure/retry loop.
4. **Extraneous waiting:** Most waiting time across resources is extraneous (resource idle while case waits), suggesting the dominant bottleneck is hand-off/transport coordination, not resource capacity.
5. **Bursty arrivals:** The release pattern shows clear burst/gap structure. A simple Poisson arrival process would not reproduce the observed WIP dynamics.

---

## 6. Spec Sections Written

The following spec sections have been written to `simulation_spec.json`:
- **window:** t0, horizon, terminal/first activities
- **resources:** 15 concrete resources across 9 classes
- **variants:** 9 variants with full step sequences, resource assignments, concurrency flags, and early exit probabilities
- **control_policies:** hbw priority queue, vgr FIFO, bursty open release, intra-case concurrency pairs
- **initial_state:** 0 WIP at start, 3 right-censored cases excluded
- **assumptions:** 13 modelling assumptions documented
