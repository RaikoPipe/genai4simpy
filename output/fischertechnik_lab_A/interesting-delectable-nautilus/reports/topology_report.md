# Topology Report — Fischertechnik Lab A

## 1. Observation Window

| Property | Value |
|---|---|
| Start (t₀) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3183.2 s (~53 min) |
| End | 2021-07-06T16:01:31.117000+00:00 |
| Activity instances | 192 (3 lifecycle rows each) |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Success rate | 184/192 = 95.8% (8 failures, codes 418/401) |

## 2. Resource Topology

| Resource | Class | Capacity | Role |
|---|---|---|---|
| hbw_1 | hbw | 1 | High-bay warehouse (finished goods / empty buckets) |
| hbw_2 | hbw | 1 | High-bay warehouse (raw material / initial unload) |
| vgr_1 | vgr | 1 | Automated guided vehicle (internal transports) |
| vgr_2 | vgr | 1 | Automated guided vehicle (first transport from hbw_2) |
| ov_1 | ov | 1 | Oven (line 1: burn, temper) |
| ov_2 | ov | 1 | Oven (line 2: burn) |
| mm_1 | mm | 1 | Milling machine (line 1: mill, deburr, transport) |
| mm_2 | mm | 1 | Milling machine (line 2: drill, transport) |
| sm_1 | sm | 1 | Sorting machine (line 1: sort, transport) |
| sm_2 | sm | 1 | Sorting machine (line 2: sort, transport) |
| wt_1 | wt | 1 | Washing station (line 1) |
| wt_2 | wt | 1 | Washing station (line 2) |
| dm_1 | dm | 1 | Drilling machine (line 1: lower) |
| dm_2 | dm | 1 | Drilling machine (line 2: cylindrical drill, lower) |
| pm_1 | pm | 1 | Punching machine (line 1: punch recesses, gill, ribbing) |
| hw_1 | hw | 1 | Human workstation (quality review) |

**Resource classes:** 9 (hbw, vgr, ov, mm, sm, wt, dm, pm, hw)

**VGR role assignment:** vgr_2 performs the first transport from hbw_2; vgr_1 performs all subsequent internal transports. This is enforced by the documented role-based assignment.

## 3. Variant Routings

All variants follow the canonical pattern:
1. **Entry:** `/hbw/unload` from hbw_2 (except WF_104 which starts mid-process)
2. **First transport:** vgr_2 to processing area
3. **Processing:** variant-specific sequence of machine operations
4. **Quality review:** `/hw/human_review` at hw_1
5. **Warehouse return:** `/hbw/get_empty_bucket` → vgr transport → `/hbw/store` at hbw_1

### Variant Summary

| Variant | Probability | Steps | Line | Key Processing Activities |
|---|---|---|---|---|
| WF_101 | 1/9 | 15 | 1 | burn → temper → mill → deburr → sort |
| WF_102 | 1/9 | 13 | 2 | wash → drill → transport → lower |
| WF_103 | 1/9 | 16 | 1 | burn → temper → wash → mill → deburr → punch_recesses |
| WF_104 | 1/9 | 17 | 2→1 | burn → wash → mill → sort → [cross to line 1] → wash → deburr → transport → punch_gill |
| WF_105 | 1/9 | 13 | 1 | burn → wash → deburr → sort |
| WF_108 | 1/9 | 15 | 2→1 | burn → wash → drill → deburr → sort → [cross to line 1] |
| WF_109 | 1/9 | 16 | 1 | burn → temper → wash → mill → deburr → punch_ribbing |
| WF_1106 | 1/9 | 14 | 2 | burn → wash → get_bucket → transport → sm → cyl_drill |
| WF_1107 | 1/9 | 15 | 1 | burn → wash → drill → transport → punch_ribbing |

### Cross-Line Routing

- **WF_104:** Two-stage design — first stage on line 2 (ov_2, wt_2, mm_2, sm_2), second stage on line 1 (wt_1, mm_1, sm_1, pm_1). Intentional design.
- **WF_108:** Crosses from line 2 to line 1 after sort.

### Warehouse-Return Sequence (Canonical)

Every variant ends with:
```
/hbw/get_empty_bucket (hbw_1) → /vgr/pick_up_and_transport (vgr_1) → /hbw/store (hbw_1)
```
Absence of this sequence in observed data is attributed to time-window truncation (cases cut by observation window end), not optionality.

## 4. Censoring Analysis

| Category | Count | Cases |
|---|---|---|
| Complete (full lifecycle) | 3 | WF_101_30, WF_102_31, WF_1106_21 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| **Excluded from routing** | **4** | WF_104_21, WF_108_18, WF_109_16, WF_1107_17 |

**Modelling decision:** Per context file, the 12 incomplete interior cases are truncated by the observation window (missing warehouse-return sequence), not genuine early exits. All variants are modelled as completing the full routing including warehouse return.

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---|---|---|
| **hbw** | **Activity Priority** | FIFO agreement: 30.2% (rejected). Best rule: activity_priority at 83.7% over 43 decisions. Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| vgr | FIFO | 52.6% agreement over 19 decisions. Not rejected. |
| mm | FIFO | 100% over 2 decisions. |
| sm | FIFO | 100% over 1 decision. |
| wt | FIFO | 100% over 1 decision. |

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 289.0 | 18.1% | 17.6% | **64.3%** |
| vgr | 26.4 | **45.6%** | 0.0% | 54.4% |
| mm | 6.2 | 0.0% | 0.0% | 100% |
| ov | 6.2 | 0.0% | 0.0% | 100% |
| wt | 5.5 | 0.0% | 0.0% | 100% |
| dm | 4.1 | 0.0% | 0.0% | 100% |
| hw | 3.9 | 0.0% | 0.0% | 100% |
| pm | 3.2 | 0.0% | 0.0% | 100% |
| sm | 2.7 | 0.0% | 0.0% | 100% |

**Key finding:** 64% of hbw waiting is "extraneous" (resource idle while case waits) — delay is caused by hand-off/transport/release control, not resource contention. Only vgr shows material contention (46%).

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 12 |
| Time-averaged WIP | 7.09 |
| Release pattern | Two-regime: bursts (mean IAT 1.6 s, size 2.6) separated by gaps (mean 377 s) |
| Completion-triggered | 0% within 5 s of completion (no evidence) |

Arrivals come in 7 bursts with sizes [8, 1, 1, 2, 2, 3, 1]. Model with a gap process between bursts and burst_size arrivals per burst.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 50% |
| Overlapping steps per case | 0.722 |
| Overlapping steps per completed case | 1.667 |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| /hbw/store_empty_bucket | /ov/burn | 4 | 38.7 |
| /hbw/store_empty_bucket | /vgr/pick_up_and_transport | 3 | 35.1 |
| /vgr/pick_up_and_transport | /hbw/get_empty_bucket | 2 | 26.5 |
| /hbw/get_empty_bucket | /vgr/pick_up_and_transport | 1 | 27.4 |
| /hbw/get_empty_bucket | /mm/transport_from_to | 1 | 31.2 |
| /hbw/store_empty_bucket | /wt/pick_up_and_transport | 1 | 30.1 |

**Modelling decision:** The next step of a case is requested before the previous one releases its resource. Model `/hbw/store_empty_bucket` as concurrent with subsequent `/ov/burn` and `/vgr/pick_up_and_transport` using `concurrent_with_previous: true`.

## 6. Failure Handling

8 failure events observed (response_status_code 418/401). Per context file, these are modelled as **retryable**: the operation retries and eventually succeeds, and the workpiece continues through the process. No scrap or abandonment is modelled.

## 7. Stochastic Elements

| Element | Distribution | Source |
|---|---|---|
| Sorting machine ejection position | Uniform over {1, 2, 3} | Context file |
| Variant mix | Uniform over 9 variants (1/9 each) | 9 variants, 2 cases each |
| Arrival pattern | Bursty: gap process + burst size | detect_release_control |

## 8. Spec Deviations from Raw Evidence

All deviations are justified by the context file:

| Deviation | Evidence | Justification |
|---|---|---|
| No early exits modelled | 12/18 cases end mid-process | Context file: warehouse-return is canonical; absence = window truncation |
| Uniform variant probabilities (1/9) | Tool inferred 0.1333/0.0667 from thin complete-case sample | 9 variants × 2 cases each = uniform design |
| Warehouse-return added to 6 variants | Not observed in incomplete cases | Context file: canonical for all variants |
| WF_104 starts without /hbw/unload | Observed first step is /vgr/pick_up_and_transport | Context file: WF_104 is two-stage design starting mid-process |

## 9. Summary of Spec Sections Written

- **window:** t₀, horizon, terminal_activity=/hbw/store, first_activity=/hbw/unload
- **resources:** 15 concrete resources across 9 classes, all capacity 1
- **variants:** 9 variants, uniform probability, full routings with warehouse-return
- **control_policies:** hbw=priority (activity-based), vgr=fifo, bursty release, intra-case concurrency at store_empty_bucket
- **initial_state:** wip_at_start=0, 4 excluded cases
- **assumptions:** 10 modelling assumptions documented
