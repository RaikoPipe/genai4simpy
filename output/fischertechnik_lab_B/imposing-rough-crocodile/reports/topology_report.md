# Topology Report — Fischertechnik Lab

## 1. Dataset Overview

| Property | Value |
|----------|-------|
| Source file | `work_files/eventlog_cleaned.parquet` |
| Rows | 1,383 (461 activity instances × 3 lifecycle transitions) |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-06-30 15:24:34 → 17:03:37 UTC (~99 min, 5943.7 s) |
| Outcomes | 452 success, 9 failure |
| Complete cases | 14 (reach `/hbw/store`) |
| Incomplete interior cases | 24 (early exits / scrap / abandonment) |

## 2. Censoring Analysis

| Metric | Value |
|--------|-------|
| Window start (t₀) | 2021-06-30T15:24:34.013477+00:00 |
| Window horizon | 5943.7 s |
| Right-censored cases | 0 |
| Left-censored cases | 0 |
| Incomplete interior cases | 24 |
| Initial WIP at window start | 0 |
| Inferred first activity | `/hbw/unload` |
| Inferred terminal activity | `/hbw/store` |

**Key finding:** No cases are truncated by the observation window edges. All 24 incomplete cases are genuine early exits (scrap, abandonment, or process termination after human review). Routing and variant-mix estimates must use the 14 complete cases only.

### Incomplete Interior Cases
24 cases end inside the window without reaching `/hbw/store`:
- `WF_101_13`, `WF_101_15`, `WF_101_16`, `WF_101_17`
- `WF_102_14`, `WF_102_16`, `WF_102_17`
- `WF_103_14`, `WF_103_15`, `WF_103_16`, `WF_103_17`, `WF_103_18`
- `WF_104_10`, `WF_104_7`, `WF_104_9`
- `WF_105_10`, `WF_105_11`
- `WF_108_8`
- `WF_109_5`, `WF_109_6`, `WF_109_7`, `WF_109_8`
- `WF_1106_6`, `WF_1106_9`

## 3. Resources

| Resource | Class | Capacity | Activities Served |
|----------|-------|----------|-------------------|
| `hbw_1` | hbw | 1 | `/hbw/get_empty_bucket`, `/hbw/store` |
| `hbw_2` | hbw | 1 | `/hbw/unload`, `/hbw/store_empty_bucket` |
| `vgr_1` | vgr | 1 | `/vgr/pick_up_and_transport` (post-processing) |
| `vgr_2` | vgr | 1 | `/vgr/pick_up_and_transport` (initial transport) |
| `mm_1` | mm | 1 | `/mm/mill`, `/mm/deburr`, `/mm/transport_from_to` |
| `mm_2` | mm | 1 | `/mm/mill`, `/mm/drill`, `/mm/deburr` |
| `ov_1` | ov | 1 | `/ov/burn`, `/ov/temper` |
| `ov_2` | ov | 1 | `/ov/burn` |
| `wt_1` | wt | 1 | `/wt/pick_up_and_transport` |
| `wt_2` | wt | 1 | `/wt/pick_up_and_transport` |
| `sm_1` | sm | 1 | `/sm/sort`, `/sm/transport` |
| `sm_2` | sm | 1 | `/sm/sort`, `/sm/transport` |
| `pm_1` | pm | 1 | `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` |
| `dm_2` | dm | 1 | `/dm/lower`, `/dm/cylindrical_drill` |
| `hw_1` | hw | 1 | `/hw/human_review` |

**Resource classes:** 9 classes (hbw, vgr, mm, ov, wt, sm, pm, dm, hw), 15 concrete resources.

### Resource Specialization
- **hbw_1** handles end-of-line activities (get_empty_bucket, store)
- **hbw_2** handles beginning-of-line activities (unload, store_empty_bucket)
- **vgr_1** handles post-processing transport; **vgr_2** handles initial transport
- **mm_1** and **mm_2** serve different variant groups (mm_1: line 1 variants, mm_2: line 2 variants)
- **ov_1** serves line 1 (burn + temper); **ov_2** serves line 2 (burn only)
- **wt_1** and **wt_2** serve different variant groups
- **sm_1** and **sm_2** serve different variant groups
- **pm_1** is shared across all punching activities
- **dm_2** is the only drilling resource
- **hw_1** is the only human review station (bottleneck for quality decisions)

## 4. Variant Routing

### Variant Mix (All Cases)

| Variant | Cases | Share | Completed | Early Exit Prob. |
|---------|-------|-------|-----------|------------------|
| WF_101 | 6 | 15.8% | 2 | 66.7% |
| WF_102 | 5 | 13.2% | 2 | 60.0% |
| WF_103 | 5 | 13.2% | 0 | 100% |
| WF_104 | 5 | 13.2% | 2 | 60.0% |
| WF_105 | 4 | 10.5% | 2 | 50.0% |
| WF_108 | 3 | 7.9% | 2 | 33.3% |
| WF_109 | 4 | 10.5% | 0 | 100% |
| WF_1106 | 4 | 10.5% | 2 | 50.0% |
| WF_1107 | 2 | 5.3% | 2 | 0% |

### Routing Structure

All variants follow a common pattern:
1. **Initial phase** (hbw_2 line): `/hbw/unload` → `/vgr/pick_up_and_transport` (vgr_2) → optional `/hbw/store_empty_bucket`
2. **Processing phase** (two parallel lines):
   - **Line 1** (mm_1, ov_1, wt_1, sm_1): WF_101, WF_103, WF_105, WF_109, WF_1107
   - **Line 2** (mm_2, ov_2, wt_2, sm_2, dm_2): WF_102, WF_104, WF_108, WF_1106
3. **Quality gate** (shared): `/hw/human_review` (hw_1)
4. **Final phase** (hbw_1 line): `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` (vgr_1) → `/hbw/store`

### Variant-Specific Sequences (from Complete Cases)

#### WF_101 (16 steps, line 1)
`unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket → vgr → vgr → store`

#### WF_102 (13 steps, line 2)
`unload → vgr → burn → wt → drill → transport → lower → vgr → human_review → vgr → get_empty_bucket → vgr → store`
- Alternative (1 case): includes `/hbw/store_empty_bucket` after initial vgr

#### WF_103 (13 steps, line 1, no complete cases)
`unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → transport → punch_recesses → vgr → human_review`
- All cases exit at human_review (80%) or burn (20%)

#### WF_104 (19 steps, line 2)
`unload → vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → wt → deburr → transport → punch_gill → vgr → human_review → vgr → get_empty_bucket → vgr → store`
- Alternative (1 case): omits `/hbw/store_empty_bucket`

#### WF_105 (14 steps, line 1)
`unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store`
- Alternative (1 case): different vgr sequence at end

#### WF_108 (15 steps, line 2)
`unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → get_empty_bucket → vgr → vgr → store`

#### WF_109 (13 steps, line 1, no complete cases)
`unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → transport → punch_ribbing → vgr → human_review`
- All cases exit at human_review

#### WF_1106 (14 steps, line 2)
`unload → vgr → store_empty_bucket → burn → wt → mill → transport → cylindrical_drill → vgr → human_review → get_empty_bucket → vgr → vgr → store`
- Alternative (1 case): uses `/mm/transport_from_to` instead of `/mm/mill`

#### WF_1107 (15 steps, mixed)
`unload → vgr → store_empty_bucket → vgr → burn → wt → transport_from_to → transport → punch_ribbing → vgr → human_review → get_empty_bucket → vgr → vgr → store`
- Alternative (1 case): uses `/mm/mill` + `/pm/punch_recesses` instead

### Early Exit Patterns

| Variant | Exit Points | Exit Probabilities |
|---------|-------------|-------------------|
| WF_101 | After `/hw/human_review` (75%), after `/vgr/pick_up_and_transport` (25%) | 66.7% |
| WF_102 | After `/hw/human_review` (33%), after `/vgr/pick_up_and_transport` failure (33%), after `/hbw/unload` failure (33%) | 60.0% |
| WF_103 | After `/hw/human_review` (80%), after `/ov/burn` (20%) | 100% |
| WF_104 | After `/hw/human_review` (33%), after `/ov/burn` (33%), after `/hbw/unload` failure (33%) | 60.0% |
| WF_105 | After `/sm/sort` (100%) | 50.0% |
| WF_108 | After `/hw/human_review` (100%) | 33.3% |
| WF_109 | After `/hw/human_review` (100%) | 100% |
| WF_1106 | After `/hw/human_review` (50%), after `/dm/cylindrical_drill` (50%) | 50.0% |
| WF_1107 | — | 0% |

**Key insight:** Early exits predominantly occur after `/hw/human_review` — the quality gate. Cases that fail inspection are scrapped/abandoned. Some variants (WF_103, WF_109) have 100% early exit rates, suggesting they are always rejected at quality review.

### Optional/Conditional Steps

- `/hbw/store_empty_bucket`: Present in most variants but absent in some WF_102 and WF_104 cases (50% step presence in complete cases)
- `/mm/transport_from_to` vs `/mm/mill`: Alternative activities in WF_1106 and WF_1107
- `/pm/punch_ribbing` vs `/pm/punch_recesses` vs `/pm/punch_gill`: Variant-specific punching

### Failure Patterns

9 failures observed across the dataset:
- `/hbw/store_empty_bucket`: 2 failures
- `/wt/pick_up_and_transport`: 4 failures
- `/hbw/unload`: 2 failures
- `/vgr/pick_up_and_transport`: 1 failure

Failures lead to case termination (early exit) with no retry observed. Per the modelling context, failures should be modelled as retry-on-same-resource with a delay.

## 5. Queue Disciplines

### Resource Class: hbw (Priority Queue)

| Rule | Agreement |
|------|-----------|
| case_age | 98.5% |
| activity_priority | 97.0% |
| most_progressed | 66.4% |
| FIFO | 50.0% |
| LIFO | 50.0% |

**Verdict:** FIFO is **rejected** for hbw resources. The best rule is `case_age` (oldest case first), equivalent to `activity_priority`.

**Learned activity priority order:**
1. `/hbw/store` (highest priority — completion)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest priority — new arrivals)

**Evidence:** 66 decision points, 34 with mixed activities. The dominant overtaking pattern is `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences). This means storing empty buckets is prioritized over unloading new workpieces.

### Resource Class: vgr (FIFO Queue)

| Rule | Agreement |
|------|-----------|
| FIFO | 100% |
| activity_priority | 100% |

**Verdict:** FIFO is **consistent** for vgr resources. 21 decision points, all FIFO-consistent.

### Other Resource Classes

No contention observed (0% share_contention) for: dm, hw, mm, ov, pm, sm, wt. These resources are never busy when a case arrives, so queue discipline is irrelevant.

## 6. Waiting Time Decomposition

### Overall

| Cause | Share |
|-------|-------|
| Contention (resource busy with earlier cases) | 31.2% |
| Prioritization (resource busy with later cases — overtaking) | 23.4% |
| Extraneous (resource idle — hand-off/transport delays) | 45.4% |

### By Resource Class

| Resource Class | N Steps | Mean Wait (s) | P90 Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------|---------------|--------------|------------|----------------|------------|
| hbw | 104 | 144.8 | 525.3 | 28.4% | 29.3% | 42.3% |
| vgr | 127 | 23.0 | 65.0 | 55.6% | 0.0% | 44.4% |
| mm | 54 | 4.9 | 5.9 | 0.0% | 0.0% | 100% |
| ov | 47 | 5.0 | 6.3 | 0.0% | 0.0% | 100% |
| wt | 41 | 4.7 | 5.7 | 0.0% | 0.0% | 100% |
| sm | 37 | 2.3 | 3.0 | 0.0% | 0.0% | 100% |
| hw | 30 | 2.9 | 4.7 | 0.0% | 0.0% | 100% |
| dm | 8 | 2.3 | 2.8 | 0.0% | 0.0% | 100% |
| pm | 13 | 1.9 | 2.4 | 0.0% | 0.0% | 100% |

**Key findings:**
- **hbw** is the main bottleneck: mean wait 144.8s, P90 525.3s. 29% of waiting is due to prioritization (overtaking).
- **vgr** has moderate contention (55.6%) but no prioritization.
- All other resources have 100% extraneous waiting — delays are caused by hand-off/transport, not resource contention.

### Top Activities by Waiting

| Activity | N Steps | Mean Wait (s) | P90 Wait (s) |
|----------|---------|---------------|--------------|
| `/hbw/unload` | 38 | 385.6 | 700.0 |
| `/hbw/store_empty_bucket` | 37 | 7.1 | 5.2 |
| `/vgr/pick_up_and_transport` | 127 | 23.0 | 65.0 |
| `/hbw/get_empty_bucket` | 15 | 6.1 | 9.8 |

## 7. Release Control

| Metric | Value |
|--------|-------|
| Total releases | 38 |
| Max WIP | 9 |
| Time-averaged WIP | 5.92 |
| Share of time at max WIP | 15.9% |
| WIP at release (mean ± std) | 5.0 ± 2.3 |
| Release regime | **Two-regime (bursty)** |

### Burst Characteristics

| Metric | Value |
|--------|-------|
| Number of bursts | 14 |
| Mean burst size | 2.7 |
| Burst IAT (mean) | 2.4 s |
| Gap IAT (mean) | 394.7 s |
| Gap-to-burst ratio | 161.5 |

### Completion-Triggered Release

| Window | Share | Chance | Lift |
|--------|-------|--------|------|
| Within 5s of completion | 2.6% | 3.1% | 0.86 |
| Within 30s of completion | 28.9% | 17.0% | 1.70 |

**Verdict:** **Open (bursty releases)**. Releases come in bursts of 1-9 cases spaced ~2.4s apart, with gaps of ~395s between bursts. There is a modest lift (1.7×) for releases within 30s of a completion, but the 5s window shows no lift over chance. The system does not appear to use a strict WIP cap or completion-triggered release policy.

## 8. Intra-Case Concurrency

| Metric | Value |
|--------|-------|
| Cases with overlapping steps | 68.4% (26/38) |
| Steps with overlap | 8.0% |
| Overlapping steps per completed case | 1.57 |

### Top Overlapping Pairs

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|-------------------|---------------|-------|------------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 35.8 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 26.5 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 32.6 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 24.8 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 22.8 |

**Verdict:** Material intra-case concurrency exists. The next step is often requested before the previous one completes. This is physically plausible: while the hbw stores an empty bucket, the next processing station (ov/burn) is already being prepared. The model must use concurrent SimPy processes for these pairs, not a strictly sequential chain.

**Concurrent pairs to model:**
1. `/hbw/store_empty_bucket` || `/ov/burn`
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
3. `/hbw/get_empty_bucket` || `/vgr/pick_up_and_transport`
4. `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`

## 9. Control Logic Summary

| Policy | Decision | Evidence |
|--------|----------|----------|
| **Queue discipline (hbw)** | Priority queue | FIFO rejected (50% agreement); case_age 98.5%; activity_priority 97% |
| **Queue discipline (vgr)** | FIFO | 100% FIFO agreement over 21 decisions |
| **Queue discipline (other)** | Irrelevant (no contention) | 0% contention for dm, hw, mm, ov, pm, sm, wt |
| **Release rule** | Open (bursty) | Two-regime arrivals: bursts of 2.7 cases, gaps of 395s |
| **Intra-case concurrency** | 4 concurrent pairs | 68.4% of cases have overlapping steps |
| **Early exits** | Modelled per variant | 24/38 cases exit mid-process (scrap/abandonment after quality review) |
| **Failure handling** | Retry-on-same-resource with delay | 9 failures observed; per modelling context, model as retries |

## 10. Assumptions and Decisions

1. **Two processing lines:** Variants are split between line 1 (mm_1, ov_1, wt_1, sm_1) and line 2 (mm_2, ov_2, wt_2, sm_2, dm_2). This is inferred from resource assignment patterns.
2. **Early exits after human_review:** Cases that exit after `/hw/human_review` are modelled as scrap/rejection at the quality gate.
3. **WF_103 and WF_109 have 100% early exit:** These variants never reach `/hbw/store` in the observed data. Their routing is inferred from the longest partial sequences.
4. **`/hbw/store_empty_bucket` is optional:** Present in most variants but absent in some cases. Modelled as a conditional step (50% presence in some variants).
5. **Failures lead to retry:** Per modelling context, failures are modelled as retry-on-same-resource with a delay, not as immediate case termination.
6. **No initial WIP:** Window starts with 0 cases in progress.
7. **Bursty arrivals:** Modelled as a two-regime process (burst size + gap IAT), not as a simple Poisson process.
8. **Priority order for hbw:** Derived from observed overtaking patterns: store > get_empty_bucket > store_empty_bucket > unload.
