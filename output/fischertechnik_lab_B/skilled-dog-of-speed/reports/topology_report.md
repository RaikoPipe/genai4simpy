# Topology Report — Fischertechnik Lab B

## 1. Observation Window

| Attribute | Value |
|---|---|
| Start (t0) | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5 943.71 s (~99 min) |
| End | 2021-06-30T17:04:17.726000+00:00 |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |

## 2. Resource Topology

15 concrete resources across 9 resource classes. Each resource has capacity 1.
Resources with suffix `_1` belong to shop floor 1; `_2` to shop floor 2.

| Resource | Class | Capacity | Shop Floor | Role |
|---|---|---|---|---|
| `hbw_1` | hbw | 1 | 1 | High Bay Warehouse (storage) |
| `hbw_2` | hbw | 1 | 2 | High Bay Warehouse (storage) |
| `vgr_1` | vgr | 1 | 1 | Vertical Gantry Robot (transport) |
| `vgr_2` | vgr | 1 | 2 | Vertical Gantry Robot (transport) |
| `wt_1` | wt | 1 | 1 | Water Table (transport) |
| `wt_2` | wt | 1 | 2 | Water Table (transport) |
| `mm_1` | mm | 1 | 1 | Milling Machine |
| `mm_2` | mm | 1 | 2 | Milling Machine |
| `ov_1` | ov | 1 | 1 | Oven (burn/temper) |
| `ov_2` | ov | 1 | 2 | Oven (burn/temper) |
| `sm_1` | sm | 1 | 1 | Sorting Machine |
| `sm_2` | sm | 1 | 2 | Sorting Machine |
| `pm_1` | pm | 1 | 1 | Punching Machine |
| `dm_2` | dm | 1 | 2 | Drilling Machine |
| `hw_1` | hw | 1 | 1 | Human Workstation (review) |

**Key observations:**
- Shop floor 2 has the initial processing resources (hbw_2, vgr_2, ov_2, wt_2, mm_2, sm_2, dm_2).
- Shop floor 1 has the finishing resources (hbw_1, vgr_1, mm_1, sm_1, pm_1, wt_1, ov_1, hw_1).
- Cases typically start on floor 2 and transition to floor 1 for finishing.
- Only one human workstation (`hw_1`) and one punching machine (`pm_1`) exist.

## 3. Censoring Summary

| Metric | Value |
|---|---|
| Total cases | 38 |
| Complete cases | 14 |
| Right-censored (cut by window end) | 0 |
| Left-censored (started before window) | 0 |
| Incomplete interior (early exits) | 24 |
| Initial WIP at window start | 0 |

**Interpretation:** No cases are truncated by the observation window edges. The 24 incomplete cases are genuine early exits (scrap, abandonment, or quality rejection) occurring well inside the window. Routing and variant-mix estimates are based on the 14 complete cases only.

## 4. Variant Routing

9 product variants were observed. All variants start with `/hbw/unload` and (when complete) end with `/hbw/store`.

### 4.1 Variant Mix (from complete cases)

| Variant | Share (all cases) | Share (complete) | Completed / Total | Early Exit Prob. |
|---|---|---|---|---|
| WF_101 | 15.8% | 14.3% | 2/6 | 66.7% |
| WF_102 | 13.2% | 14.3% | 2/5 | 60.0% |
| WF_103 | 13.2% | — | 0/5 | 100% |
| WF_104 | 13.2% | 14.3% | 2/5 | 60.0% |
| WF_105 | 10.5% | 14.3% | 2/4 | 50.0% |
| WF_108 | 7.9% | 14.3% | 2/3 | 33.3% |
| WF_109 | 10.5% | — | 0/4 | 100% |
| WF_1106 | 10.5% | 14.3% | 2/4 | 50.0% |
| WF_1107 | 5.3% | 14.3% | 2/2 | 0% |

### 4.2 Main Sequences (Complete Cases)

**WF_101** (16 steps) — Milling + Deburr + Sort path:
`unload → vgr → store_empty_bucket → vgr || burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket || vgr → vgr → store`

**WF_102** (13 steps) — Drill + Lower path:
`unload → vgr → burn → wt → drill → transport → lower → vgr → human_review → vgr → get_empty_bucket || vgr → store`

**WF_103** (13 steps, no complete cases) — Punch Recesses path:
`unload → vgr → store_empty_bucket → vgr || burn → temper → wt → mill → deburr → transport → punch_recesses → vgr → human_review`

**WF_104** (19 steps) — Mill + Sort + Punch Gill path:
`unload → vgr → store_empty_bucket → burn || wt → mill → sort → vgr → vgr → wt → deburr → transport → punch_gill → vgr → human_review → vgr → get_empty_bucket || vgr → store`

**WF_105** (14 steps) — Deburr + Sort path:
`unload → vgr → store_empty_bucket → vgr || burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket || vgr → store`

**WF_108** (15 steps) — Drill + Deburr + Sort path:
`unload → vgr → store_empty_bucket → burn || wt → drill → deburr → sort → vgr → vgr → human_review → get_empty_bucket || vgr → vgr → store`

**WF_109** (13 steps, no complete cases) — Punch Ribbing path:
`unload → vgr → store_empty_bucket → vgr || burn → temper → wt → mill → deburr → transport → punch_ribbing → vgr → human_review`

**WF_1106** (14 steps) — Mill + Cylindrical Drill path:
`unload → vgr → store_empty_bucket → burn || wt → mill → transport → cylindrical_drill → vgr → human_review → get_empty_bucket || vgr → vgr → store`

**WF_1107** (15 steps) — Transport + Punch Ribbing path:
`unload → vgr → store_empty_bucket → vgr || burn → wt → transport_from_to → transport → punch_ribbing → vgr → human_review → get_empty_bucket || vgr → vgr → store`

### 4.3 Early Exit Points

| Variant | Early Exit After | Probability |
|---|---|---|
| WF_101 | `/hw/human_review` (step 12) | 75% |
| WF_101 | `/vgr/pick_up_and_transport` (step 15) | 25% |
| WF_102 | `/hbw/unload` (step 0, failure) | 33% |
| WF_102 | `/hw/human_review` (step 8) | 33% |
| WF_102 | `/vgr/pick_up_and_transport` (step 10, failure) | 33% |
| WF_103 | `/ov/burn` (step 5) | 20% |
| WF_103 | `/hw/human_review` (step 13) | 80% |
| WF_104 | `/hbw/unload` (step 0, failure) | 33% |
| WF_104 | `/ov/burn` (step 4) | 33% |
| WF_104 | `/hw/human_review` (step 14) | 33% |
| WF_105 | `/sm/sort` (step 8) | 100% |
| WF_108 | `/hw/human_review` (step 10) | 100% |
| WF_109 | `/hw/human_review` (step 13) | 100% |
| WF_1106 | `/dm/cylindrical_drill` (step 8) | 50% |
| WF_1106 | `/hw/human_review` (step 10) | 50% |

**Pattern:** Early exits predominantly occur after `/hw/human_review` (quality gate rejection) or at process start due to failures. This is consistent with a quality inspection gate that rejects defective workpieces.

### 4.4 Conditional Routing

Several variants have alternative sequences observed:
- **WF_102:** One case includes `/hbw/store_empty_bucket` after the first vgr transport (50% of cases).
- **WF_104:** One case omits `/hbw/store_empty_bucket` after the first vgr transport (50% of cases).
- **WF_105:** Minor variation in vgr transport count before `/hbw/get_empty_bucket`.
- **WF_1106:** One case uses `/mm/transport_from_to` instead of `/mm/mill` (50% of cases).
- **WF_1107:** One case uses `/mm/mill` + `/pm/punch_recesses` instead of `/mm/transport_from_to` + `/pm/punch_ribbing` (50% of cases).

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Best Rule | FIFO Agreement | FIFO Rejected? | Priority Order |
|---|---|---|---|---|
| **hbw** | case_age (98.5%) | 50% | **Yes** | `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload` |
| **vgr** | FIFO (100%) | 100% | No | — |
| Other classes | — | — | Insufficient data | — |

**Evidence:** `test_dispatching_rules` found 87 decision points. The hbw resource class shows strong non-FIFO behavior: `case_age` (oldest case first) achieves 98.5% agreement vs 50% for FIFO. The learned activity priority order is `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`. The vgr resource class is fully FIFO-consistent (100% over 21 decisions).

**Modeling decision:** Use `simpy.PriorityResource` for hbw with the learned priority order. Use standard FIFO resources for all other classes.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 144.8 | 27.5% | 28.3% | 44.2% |
| vgr | 23.0 | 49.5% | 0% | 50.5% |
| mm | 4.9 | 0% | 0% | 100% |
| ov | 5.0 | 0% | 0% | 100% |
| wt | 4.7 | 0% | 0% | 100% |
| sm | 2.3 | 0% | 0% | 100% |
| hw | 2.9 | 0% | 0% | 100% |
| dm | 2.3 | 0% | 0% | 100% |
| pm | 1.9 | 0% | 0% | 100% |

**Key findings:**
- **hbw** is the main bottleneck: mean wait 144.8s, with 28% of waiting caused by later-enabled steps overtaking (non-FIFO queue discipline).
- **vgr** has moderate contention (49.5%) but is FIFO-consistent.
- All other resources show 100% extraneous waiting (resource idle while case waits), indicating delays are caused by hand-off/transport/release control, not resource contention.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 38 |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| Mean WIP at release | 5.0 (std: 2.3) |
| Release pattern | Two-regime: bursts of ~2.7 cases (IAT ~2.4s) separated by gaps (~395s) |
| Completion-triggered share (within 30s) | 23.7% (lift: 1.39 over chance) |

**Interpretation:** Releases come in bursts (14 bursts observed, mean size 2.7) with long gaps between bursts (mean 395s). There is a modest lift in releases following completions (23.7% within 30s vs 17% chance), but this is not strong enough to conclude completion-triggered release. Model as an open arrival stream with burst/gap structure.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 68.4% |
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

**Interpretation:** The next step is often requested before the previous step releases its resource. This is physically plausible: while the hbw is still storing a bucket, the system already requests the next processing station (oven, robot, water table). Model these as concurrent processes (request next resource before releasing current one).

**Concurrent pairs to model:**
1. `/hbw/store_empty_bucket` || `/ov/burn`
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
3. `/hbw/get_empty_bucket` || `/vgr/pick_up_and_transport`
4. `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`
5. `/hbw/store_empty_bucket` || `/wt/pick_up_and_transport`

## 6. Initial State

| Attribute | Value |
|---|---|
| WIP at window start | 0 |
| Cases in progress | None |
| Excluded cases | None |

The system starts empty at the observation window start. No cases were in progress.

## 7. Summary of Modelling Decisions

1. **Priority queue for hbw:** Non-FIFO behavior confirmed (50% FIFO agreement). Using activity priority order: `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`.
2. **FIFO for all other resources:** vgr confirmed FIFO (100%). Other resources have insufficient contention to determine queue discipline; FIFO is the default assumption.
3. **Open bursty release:** Releases come in bursts of ~2.7 cases with ~395s gaps. Not completion-triggered.
4. **Intra-case concurrency:** 5 concurrent pairs identified from overlap analysis. These steps are modelled as overlapping processes.
5. **Early exits:** Modelled as probabilistic exits at specific activities (predominantly after `/hw/human_review`).
6. **No initial WIP:** System starts empty.
7. **Two shop floors:** Floor 2 handles initial processing; Floor 1 handles finishing. Cases transition between floors via vgr transport.
