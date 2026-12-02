# Topology Report — Fischertechnik Lab A

## 1. Observation Window

| Property | Value |
|---|---|
| Start (t0) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3183.2 s (~53 min) |
| End | 2021-07-06T15:53:11.117000+00:00 |
| Activity instances | 192 (3 lifecycle rows each) |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Process model variants | 9 |
| Success rate | 184/192 = 95.8% |
| Failure count | 8 (4.2%, status 418/401) |

## 2. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| Complete (reached /hbw/store) | 3 | WF_101_31, WF_102_32, WF_1106_21 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior (stopped mid-process) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| Left-censored | 0 | — |

**Modelling decision**: Per authoritative context, the warehouse-return sequence (`hbw_1/get_empty_bucket` → `vgr/pick_up_and_transport` → `hbw_1/store`) is canonical for every variant. Incomplete interior cases are attributed to window truncation, not early exits. All 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference only.

## 3. Resources

15 resources across 9 resource classes. All have capacity 1.

| Resource | Class | Role | Used by Activities |
|---|---|---|---|
| `hbw_1` | hbw | Home Bucket Warehouse (return) | /hbw/get_empty_bucket, /hbw/store |
| `hbw_2` | hbw | Home Bucket Warehouse (source) | /hbw/unload, /hbw/store_empty_bucket |
| `vgr_1` | vgr | Vertical Gantry Robot (line 1) | /vgr/pick_up_and_transport (subsequent) |
| `vgr_2` | vgr | Vertical Gantry Robot (line 2) | /vgr/pick_up_and_transport (first) |
| `ov_1` | ov | Oven (line 1) | /ov/burn, /ov/temper |
| `ov_2` | ov | Oven (line 2) | /ov/burn |
| `mm_1` | mm | Milling Machine (line 1) | /mm/mill, /mm/deburr |
| `mm_2` | mm | Milling Machine (line 2) | /mm/drill, /mm/mill, /mm/deburr, /mm/transport_from_to |
| `sm_1` | sm | Sorting Machine (line 1) | /sm/sort, /sm/transport |
| `sm_2` | sm | Sorting Machine (line 2) | /sm/sort, /sm/transport |
| `wt_1` | wt | Workstation Transport (line 1) | /wt/pick_up_and_transport |
| `wt_2` | wt | Workstation Transport (line 2) | /wt/pick_up_and_transport |
| `pm_1` | pm | Punching Machine (line 1) | /pm/punch_recesses, /pm/punch_ribbing, /pm/punch_gill |
| `dm_2` | dm | Drilling Machine (line 2) | /dm/lower, /dm/cylindrical_drill |
| `hw_1` | hw | Human Workstation | /hw/human_review |

### Resource Classes

| Class | Count | Capacity each | Queue Discipline |
|---|---|---|---|
| hbw | 2 | 1 | **Priority** (activity-based) |
| vgr | 2 | 1 | FIFO |
| ov | 2 | 1 | FIFO (default) |
| mm | 2 | 1 | FIFO (default) |
| sm | 2 | 1 | FIFO (default) |
| wt | 2 | 1 | FIFO (default) |
| pm | 1 | 1 | FIFO (default) |
| dm | 1 | 1 | FIFO (default) |
| hw | 1 | 1 | FIFO (default) |

### Line Assignment

- **Line 1**: hbw_1, vgr_1, ov_1, mm_1, sm_1, wt_1, pm_1, hw_1
- **Line 2**: hbw_2, vgr_2, ov_2, mm_2, sm_2, wt_2, dm_2

## 4. Variant Routing

9 variants, each with equal probability (1/9 ≈ 0.111). All variants share the canonical warehouse-return terminal sequence.

### Variant Summary

| Variant | Probability | Steps | Line | Key Activities |
|---|---|---|---|---|
| WF_101 | 0.1333 | 15 | Line 1 | burn, temper, mill, deburr, sort, review |
| WF_102 | 0.1333 | 13 | Line 2 | wt transport, drill, sm transport, dm lower, review |
| WF_103 | 0.1333 | 16 | Line 1 | burn, temper, wt transport, mill, deburr, sm transport, punch_recesses, review |
| WF_104 | 0.0667 | 18 | Cross-line | burn (line 2), mill (line 2), sort (line 2), deburr (line 1), sm transport (line 1), punch_gill (line 1), review |
| WF_105 | 0.1333 | 13 | Line 1 | burn, wt transport, deburr, sort, review |
| WF_108 | 0.0667 | 15 | Line 2 | burn, wt transport, drill, deburr, sort, review |
| WF_109 | 0.0667 | 16 | Line 1 | burn, temper, wt transport, mill, deburr, sm transport, punch_ribbing, review |
| WF_1106 | 0.1333 | 14 | Line 2 | burn, wt transport, mm transport, sm transport, dm cylindrical_drill, review |
| WF_1107 | 0.1333 | 15 | Line 1 | burn, wt transport, drill, sm transport, punch_ribbing, review |

### Detailed Routing Sequences

#### WF_101 (Line 1 — Full Process)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/vgr/pick_up_and_transport` (vgr_1) **[concurrent with prev]**
5. `/ov/burn` (ov_1)
6. `/ov/temper` (ov_1)
7. `/mm/mill` (mm_1)
8. `/mm/deburr` (mm_1)
9. `/sm/sort` (sm_1)
10. `/vgr/pick_up_and_transport` (vgr_1)
11. `/hw/human_review` (hw_1)
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hbw/get_empty_bucket` (hbw_1)
14. `/vgr/pick_up_and_transport` (vgr_1)
15. `/hbw/store` (hbw_1)

#### WF_102 (Line 2 — Drill & Lower)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/wt/pick_up_and_transport` (wt_2)
4. `/mm/drill` (mm_2)
5. `/sm/transport` (sm_2)
6. `/dm/lower` (dm_2)
7. `/hbw/store_empty_bucket` (hbw_2)
8. `/vgr/pick_up_and_transport` (vgr_1) **[concurrent with prev]**
9. `/hw/human_review` (hw_1)
10. `/vgr/pick_up_and_transport` (vgr_1)
11. `/hbw/get_empty_bucket` (hbw_1)
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hbw/store` (hbw_1)

#### WF_103 (Line 1 — Burn, Temper, Mill, Punch Recesses)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/vgr/pick_up_and_transport` (vgr_1) **[concurrent with prev]**
5. `/ov/burn` (ov_1)
6. `/ov/temper` (ov_1)
7. `/wt/pick_up_and_transport` (wt_1)
8. `/mm/mill` (mm_1)
9. `/mm/deburr` (mm_1)
10. `/sm/transport` (sm_1)
11. `/pm/punch_recesses` (pm_1)
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hw/human_review` (hw_1)
14. `/hbw/get_empty_bucket` (hbw_1)
15. `/vgr/pick_up_and_transport` (vgr_1)
16. `/hbw/store` (hbw_1)

#### WF_104 (Cross-line — Two-Stage Design)
1. `/hbw/unload` (hbw_2) **[added per context: canonical start]**
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/ov/burn` (ov_2) **[concurrent with prev]**
5. `/wt/pick_up_and_transport` (wt_2)
6. `/mm/mill` (mm_2)
7. `/sm/sort` (sm_2)
8. `/vgr/pick_up_and_transport` (vgr_2)
9. `/vgr/pick_up_and_transport` (vgr_1)
10. `/wt/pick_up_and_transport` (wt_1)
11. `/mm/deburr` (mm_1)
12. `/sm/transport` (sm_1)
13. `/pm/punch_gill` (pm_1)
14. `/vgr/pick_up_and_transport` (vgr_1)
15. `/hw/human_review` (hw_1)
16. `/hbw/get_empty_bucket` (hbw_1)
17. `/vgr/pick_up_and_transport` (vgr_1)
18. `/hbw/store` (hbw_1)

#### WF_105 (Line 1 — Burn, Deburr, Sort)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/vgr/pick_up_and_transport` (vgr_1) **[concurrent with prev]**
5. `/ov/burn` (ov_1)
6. `/wt/pick_up_and_transport` (wt_1)
7. `/mm/deburr` (mm_1)
8. `/sm/sort` (sm_1)
9. `/vgr/pick_up_and_transport` (vgr_1)
10. `/hw/human_review` (hw_1)
11. `/hbw/get_empty_bucket` (hbw_1)
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hbw/store` (hbw_1)

#### WF_108 (Line 2 — Burn, Drill, Deburr, Sort)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/ov/burn` (ov_2) **[concurrent with prev]**
5. `/wt/pick_up_and_transport` (wt_2)
6. `/mm/drill` (mm_2)
7. `/mm/deburr` (mm_2)
8. `/sm/sort` (sm_2)
9. `/vgr/pick_up_and_transport` (vgr_2)
10. `/vgr/pick_up_and_transport` (vgr_1)
11. `/hw/human_review` (hw_1)
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hbw/get_empty_bucket` (hbw_1)
14. `/vgr/pick_up_and_transport` (vgr_1)
15. `/hbw/store` (hbw_1)

#### WF_109 (Line 1 — Burn, Temper, Mill, Punch Ribbing)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/vgr/pick_up_and_transport` (vgr_1) **[concurrent with prev]**
5. `/ov/burn` (ov_1)
6. `/ov/temper` (ov_1)
7. `/wt/pick_up_and_transport` (wt_1)
8. `/mm/mill` (mm_1)
9. `/mm/deburr` (mm_1)
10. `/sm/transport` (sm_1)
11. `/pm/punch_ribbing` (pm_1)
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hw/human_review` (hw_1)
14. `/hbw/get_empty_bucket` (hbw_1)
15. `/vgr/pick_up_and_transport` (vgr_1)
16. `/hbw/store` (hbw_1)

#### WF_1106 (Line 2 — Burn, Transport, Cylindrical Drill)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/ov/burn` (ov_2)
4. `/wt/pick_up_and_transport` (wt_2)
5. `/hbw/get_empty_bucket` (hbw_1)
6. `/mm/transport_from_to` (mm_2)
7. `/sm/transport` (sm_2)
8. `/dm/cylindrical_drill` (dm_2)
9. `/vgr/pick_up_and_transport` (vgr_1)
10. `/hw/human_review` (hw_1)
11. `/vgr/pick_up_and_transport` (vgr_1)
12. `/hbw/get_empty_bucket` (hbw_1)
13. `/vgr/pick_up_and_transport` (vgr_1)
14. `/hbw/store` (hbw_1)

#### WF_1107 (Line 1 — Burn, Drill, Punch Ribbing)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/vgr/pick_up_and_transport` (vgr_1) **[concurrent with prev]**
5. `/ov/burn` (ov_1)
6. `/wt/pick_up_and_transport` (wt_1)
7. `/mm/drill` (mm_1)
8. `/sm/transport` (sm_1)
9. `/pm/punch_ribbing` (pm_1)
10. `/vgr/pick_up_and_transport` (vgr_1)
11. `/hw/human_review` (hw_1)
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hbw/get_empty_bucket` (hbw_1)
14. `/vgr/pick_up_and_transport` (vgr_1)
15. `/hbw/store` (hbw_1)

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---|---|---|
| **hbw** | **Activity Priority** | FIFO agreement: 55.9% (rejected). Best rule: activity_priority at 97.1% (34 decisions). Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| **vgr** | **FIFO** | FIFO agreement: 100% (10 decisions). No overtaking observed. |
| All others | FIFO (default) | No contention observed (0% contention share) |

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 289.0 | 19.1% | 18.1% | 62.8% |
| vgr | 26.4 | 51.6% | 0.0% | 48.4% |
| mm | 6.2 | 0.0% | 0.0% | 100% |
| ov | 6.2 | 0.0% | 0.0% | 100% |
| wt | 5.5 | 0.0% | 0.0% | 100% |
| sm | 2.7 | 0.0% | 0.0% | 100% |
| pm | 3.2 | 0.0% | 0.0% | 100% |
| dm | 4.1 | 0.0% | 0.0% | 100% |
| hw | 3.9 | 0.0% | 0.0% | 100% |

**Key finding**: 63% of hbw waiting is extraneous (resource idle while case waits) — delay is caused by hand-off/transport/release control, not resource contention. Only vgr shows material contention (51.6%).

### 5.3 Release Control

| Property | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 18 |
| Max WIP | 12 |
| Time-averaged WIP | 7.1 |
| Burst count | 7 |
| Mean burst size | 2.57 |
| Burst IAT (mean) | 1.59 s |
| Gap IAT (mean) | 377.5 s |
| Completion-triggered | 0% (no lift over chance) |

Releases come in bursts of 1-8 cases (mean 2.57), with long gaps (mean 377.5 s) between bursts. No completion-triggered release pattern detected.

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 4 | 39.8 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 3 | 35.8 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 2 | 30.5 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 1 | 28.2 |
| `/hbw/get_empty_bucket` → `/mm/transport_from_to` | 1 | 34.4 |
| `/hbw/store_empty_bucket` → `/wt/pick_up_and_transport` | 1 | 31.3 |
| `/wt/pick_up_and_transport` → `/hbw/get_empty_bucket` | 1 | 7.6 |

50% of cases show at least one overlapping step pair. The dominant pattern is `/hbw/store_empty_bucket` overlapping with the next processing step (burn or vgr transport), indicating the next step is requested before the previous releases its resource.

**Modelled concurrent pairs**:
- `/hbw/store_empty_bucket` || `/ov/burn`
- `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`

### 5.5 Failure Handling

8 failure events (status 418: 7, status 401: 1) are modelled as **retryable** — the operation retries and eventually succeeds, and the workpiece continues through the process.

## 6. VGR Routing Pattern

Role-based VGR assignment:
- **vgr_2**: Performs the first transport after `hbw_2/unload` (picks up from hbw_2)
- **vgr_1**: Performs all subsequent transports (line 1 operations, return to warehouse)

Exceptions for cross-line variants (WF_104, WF_108): vgr_2 may perform additional transports within line 2 before handoff to vgr_1.

## 7. Topology Diagram

```
[hbw_2] --unload--> [vgr_2] --transport--> [hbw_2] --store_empty_bucket-->
                                                    |
                                                    v
                                            [vgr_1] --transport--> [processing line]
                                                    |
                                                    v
                                            [processing steps: ov, mm, sm, wt, pm, dm]
                                                    |
                                                    v
                                            [hw_1] --human_review-->
                                                    |
                                                    v
                                            [vgr_1] --transport--> [hbw_1] --get_empty_bucket-->
                                                    |
                                                    v
                                            [vgr_1] --transport--> [hbw_1] --store--> [COMPLETE]
```

### Line 1 Resources
- Processing: ov_1, mm_1, sm_1, wt_1, pm_1
- Transport: vgr_1
- Review: hw_1
- Return: hbw_1

### Line 2 Resources
- Processing: ov_2, mm_2, sm_2, wt_2, dm_2
- Transport: vgr_2
- Source: hbw_2

### Cross-Line (WF_104 only)
- Stage 1: Line 2 (ov_2, wt_2, mm_2, sm_2)
- Handoff: vgr_2 → vgr_1
- Stage 2: Line 1 (wt_1, mm_1, sm_1, pm_1)

## 8. Modelling Assumptions

1. Warehouse-return sequence (`hbw_1/get_empty_bucket` → `vgr/pick_up_and_transport` → `hbw_1/store`) is canonical for all variants; absence in data is window truncation.
2. WF_104 uses cross-line routing (two-stage design): first stage on line 2, second stage on line 1.
3. VGR role assignment: vgr_2 performs first transport, vgr_1 performs subsequent transports.
4. Sorting ejection position is stochastic: uniform over {1, 2, 3}.
5. 8 failure events (418/401) are retryable: operations retry and eventually succeed.
6. 4 incomplete cases excluded from routing inference only; retained for service time estimation.
7. Intra-case concurrency modelled for `/hbw/store_empty_bucket` overlapping with subsequent steps.
8. HBW uses activity-based priority queue; VGR uses FIFO.
9. Release pattern: open (bursty) with 7 bursts, mean size 2.57.

## 9. Evidence Sources

| Finding | Tool | Evidence File |
|---|---|---|
| Censoring | `detect_censoring` | evidence/detect_censoring.json |
| Variant routings | `discover_variant_routings` | evidence/discover_variant_routings.json |
| Queue disciplines | `test_dispatching_rules` | evidence/test_dispatching_rules.json |
| Waiting causes | `decompose_waiting_times` | evidence/decompose_waiting_times.json |
| Release control | `detect_release_control` | evidence/detect_release_control.json |
| Concurrency | `detect_intra_case_concurrency` | evidence/detect_intra_case_concurrency.json |
