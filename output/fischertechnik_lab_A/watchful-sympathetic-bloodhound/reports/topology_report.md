# Topology Report — Fischertechnik Lab A

## 1 Observation Window

| Parameter | Value |
|---|---|
| Start (t₀) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3183.2 s (~53 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |
| Cases observed | 18 |
| Complete cases | 3 (WF_101_30, WF_102_32, WF_1106_21) |
| Right-censored | 3 (WF_104_21, WF_108_18, WF_109_16) |
| Incomplete interior | 12 (truncated by short window) |
| Initial WIP | 0 |

**Censoring note:** Only 3/18 cases reach `/hbw/store` within the 53-min window. The remaining 12 cases end inside the window without the terminal activity. Per context specification, these are attributed to the short observation window (truncation), not real process abandonments. The 3 right-censored cases overlap the window end. All 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference.

---

## 2 Resources

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Role |
|---|---|---|
| `hbw_1` | hbw | Warehouse 1 (return/store end-of-process) |
| `hbw_2` | hbw | Warehouse 2 (initial unload/store_empty_bucket) |
| `vgr_1` | vgr | VGR 1 (subsequent transports after first) |
| `vgr_2` | vgr | VGR 2 (first transport from hbw_2) |
| `ov_1` | ov | Oven 1 (burn, temper — line 1) |
| `ov_2` | ov | Oven 2 (burn — line 2) |
| `mm_1` | mm | Mill/Deburr 1 (line 1) |
| `mm_2` | mm | Mill/Deburr/Drill 2 (line 2) |
| `sm_1` | sm | Sorting/Transport 1 (line 1) |
| `sm_2` | sm | Sorting/Transport 2 (line 2) |
| `pm_1` | pm | Punching Machine 1 (line 1) |
| `wt_1` | wt | Water Treatment 1 (line 1) |
| `wt_2` | wt | Water Treatment 2 (line 2) |
| `dm_2` | dm | Drill Machine 2 (line 2) |
| `hw_1` | hw | Human Workstation 1 (review) |

**VGR role assignment:** `vgr_2` performs the first transport (from hbw_2), `vgr_1` performs all subsequent transports. Exceptions exist for cross-line routing (WF_104, WF_108) where `vgr_2` may be used for intermediate line-2 transports.

---

## 3 Variant Routings

9 variants, each with uniform probability 1/9. All variants follow the canonical end-of-process sequence: `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store` at `hbw_1`.

### 3.1 Line 1 Variants (WF_101, WF_103, WF_105, WF_109, WF_1107)

| Variant | Steps | Key Activities (line 1) |
|---|---|---|
| **WF_101** | 15 | unload → vgr → store_empty_bucket → vgr → burn → temper → mill → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store |
| **WF_103** | 16 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm_transport → punch_recesses → vgr → human_review → get_empty_bucket → vgr → store |
| **WF_105** | 13 | unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → get_empty_bucket → vgr → store |
| **WF_109** | 16 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm_transport → punch_ribbing → vgr → human_review → get_empty_bucket → vgr → store |
| **WF_1107** | 15 | unload → vgr → store_empty_bucket → vgr → burn → wt → drill → sm_transport → punch_ribbing → vgr → human_review → vgr → get_empty_bucket → vgr → store |

### 3.2 Line 2 Variants (WF_102, WF_1106)

| Variant | Steps | Key Activities (line 2) |
|---|---|---|
| **WF_102** | 13 | unload → vgr → wt → drill → sm_transport → lower → store_empty_bucket → vgr → human_review → vgr → get_empty_bucket → vgr → store |
| **WF_1106** | 14 | unload → vgr → burn → wt → get_empty_bucket → mm_transport → sm_transport → cylindrical_drill → vgr → human_review → vgr → get_empty_bucket → vgr → store |

### 3.3 Cross-Line Variant (WF_104)

| Variant | Steps | Routing |
|---|---|---|
| **WF_104** | 18 | **Stage 1 (line 2):** unload → vgr → store_empty_bucket → burn(ov_2) → wt(wt_2) → mill(mm_2) → sort(sm_2) → vgr(vgr_2) | **Stage 2 (line 1):** vgr(vgr_1) → wt(wt_1) → deburr(mm_1) → sm_transport(sm_1) → punch_gill(pm_1) → vgr → human_review → get_empty_bucket → vgr → store |

### 3.4 Line 2 Variant with Cross-Line Transport (WF_108)

| Variant | Steps | Routing |
|---|---|---|
| **WF_108** | 15 | unload → vgr → store_empty_bucket → burn(ov_2) → wt(wt_2) → drill(mm_2) → deburr(mm_2) → sort(sm_2) → vgr(vgr_2) → vgr(vgr_1) → human_review → vgr → get_empty_bucket → vgr → store |

---

## 4 Control Logic

### 4.1 Queue Discipline

| Resource Class | Discipline | Evidence |
|---|---|---|
| **hbw** | **Activity Priority** | FIFO agreement: 55.9% (rejected). Best rule: activity_priority at 97.1% over 34 decisions. Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| **vgr** | **FIFO** | FIFO agreement: 100% over 10 decisions. No overtaking observed. |
| All others | FIFO (default) | No contention observed (0 decision points with multiple waiting steps) |

### 4.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 289.0 | 19.1% | 18.1% | 62.8% |
| vgr | 26.4 | 51.6% | 0.0% | 48.4% |
| All others | ≤ 6.8 | 0.0% | 0.0% | 100% |

**Key finding:** 63% of HBW waiting occurs while the resource is idle (extraneous), indicating hand-off/transport delays rather than resource contention. VGR shows 52% contention (true queueing) and 48% extraneous. All other resources show 100% extraneous waiting — delays are caused by upstream transport/hand-off, not resource busy-ness.

### 4.3 Release Control

| Parameter | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 17 |
| Max WIP | 12 |
| Time-averaged WIP | 6.88 |
| Burst regime | 6 bursts, mean size 2.83 |
| Burst IAT | 1.59 s (mean) |
| Gap IAT | 452.95 s (mean) |
| Completion-triggered | 0% (no lift over chance) |

Releases come in bursts (mean 2.83 cases per burst) separated by long gaps (mean 453 s). No evidence of completion-triggered release or WIP cap control.

### 4.4 Intra-Case Concurrency

50% of cases show overlapping steps (mean 0.72 overlapping steps per case). Top concurrent pairs:

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 39.8 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 2 | 30.5 |

**Modelling:** These pairs are modelled as concurrent (`concurrent_with_previous: true`) in the spec. The next step is requested before the previous one releases its resource.

---

## 5 Failure Handling

8 failure events observed (7× response code 418, 1× response code 401). Per context specification, these are modelled as **retryable**: the operation retries and eventually succeeds, and the workpiece continues through the process. No cases are scrapped or abandoned due to failures.

---

## 6 Spec Deviations from Raw Evidence

All deviations below are justified by the context specification:

| Deviation | Evidence | Justification |
|---|---|---|
| No early exits modelled | 12/18 cases end without `/hbw/store` | Context: "end-of-process warehouse-return sequence is canonical; absence is time-window truncation" |
| Uniform variant probabilities (1/9) | Observed mix biased by truncation | Context: 9 variants, uniform distribution |
| WF_104 starts with `/hbw/unload` | Observed data starts at `/vgr/pick_up_and_transport` | Context: all variants start with unload; first step truncated |
| Canonical end sequence added to all variants | Many variants missing final steps in data | Context: warehouse-return sequence is canonical for every variant |
| WF_1107_17 excluded from routing | Not flagged as right-censored by tool | Context: explicitly listed as incomplete case to exclude |

---

## 7 Summary of Modelling Decisions

1. **9 variants**, uniform probability (1/9 each), all ending with canonical warehouse-return sequence.
2. **15 resources** across 9 classes, all capacity 1.
3. **HBW priority queue**: activity-based priority (`/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`).
4. **VGR FIFO queue**: consistent with 100% FIFO agreement.
5. **3 concurrent step pairs**: store_empty_bucket→burn, store_empty_bucket→vgr, vgr→get_empty_bucket.
6. **Bursty open release**: 6 bursts, mean size 2.83, gap IAT ~453 s.
7. **Retryable failures**: 8 failure events modelled as retries, not scrap.
8. **No early exits**: all mid-process terminations attributed to window truncation.
9. **Cross-line routing**: WF_104 uses both line 2 and line 1 resources (two-stage design).
