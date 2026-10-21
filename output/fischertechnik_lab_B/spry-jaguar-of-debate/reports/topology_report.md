# Topology Report — Fischertechnik Lab B

## 1. Dataset Overview

| Metric | Value |
|--------|-------|
| Total activity instances | 461 |
| Total cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Observation window | 2021-06-30 15:24:34 → +5943.7 s (~99 min) |
| Success rate | 98.0% (452/461) |
| Failed instances | 9 |

## 2. Resource Topology

15 concrete resources across 9 resource classes, split across two shop floors (suffix `_1` / `_2`):

| Resource | Class | Shop Floor | Capacity | Role |
|----------|-------|------------|----------|------|
| `hbw_1` | hbw | 1 | 1 | Handling base station (bucket warehouse) |
| `hbw_2` | hbw | 2 | 1 | Handling base station (bucket warehouse) |
| `vgr_1` | vgr | 1 | 1 | Vertical gripper robot |
| `vgr_2` | vgr | 2 | 1 | Vertical gripper robot |
| `ov_1` | ov | 1 | 1 | Oven (burn/temper) |
| `ov_2` | ov | 2 | 1 | Oven (burn/temper) |
| `mm_1` | mm | 1 | 1 | Milling machine |
| `mm_2` | mm | 2 | 1 | Milling machine |
| `wt_1` | wt | 1 | 1 | Water table |
| `wt_2` | wt | 2 | 1 | Water table |
| `sm_1` | sm | 1 | 1 | Sorting machine |
| `sm_2` | sm | 2 | 1 | Sorting machine |
| `pm_1` | pm | 1 | 1 | Punching machine |
| `dm_2` | dm | 2 | 1 | Drilling machine |
| `hw_1` | hw | 1 | 1 | Human workstation (review) |

**Shop floor pattern:** All variants start on shop floor 2 (`hbw_2`, `vgr_2`, `ov_2`, `mm_2`, `wt_2`, `sm_2`) and transition to shop floor 1 (`vgr_1`, `ov_1`, `mm_1`, `wt_1`, `sm_1`, `hbw_1`) for finishing operations.

## 3. Process Variants and Routing

### 3.1 Variant Mix (all released cases)

| Variant | Cases | Share | Completed | Early Exit Prob. |
|---------|-------|-------|-----------|------------------|
| WF_101 | 6 | 15.8% | 2 | 66.7% |
| WF_102 | 5 | 13.2% | 2 | 60.0% |
| WF_103 | 5 | 13.2% | 0 | 100.0% |
| WF_104 | 5 | 13.2% | 2 | 60.0% |
| WF_105 | 4 | 10.5% | 2 | 50.0% |
| WF_108 | 3 | 7.9% | 2 | 33.3% |
| WF_109 | 4 | 10.5% | 0 | 100.0% |
| WF_1106 | 4 | 10.5% | 2 | 50.0% |
| WF_1107 | 2 | 5.3% | 2 | 0.0% |

### 3.2 Routing Sequences (main sequences from complete cases)

**WF_101** (16 steps, 100% main sequence):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_102** (13 steps, 50% main; 1 alternative with `/hbw/store_empty_bucket` after first transport):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/drill` → `/sm/transport` → `/dm/lower` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_103** (13 steps, no complete cases — longest partial):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/transport` → `/pm/punch_recesses` → `/vgr/pick_up_and_transport` → `/hw/human_review`

**WF_104** (19 steps, 50% main; 1 alternative without `/hbw/store_empty_bucket`):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/mill` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/wt/pick_up_and_transport` → `/mm/deburr` → `/sm/transport` → `/pm/punch_gill` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_105** (14 steps, 50% main; 1 alternative with different vgr sequence at end):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_108** (15 steps, 100% main):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/drill` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_109** (13 steps, no complete cases — longest partial):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/transport` → `/pm/punch_ribbing` → `/vgr/pick_up_and_transport` → `/hw/human_review`

**WF_1106** (14 steps, 50% main; 1 alternative with `/mm/transport_from_to` instead of `/mm/mill`):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/mill` → `/sm/transport` → `/dm/cylindrical_drill` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_1107** (15 steps, 50% main; 1 alternative with `/mm/mill` + `/pm/punch_recesses` instead of `/mm/transport_from_to` + `/pm/punch_ribbing`):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/transport_from_to` → `/sm/transport` → `/pm/punch_ribbing` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

### 3.3 Common Routing Pattern

All variants follow a two-phase structure:
1. **Phase 1 (Shop Floor 2):** Unload → transport → process (burn, mill, drill, etc.) → sort/transport
2. **Phase 2 (Shop Floor 1):** Transport → human review → bucket handling → store

The `/hw/human_review` step is a common gate: many variants exit after this step (early exit at review).

## 4. Early Exits

24 of 38 cases (63.2%) exit before reaching `/hbw/store`. These are real process exits (scrap/abandonment after quality review), not window truncation.

| Variant | Early Exit Prob. | Exit Points |
|---------|-----------------|-------------|
| WF_101 | 66.7% | After `/hw/human_review` (75%), after `/vgr/pick_up_and_transport` (25%) |
| WF_102 | 60.0% | After `/hw/human_review` (33%), after `/vgr/pick_up_and_transport` failure (33%), after `/hbw/unload` failure (33%) |
| WF_103 | 100% | After `/hw/human_review` (80%), after `/ov/burn` (20%) |
| WF_104 | 60.0% | After `/hw/human_review` (33%), after `/ov/burn` (33%), after `/hbw/unload` failure (33%) |
| WF_105 | 50.0% | After `/sm/sort` (100%) |
| WF_108 | 33.3% | After `/hw/human_review` (100%) |
| WF_109 | 100% | After `/hw/human_review` (100%) |
| WF_1106 | 50.0% | After `/hw/human_review` (50%), after `/dm/cylindrical_drill` (50%) |
| WF_1107 | 0.0% | — |

**Key finding:** `/hw/human_review` is the dominant early exit point across variants — quality review rejects lead to case termination.

## 5. Censoring Analysis

- **Window start:** No initial WIP (0 cases in progress at t₀)
- **Right-censored:** 0 cases (no cases cut by window end)
- **Left-censored:** 0 cases (no cases started before window)
- **Incomplete interior:** 24 cases (real early exits, not truncation)
- **Complete cases:** 14 (used for routing estimation)

## 6. Control Logic

### 6.1 Queue Disciplines

| Resource Class | Best Rule | FIFO Agreement | Decision |
|---------------|-----------|---------------|----------|
| **hbw** | case_age (98.5%) | 50.0% | **Priority queue** — FIFO rejected |
| **vgr** | FIFO (100%) | 100% | FIFO |

**hbw priority order** (learned from overtaking patterns):
1. `/hbw/store` (highest priority)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest priority)

The dominant overtaking pattern: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences). This means storing empty buckets is prioritized over unloading new workpieces.

### 6.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|------------|----------------|------------|
| hbw | 144.8 | 27.5% | 28.3% | 44.2% |
| vgr | 23.0 | 49.5% | 0.0% | 50.5% |
| All others | < 7 | 0% | 0% | 100% |

- **hbw:** 28% of waiting is due to later-enabled steps overtaking (non-FIFO discipline). 44% is extraneous (resource idle while case waits — hand-off/transport delay).
- **vgr:** 50% contention (resource busy), 50% extraneous (hand-off delay). No prioritization.
- **All other resources:** 100% extraneous waiting — delays are caused by upstream hand-off, not resource contention.

### 6.3 Release Control

- **Verdict:** Open (bursty releases)
- **Max WIP:** 9 cases
- **Time-averaged WIP:** 5.91
- **Release pattern:** Two-regime (bursts + gaps)
  - **Burst IAT:** mean 2.4 s (within bursts)
  - **Gap IAT:** mean 394.7 s (between bursts)
  - **Burst size:** mean 2.7 (range: 1–9)
  - **14 bursts** observed over the window
- **Completion-triggered:** No strong signal (within 5s: 2.6% vs 3.1% chance; within 30s: 23.7% vs 17.0% chance)

New cases arrive in bursts (likely batch releases), not triggered by completions.

### 6.4 Intra-Case Concurrency

68.4% of cases exhibit overlapping steps (next step starts before previous completes).

**Top overlapping pairs:**

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|-------------------|---------------|---------------|------------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

**Interpretation:** While a bucket is being stored at `hbw`, the next processing step (burn, transport, water table) is already requested. This is physically plausible — the system pre-requests downstream resources while the current operation is still running.

**Modelled concurrent pairs:**
1. `/hbw/store_empty_bucket` || `/ov/burn`
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
3. `/hbw/get_empty_bucket` || `/vgr/pick_up_and_transport`
4. `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`
5. `/hbw/store_empty_bucket` || `/wt/pick_up_and_transport`

## 7. Simulation Spec Summary

### Resources
- 15 concrete resources, 9 classes, all capacity 1
- Two shop floors: `_1` (finishing) and `_2` (processing)

### Variants
- 9 variants with probabilities from observed release mix
- All variants modelled with main sequences and early exit probabilities
- WF_103 and WF_109 have no complete cases; routing inferred from longest partial sequences

### Control Policies
- **Queue discipline:** hbw = priority (case_age), vgr = FIFO, all others = FIFO (no contention observed)
- **Release rule:** Open with bursty arrivals (burst IAT: 2.4s, gap IAT: 394.7s, burst size: 2.7)
- **Intra-case concurrency:** 5 concurrent step pairs modelled

### Initial State
- WIP at start: 0 (no cases in progress at window start)
- No excluded cases

## 8. Assumptions and Notes

1. **WF_103 and WF_109 routing** are based on longest partial sequences (no complete cases). The true terminal activity may differ from `/hbw/store`.
2. **Early exits after `/hw/human_review`** are modelled as quality-rejection scrap. The physical mechanism (rework vs discard) is not observable from the log.
3. **Failed activity instances** (9 total, 2.0%) result in case termination rather than retry in most cases. Retries appear as new instances of the same activity.
4. **Bursty release pattern** suggests batch production scheduling. The gap process (394.7s mean) and burst size (2.7 mean) should be used for arrival modelling, not the mixed mean IAT.
5. **Extraneous waiting** at most resources (100%) indicates the bottleneck is upstream hand-off/transport, not the processing resources themselves.
6. **Shop floor separation** is strict: Phase 1 always uses `_2` resources, Phase 2 always uses `_1` resources. No cross-floor routing observed.
