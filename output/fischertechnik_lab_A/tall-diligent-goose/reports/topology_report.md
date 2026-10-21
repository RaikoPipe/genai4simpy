# Topology Report — Fischertechnik Lab A

## 1. Dataset Overview

| Property | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` |
| Rows | 576 (192 activity instances × 3 lifecycle transitions) |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Process model variants | 9 |
| Observation window | 2021-07-06 15:08:27 → 15:61:51 (~53 min, 3183 s) |
| Success rate | 184/192 (95.8%); 8 failures (HTTP 418/401) |

---

## 2. Censoring Analysis

| Category | Count | Cases |
|---|---|---|
| **Complete** (first → terminal) | 3 | WF_101_30, WF_102_31, WF_1106_21 |
| **Right-censored** (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| **Incomplete interior** (stop mid-process) | 12 | All remaining cases |
| **Excluded from estimation** | 4 | WF_104_21, WF_108_18, WF_109_16, WF_1107_17 |

**Key finding**: Only 3/18 cases reach the canonical terminal activity (`/hbw/store`). The remaining 12 cases end inside the window without `/hbw/store`. Per user context, the warehouse-return sequence (`/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`) is canonical for every variant; absence is attributed to **window truncation**, not real early exits. This assumption is recorded in spec `assumptions`.

---

## 3. Resources

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Role | Activities served |
|---|---|---|---|
| `hbw_1` | hbw | High-bay warehouse (return) | /hbw/get_empty_bucket, /hbw/store |
| `hbw_2` | hbw | High-bay warehouse (release) | /hbw/unload, /hbw/store_empty_bucket |
| `vgr_1` | vgr | Goods conveyor (main) | /vgr/pick_up_and_transport (post-release) |
| `vgr_2` | vgr | Goods conveyor (first transport) | /vgr/pick_up_and_transport (first from hbw_2) |
| `ov_1` | ov | Laser cutter (line 1) | /ov/burn, /ov/temper |
| `ov_2` | ov | Laser cutter (line 2) | /ov/burn |
| `mm_1` | mm | Milling machine (line 1) | /mm/mill, /mm/deburr |
| `mm_2` | mm | Milling machine (line 2) | /mm/mill, /mm/deburr, /mm/drill, /mm/transport_from_to |
| `sm_1` | sm | Sorting machine (line 1) | /sm/sort, /sm/transport |
| `sm_2` | sm | Sorting machine (line 2) | /sm/sort, /sm/transport |
| `wt_1` | wt | Water table (line 1) | /wt/pick_up_and_transport |
| `wt_2` | wt | Water table (line 2) | /wt/pick_up_and_transport |
| `pm_1` | pm | Punch machine | /pm/punch_recesses, /pm/punch_gill, /pm/punch_ribbing |
| `dm_2` | dm | Drill machine | /dm/lower, /dm/cylindrical_drill |
| `hw_1` | hw | Human workstation | /hw/human_review |

**Line structure**: Resources are organized into two parallel lines:
- **Line 1**: ov_1, mm_1, sm_1, wt_1
- **Line 2**: ov_2, mm_2, sm_2, wt_2
- **Shared**: hbw_1, hbw_2, vgr_1, vgr_2, pm_1, dm_2, hw_1

**VGR role assignment**: vgr_2 performs the first transport (from hbw_2), vgr_1 performs all subsequent transports. Exceptions exist for cross-line variants (WF_104, WF_108) where vgr_2 may perform intermediate transports.

---

## 4. Variant Routing

9 variants, each with probability 1/9 (uniform mix). All variants follow the pattern:
1. **Release**: `/hbw/unload` (hbw_2) → `/vgr/pick_up_and_transport` (vgr_2) → `/hbw/store_empty_bucket` (hbw_2)
2. **Processing**: Variant-specific machining sequence (line 1, line 2, or cross-line)
3. **Review**: `/hw/human_review` (hw_1)
4. **Return**: `/hbw/get_empty_bucket` (hbw_1) → `/vgr/pick_up_and_transport` (vgr_1) → `/hbw/store` (hbw_1)

### 4.1 Variant Summary

| Variant | Steps | Line | Key activities |
|---|---|---|---|
| WF_101 | 15 | Line 1 | burn, temper, mill, deburr, sort |
| WF_102 | 13 | Line 2 | wt_transport, drill, sm_transport, lower |
| WF_103 | 16 | Line 1 | burn, temper, wt_transport, mill, deburr, punch_recesses |
| WF_104 | 18 | Cross-line | burn(L2), mill(L2), sort(L2) → deburr(L1), transport(L1), punch_gill(L1) |
| WF_105 | 13 | Line 1 | burn, wt_transport, deburr, sort |
| WF_108 | 15 | Line 2 | burn(L2), wt_transport(L2), drill(L2), deburr(L2), sort(L2) |
| WF_109 | 16 | Line 1 | burn, temper, wt_transport, mill, deburr, punch_ribbing |
| WF_1106 | 14 | Line 2 | burn(L2), wt_transport(L2), get_empty_bucket, transport_from_to, sm_transport, cylindrical_drill |
| WF_1107 | 15 | Line 1 | burn, wt_transport, drill, sm_transport, punch_ribbing |

### 4.2 Detailed Routing Tables

#### WF_101 (Line 1 — 15 steps)
| # | Activity | Resource | Concurrent? |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | **Yes** (with #3) |
| 5 | /ov/burn | ov_1 | — |
| 6 | /ov/temper | ov_1 | — |
| 7 | /mm/mill | mm_1 | — |
| 8 | /mm/deburr | mm_1 | — |
| 9 | /sm/sort | sm_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | **Yes** (with #12) |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

#### WF_102 (Line 2 — 13 steps)
| # | Activity | Resource | Concurrent? |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /wt/pick_up_and_transport | wt_2 | — |
| 4 | /mm/drill | mm_2 | — |
| 5 | /sm/transport | sm_2 | — |
| 6 | /dm/lower | dm_2 | — |
| 7 | /hbw/store_empty_bucket | hbw_2 | — |
| 8 | /vgr/pick_up_and_transport | vgr_1 | **Yes** (with #7) |
| 9 | /hw/human_review | hw_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hbw/get_empty_bucket | hbw_1 | **Yes** (with #10) |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/store | hbw_1 | — |

#### WF_103 (Line 1 — 16 steps)
| # | Activity | Resource | Concurrent? |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | **Yes** (with #3) |
| 5 | /ov/burn | ov_1 | — |
| 6 | /ov/temper | ov_1 | — |
| 7 | /wt/pick_up_and_transport | wt_1 | — |
| 8 | /mm/mill | mm_1 | — |
| 9 | /mm/deburr | mm_1 | — |
| 10 | /sm/transport | sm_1 | — |
| 11 | /pm/punch_recesses | pm_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hw/human_review | hw_1 | — |
| 14 | /hbw/get_empty_bucket | hbw_1 | — |
| 15 | /vgr/pick_up_and_transport | vgr_1 | — |
| 16 | /hbw/store | hbw_1 | — |

#### WF_104 (Cross-line — 18 steps)
| # | Activity | Resource | Concurrent? |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /ov/burn | ov_2 | **Yes** (with #3) |
| 5 | /wt/pick_up_and_transport | wt_2 | — |
| 6 | /mm/mill | mm_2 | — |
| 7 | /sm/sort | sm_2 | — |
| 8 | /vgr/pick_up_and_transport | vgr_2 | — |
| 9 | /vgr/pick_up_and_transport | vgr_1 | — |
| 10 | /wt/pick_up_and_transport | wt_1 | — |
| 11 | /mm/deburr | mm_1 | — |
| 12 | /sm/transport | sm_1 | — |
| 13 | /pm/punch_gill | pm_1 | — |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hw/human_review | hw_1 | — |
| 16 | /hbw/get_empty_bucket | hbw_1 | — |
| 17 | /vgr/pick_up_and_transport | vgr_1 | — |
| 18 | /hbw/store | hbw_1 | — |

**Note**: WF_104 is the only cross-line variant. Stage 1 uses line 2 resources (ov_2, wt_2, mm_2, sm_2), then transfers to line 1 (wt_1, mm_1, sm_1, pm_1) for stage 2.

#### WF_105 (Line 1 — 13 steps)
| # | Activity | Resource | Concurrent? |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | **Yes** (with #3) |
| 5 | /ov/burn | ov_1 | — |
| 6 | /wt/pick_up_and_transport | wt_1 | — |
| 7 | /mm/deburr | mm_1 | — |
| 8 | /sm/sort | sm_1 | — |
| 9 | /vgr/pick_up_and_transport | vgr_1 | — |
| 10 | /hw/human_review | hw_1 | — |
| 11 | /hbw/get_empty_bucket | hbw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/store | hbw_1 | — |

#### WF_108 (Line 2 — 15 steps)
| # | Activity | Resource | Concurrent? |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /ov/burn | ov_2 | **Yes** (with #3) |
| 5 | /wt/pick_up_and_transport | wt_2 | — |
| 6 | /mm/drill | mm_2 | — |
| 7 | /mm/deburr | mm_2 | — |
| 8 | /sm/sort | sm_2 | — |
| 9 | /vgr/pick_up_and_transport | vgr_2 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | **Yes** (with #12) |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

#### WF_109 (Line 1 — 16 steps)
| # | Activity | Resource | Concurrent? |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | **Yes** (with #3) |
| 5 | /ov/burn | ov_1 | — |
| 6 | /ov/temper | ov_1 | — |
| 7 | /wt/pick_up_and_transport | wt_1 | — |
| 8 | /mm/mill | mm_1 | — |
| 9 | /mm/deburr | mm_1 | — |
| 10 | /sm/transport | sm_1 | — |
| 11 | /pm/punch_ribbing | pm_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hw/human_review | hw_1 | — |
| 14 | /hbw/get_empty_bucket | hbw_1 | — |
| 15 | /vgr/pick_up_and_transport | vgr_1 | — |
| 16 | /hbw/store | hbw_1 | — |

#### WF_1106 (Line 2 — 14 steps)
| # | Activity | Resource | Concurrent? |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /ov/burn | ov_2 | — |
| 4 | /wt/pick_up_and_transport | wt_2 | — |
| 5 | /hbw/get_empty_bucket | hbw_1 | — |
| 6 | /mm/transport_from_to | mm_2 | — |
| 7 | /sm/transport | sm_2 | — |
| 8 | /dm/cylindrical_drill | dm_2 | — |
| 9 | /vgr/pick_up_and_transport | vgr_1 | — |
| 10 | /hw/human_review | hw_1 | — |
| 11 | /vgr/pick_up_and_transport | vgr_1 | — |
| 12 | /hbw/get_empty_bucket | hbw_1 | **Yes** (with #11) |
| 13 | /vgr/pick_up_and_transport | vgr_1 | — |
| 14 | /hbw/store | hbw_1 | — |

**Note**: WF_1106 is unique — it does NOT use `/hbw/store_empty_bucket` after release. Instead it goes directly to `/ov/burn` and uses `/hbw/get_empty_bucket` mid-process (step 5).

#### WF_1107 (Line 1 — 15 steps)
| # | Activity | Resource | Concurrent? |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | **Yes** (with #3) |
| 5 | /ov/burn | ov_1 | — |
| 6 | /wt/pick_up_and_transport | wt_1 | — |
| 7 | /mm/drill | mm_1 | — |
| 8 | /sm/transport | sm_1 | — |
| 9 | /pm/punch_ribbing | pm_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | **Yes** (with #12) |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

---

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource class | Rule | Evidence |
|---|---|---|
| **hbw** | **Activity priority** (not FIFO) | FIFO agreement: 55.9% vs activity_priority: 97.1% (34 decisions) |
| **vgr** | FIFO | FIFO agreement: 100% (10 decisions) |
| All others | FIFO (default) | No contention observed |

**HBW priority order** (highest → lowest):
1. `/hbw/store` — returning completed workpieces
2. `/hbw/store_empty_bucket` — storing empty buckets after release
3. `/hbw/get_empty_bucket` — fetching empty buckets for return
4. `/hbw/unload` — releasing new workpieces

This means store operations (completions) are prioritized over new releases, preventing the warehouse from being blocked by incoming work.

### 5.2 Waiting Time Decomposition

| Resource class | Mean wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 289.0 | 19.1% | 18.1% | **62.8%** |
| vgr | 26.4 | **51.6%** | 0.0% | 48.4% |
| mm | 6.2 | 0.0% | 0.0% | 100% |
| ov | 6.2 | 0.0% | 0.0% | 100% |
| wt | 5.5 | 0.0% | 0.0% | 100% |
| sm | 2.7 | 0.0% | 0.0% | 100% |
| hw | 3.9 | 0.0% | 0.0% | 100% |
| dm | 4.1 | 0.0% | 0.0% | 100% |
| pm | 3.2 | 0.0% | 0.0% | 100% |

**Key findings**:
- **hbw**: 63% of waiting is "extraneous" — the resource is idle while cases wait. This is caused by hand-off/transport delays (VGR transport time between machines and warehouse).
- **vgr**: 52% contention — VGRs are the main bottleneck, with cases queuing for transport.
- All other resources: 100% extraneous — waiting is due to transport/hand-off delays, not resource contention.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 17 |
| Max WIP | 12 |
| Time-averaged WIP | 6.88 |
| Release pattern | 6 bursts, mean burst size 2.8 |
| Burst IAT | 1.6 s (within burst) |
| Gap IAT | 453.0 s (between bursts) |
| Completion-triggered | 0% (no lift over chance) |

Releases come in bursts (8, 1, 2, 2, 3, 1 cases per burst) separated by long gaps (mean 453 s). This is NOT completion-triggered release. Model as bursty Poisson or deterministic burst pattern.

### 5.4 Intra-Case Concurrency

50% of cases exhibit overlapping steps. Top overlapping pairs:

| Previous | Next | Count | Mean overlap (s) |
|---|---|---|---|
| /hbw/store_empty_bucket | /ov/burn | 4 | 39.8 |
| /hbw/store_empty_bucket | /vgr/pick_up_and_transport | 3 | 35.8 |
| /vgr/pick_up_and_transport | /hbw/get_empty_bucket | 2 | 30.5 |
| /hbw/get_empty_bucket | /vgr/pick_up_and_transport | 1 | 28.2 |
| /hbw/get_empty_bucket | /mm/transport_from_to | 1 | 34.4 |
| /hbw/store_empty_bucket | /wt/pick_up_and_transport | 1 | 31.3 |

**Modelled concurrent pairs** (in spec):
1. `/hbw/store_empty_bucket` || `/ov/burn` — burn starts while bucket is still being stored
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport` — VGR picks up workpiece while bucket is stored
3. `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket` — empty bucket request starts while VGR is transporting

These overlaps are physically plausible: the system requests the next resource before the current one fully releases, reducing idle time.

---

## 6. Failure Handling

8 failures observed (HTTP 418: precondition failed, HTTP 401: auth error). Per context, these are **retryable**: the operation retries and eventually succeeds, and the workpiece continues through the process. No cases are scrapped due to failures.

---

## 7. Spec Deviations from Evidence

| Deviation | Evidence | Spec decision | Justification |
|---|---|---|---|
| Early exits: 0% in spec | 12/18 cases stop mid-process | No early exits modelled | User context: warehouse-return sequence is canonical; absence = window truncation |
| Variant probabilities: 1/9 each | Only 3 complete cases (biased mix) | Uniform 1/9 | 2 cases per variant observed; uniform assumed |
| WF_104 cross-line routing | Observed in data | Cross-line (L2→L1) | User context: intentional two-stage design |
| WF_1107_17 excluded | Not right-censored by tool | Excluded from estimation | User context: listed as incomplete case |

---

## 8. Modelling Assumptions

1. All variants end with canonical warehouse-return sequence; absence is window truncation.
2. WF_104 uses cross-line routing (stage 1 on line 2, stage 2 on line 1).
3. VGR role assignment: vgr_2 for first transport, vgr_1 for subsequent transports.
4. Sorting machine ejection position is stochastic (uniform over {1,2,3}).
5. 8 failure events (HTTP 418/401) are retryable; workpiece continues.
6. 4 incomplete cases excluded from routing inference only.
7. Uniform variant mix (1/9 each) assumed.
8. HBW uses activity-based priority queue (not FIFO).
9. Intra-case concurrency for 3 overlapping step pairs.

---

## 9. Summary

The Fischertechnik Lab A system comprises 15 resources across 9 classes, organized into two parallel processing lines (line 1 and line 2) with shared warehouse and transport resources. Nine product variants follow distinct routing patterns through the lines, all sharing a common release pattern (hbw_2 → vgr_2 → hbw_2) and return pattern (hbw_1 → vgr_1 → hbw_1).

The main bottleneck is the VGR transport system (52% contention), while HBW waiting is dominated by transport/hand-off delays (63% extraneous). Queue discipline at HBW follows activity-based priority (not FIFO), prioritizing store operations over new releases. Releases arrive in bursts rather than continuously. Intra-case concurrency is material (50% of cases), with downstream steps starting before upstream steps complete.
