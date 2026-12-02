# Topology Report — Fischertechnik Lab B

## 1. Dataset Overview

| Attribute | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` |
| Rows | 1,383 (lifecycle layout: scheduled → start → complete) |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Observation window | 2021-06-30 15:24:34 → 17:03:18 UTC (~99 min) |
| Success rate | 98.05% (452/461) |

## 2. Censoring Analysis

| Metric | Value |
|---|---|
| Complete cases (end at `/hbw/store`) | 14 / 38 (36.8%) |
| Right-censored (cut by window end) | 0 |
| Left-censored (started before window) | 0 |
| Incomplete interior (early exits) | 24 |
| Initial WIP at window start | 0 |

**Inferred lifecycle:**
- **First activity:** `/hbw/unload`
- **Terminal activity:** `/hbw/store`

**Key finding:** 24 cases end inside the observation window without reaching `/hbw/store`. These are NOT window truncation — they are genuine early exits (scrap/abandonment). The most common early exit point is `/hw/human_review` (quality gate rejection). Routing and variant-mix estimates use complete cases only.

## 3. Resources

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Role |
|---|---|---|
| `hbw_1` | hbw | Horizontal belt workstation (store, get_empty_bucket) |
| `hbw_2` | hbw | Horizontal belt workstation (unload, store_empty_bucket) |
| `vgr_1` | vgr | Vertical gripper robot (transport) |
| `vgr_2` | vgr | Vertical gripper robot (transport) |
| `ov_1` | ov | Oven (burn, temper) |
| `ov_2` | ov | Oven (burn) |
| `mm_1` | mm | Milling machine (mill, deburr, transport_from_to) |
| `mm_2` | mm | Milling machine (mill, drill) |
| `sm_1` | sm | Sorting/transport machine (sort, transport) |
| `sm_2` | sm | Sorting/transport machine (sort, transport) |
| `wt_1` | wt | Water treatment (pick_up_and_transport) |
| `wt_2` | wt | Water treatment (pick_up_and_transport) |
| `pm_1` | pm | Punching machine (punch_gill, punch_recesses, punch_ribbing) |
| `dm_1` | dm | Drilling machine (not observed in data) |
| `dm_2` | dm | Drilling machine (lower, cylindrical_drill) |
| `hw_1` | hw | Human workstation (human_review) |

**Resource usage pattern:**
- `hbw_2` handles initial processing (unload, store_empty_bucket)
- `hbw_1` handles final processing (get_empty_bucket, store)
- `vgr_2` handles initial transport; `vgr_1` handles later transport
- `_1` suffix machines tend to handle later-stage activities; `_2` suffix machines handle earlier-stage activities

## 4. Product Variants and Routing

9 variants discovered. Variant mix from complete cases:

| Variant | Share (all) | Share (complete) | Steps | Early Exit Prob. | Primary Early Exit Point |
|---|---|---|---|---|---|
| WF_101 | 15.8% | 14.3% | 16 | 66.7% | /hw/human_review (75%), /vgr/pick_up_and_transport (25%) |
| WF_102 | 13.2% | 14.3% | 13 | 60.0% | /hw/human_review, /vgr (failure), /hbw/unload (failure) |
| WF_103 | 13.2% | — | 13 | 100% | /hw/human_review (80%), /ov/burn (20%) |
| WF_104 | 13.2% | 14.3% | 19 | 60.0% | /hw/human_review, /ov/burn, /hbw/unload (failure) |
| WF_105 | 10.5% | 14.3% | 14 | 50.0% | /sm/sort (100%) |
| WF_108 | 7.9% | 14.3% | 15 | 33.3% | /hw/human_review (100%) |
| WF_109 | 10.5% | — | 13 | 100% | /hw/human_review (100%) |
| WF_1106 | 10.5% | 14.3% | 14 | 50.0% | /hw/human_review (50%), /dm/cylindrical_drill (50%) |
| WF_1107 | 5.3% | 14.3% | 15 | 0.0% | — |

**Common routing pattern:**
All variants follow a similar macro-structure:
1. **Input:** `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket`
2. **Processing:** Variant-specific sequence through `ov`, `mm`, `sm`, `pm`, `dm`, `wt`
3. **Quality gate:** `/hw/human_review`
4. **Output:** `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**Variant-specific processing differences:**
- WF_101: burn → temper → mill → deburr → sort (longest complete path)
- WF_102: burn → drill → transport → lower (uses _2 machines)
- WF_103: burn → temper → mill → deburr → transport → punch_recesses (no complete cases)
- WF_104: burn → mill → sort → deburr → transport → punch_gill (longest path, 19 steps)
- WF_105: burn → deburr → sort (shorter path, early exit at sort)
- WF_108: burn → drill → deburr → sort (uses _2 machines)
- WF_109: burn → temper → mill → deburr → transport → punch_ribbing (no complete cases)
- WF_1106: burn → mill → transport → cylindrical_drill
- WF_1107: burn → transport → transport → punch_ribbing/recesses

## 5. Queue Disciplines

| Resource Class | Decision Points | Best Rule | Agreement | FIFO Rejected? |
|---|---|---|---|---|
| **hbw** | 66 | case_age / activity_priority | 98.5% | **Yes** (50%) |
| **vgr** | 21 | FIFO | 100% | No |

**hbw priority order (learned):**
1. `/hbw/store` (highest priority — finishing cases)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest priority — new cases)

**Interpretation:** The hbw resources prioritize completing cases over starting new ones. This is a case-age / activity-priority discipline where finishing activities (`/hbw/store`) jump ahead of starting activities (`/hbw/unload`).

**Waiting time decomposition at hbw:**
- Contention (resource busy): 27.5%
- Prioritization (overtaking): 28.3%
- Extraneous (resource idle): 44.2%

The 28.3% prioritization share confirms non-FIFO behavior at hbw.

## 6. Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| WIP at release (mean) | 5.0 |
| Release pattern | Two-regime: bursts + gaps |
| Burst size (mean) | 2.7 |
| Burst IAT (mean) | 2.4 s |
| Gap IAT (mean) | 394.7 s |
| Completion-triggered (within 30s) | 23.7% (lift: 1.39) |

**Interpretation:** New cases arrive in bursts (mean 2.7 cases per burst, spaced ~2.4s apart), separated by long gaps (~395s). There is a modest lift in releases following completions (23.7% within 30s vs 17% chance), suggesting some completion-triggered behavior, but the primary pattern is bursty open release.

## 7. Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlapping steps | 68.4% |
| Steps with overlap | 8.0% |
| Overlapping steps per completed case | 1.57 |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 s |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 s |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 s |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 s |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 s |

**Interpretation:** The next step is often scheduled before the previous step completes. This is physically plausible: the system requests the next resource while the current machine is still working (pipelining). The most common pattern is `/hbw/store_empty_bucket` overlapping with downstream activities — the bucket is being stored while the next processing step is already being prepared.

**Modelled concurrent pairs:**
1. `/hbw/store_empty_bucket` → `/ov/burn`
2. `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport`
3. `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport`
4. `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket`
5. `/hbw/store_empty_bucket` → `/wt/pick_up_and_transport`

## 8. Control Logic Summary

| Policy | Decision | Evidence |
|---|---|---|
| **Queue discipline (hbw)** | Priority (case_age) | 98.5% agreement vs 50% FIFO |
| **Queue discipline (all others)** | FIFO | No contention/prioritization detected |
| **Release control** | Open (bursty) | Two-regime burst/gap pattern, no WIP cap |
| **Intra-case concurrency** | 5 concurrent pairs | 68.4% of cases have overlapping steps |
| **Early exits** | Modelled per variant | 24/38 cases exit before `/hbw/store` |

## 9. Key Modelling Decisions

1. **Priority queue at hbw:** Implemented as `simpy.PriorityResource` with activity-based priority order.
2. **Bursty arrivals:** Modelled as open release with burst/gap inter-arrival process.
3. **Early exits:** Each variant has an early exit probability and exit point distribution. Cases that fail quality review at `/hw/human_review` are the most common exit.
4. **Concurrency:** Next steps are scheduled (enabled) before previous steps complete. Modelled by setting `concurrent_with_previous: true` on specific step transitions.
5. **No initial WIP:** All 38 cases start from `/hbw/unload`; no cases were in progress at window start.
6. **WF_103 and WF_109:** No complete cases observed; routing inferred from longest partial sequence. These variants always exit early (100% early exit probability).
