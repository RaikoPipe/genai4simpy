# Topology Report — Fischertechnik Lab A

## 1. System Overview

| Property | Value |
|---|---|
| Observation window | 2021-07-06 15:08:27 → 16:01:31 UTC (~53 min, 3183 s) |
| Activity instances | 192 |
| Cases | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107) |
| Outcomes | 184 success (95.8%), 8 failure (4.2%) |

## 2. Resources

| Resource | Class | Capacity | Role |
|---|---|---|---|
| hbw_1 | hbw | 1 | High-bay warehouse (return/storage) |
| hbw_2 | hbw | 1 | High-bay warehouse (source/unload) |
| vgr_1 | vgr | 1 | Vertical goods conveyor (subsequent transports) |
| vgr_2 | vgr | 1 | Vertical goods conveyor (first transport from hbw_2) |
| ov_1 | ov | 1 | Laser cutter (line 1) |
| ov_2 | ov | 1 | Laser cutter (line 2) |
| mm_1 | mm | 1 | Milling machine (line 1) |
| mm_2 | mm | 1 | Milling machine (line 2) |
| sm_1 | sm | 1 | Sorting machine (line 1) |
| sm_2 | sm | 1 | Sorting machine (line 2) |
| wt_1 | wt | 1 | Water tank (line 1) |
| wt_2 | wt | 1 | Water tank (line 2) |
| pm_1 | pm | 1 | Punch machine |
| dm_2 | dm | 1 | Drill machine |
| hw_1 | hw | 1 | Human workstation |

**Resource classes:** 9 classes (hbw, vgr, ov, mm, sm, wt, pm, dm, hw). All capacity 1.

**VGR role assignment:** vgr_2 performs the first transport from hbw_2; vgr_1 performs all subsequent transports. This is enforced by the system design.

## 3. Variant Routing

### 3.1 Complete Cases (3 of 18)

Only WF_101, WF_102, and WF_1106 have complete cases (ending at /hbw/store). These anchor the routing for their variants.

### 3.2 Variant Routing Table

| Variant | Cases | Complete | Steps | Line | Key Activities | Early Exit |
|---|---|---|---|---|---|---|
| WF_101 | 2 | 1 | 15 | 1 | burn→temper→mill→deburr→sort→review | 50% at human_review |
| WF_102 | 2 | 1 | 13 | 2 | wt→drill→sm_transport→lower→review | 50% at human_review |
| WF_103 | 2 | 0 | 16 | 1 | burn→temper→wt→mill→deburr→punch_recesses→review | 0% (truncation) |
| WF_104 | 1 | 0 | 17 | 2→1 | burn(ov_2)→wt→mill→sort→cross-line→deburr→punch_gill→review | 0% (truncation) |
| WF_105 | 2 | 0 | 13 | 1 | burn→wt→deburr→sort→review | 0% (truncation) |
| WF_108 | 1 | 0 | 15 | 2 | burn(ov_2)→wt→drill→deburr→sort→review | 0% (truncation) |
| WF_109 | 1 | 0 | 16 | 1 | burn→temper→wt→mill→deburr→punch_ribbing→review | 0% (truncation) |
| WF_1106 | 2 | 1 | 14 | 2 | burn(ov_2)→wt→transport_from_to→cylindrical_drill→review | 0% (truncation) |
| WF_1107 | 2 | 0 | 15 | 1 | burn→wt→drill→sm_transport→punch_ribbing→review | 0% (truncation) |

### 3.3 Common Routing Pattern

All variants follow a common structure:
1. **Start:** /hbw/unload at hbw_2 (except WF_104 which starts mid-process)
2. **First transport:** /vgr/pick_up_and_transport by vgr_2
3. **Bucket handling:** /hbw/store_empty_bucket at hbw_2 (most variants)
4. **Processing:** Variant-specific sequence of machining operations (burn, temper, mill, deburr, sort, drill, punch, etc.)
5. **Review:** /hw/human_review at hw_1
6. **Return:** /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store at hbw_1

### 3.4 Cross-Line Routing (WF_104)

WF_104 is the only variant with intentional two-stage cross-line routing:
- Stage 1 (line 2): burn at ov_2, wt at wt_2, mill at mm_2, sort at sm_2
- Stage 2 (line 1): deburr at mm_1, transport at sm_1, punch_gill at pm_1, review at hw_1

### 3.5 Early Exits

- **WF_101:** 50% probability of early exit after step 12 (/hw/human_review) — rejection at human workstation
- **WF_102:** 50% probability of early exit after step 10 (/hw/human_review) — rejection at human workstation
- **Other variants:** No early exits modeled (observed mid-process stops attributed to window truncation)

## 4. Censoring Analysis

| Category | Count | Cases |
|---|---|---|
| Complete | 3 | WF_101_31, WF_102_32, WF_1106_22 |
| Right-censored (window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior | 12 | All remaining cases |

**Excluded from routing inference:** WF_104_21, WF_108_18, WF_109_16 (right-censored by window end).

**Note:** 12 cases end inside the window without the terminal activity. Per user guidance, these are treated as window truncation rather than real early exits. Their partial sequences are retained for duration estimation.

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---|---|---|
| hbw | **Activity Priority** | FIFO agreement: 55.9% (rejected). Best rule: activity_priority at 97.1% over 34 decisions |
| vgr | FIFO | FIFO agreement: 100% over 10 decisions |
| All others | FIFO (default) | No contention observed (100% extraneous waiting) |

**HBW Priority Order:** /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload

The hbw resources serve multiple activity types. Store operations (returning completed work) take highest priority, followed by empty bucket operations, then new unloads.

### 5.2 Release Control

- **Verdict:** Open (bursty releases)
- **Burst pattern:** 6 bursts observed, mean burst size 2.83
- **Gap IAT:** ~453 s between bursts
- **Burst IAT:** ~1.6 s between arrivals within a burst
- **Max WIP:** 12 cases
- **Time-averaged WIP:** 6.88
- **Completion-triggered:** No (0% of releases within 30s of completion)

### 5.3 Intra-Case Concurrency

50% of cases exhibit overlapping steps. Top concurrent pairs:

| Previous Activity | Next Activity | Overlap Count | Mean Overlap |
|---|---|---|---|
| /hbw/store_empty_bucket | /ov/burn | 4 | 39.8 s |
| /hbw/store_empty_bucket | /vgr/pick_up_and_transport | 3 | 35.8 s |
| /vgr/pick_up_and_transport | /hbw/get_empty_bucket | 2 | 30.5 s |

**Modelled concurrent pairs:**
- /hbw/store_empty_bucket || /ov/burn
- /hbw/store_empty_bucket || /vgr/pick_up_and_transport

These reflect the system requesting the next resource before the previous one releases (pipelining).

### 5.4 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 289.0 | 19.1% | 18.1% | 62.8% |
| vgr | 26.4 | 51.6% | 0.0% | 48.4% |
| mm | 6.2 | 0.0% | 0.0% | 100.0% |
| ov | 6.2 | 0.0% | 0.0% | 100.0% |
| wt | 5.5 | 0.0% | 0.0% | 100.0% |
| hw | 3.9 | 0.0% | 0.0% | 100.0% |

**Key findings:**
- hbw: 63% of waiting is extraneous (resource idle while case waits) — delay is from hand-off/transport, not resource contention
- vgr: 52% contention (true queueing), 48% extraneous
- All processing machines (mm, ov, wt, hw, sm, pm, dm): 100% extraneous — waiting is purely transport/hand-off delay

## 6. Failure Handling

8 failure events observed (HTTP 418: precondition failed, HTTP 401: auth error). Per user guidance, these are modeled as **retryable**: the operation retries and eventually succeeds, and the workpiece continues its route.

## 7. Stochastic Elements

| Element | Distribution | Source |
|---|---|---|
| Sorting ejection position | Uniform({1, 2, 3}) | User specification |
| Variant mix | Uniform(9 variants, p=0.1111 each) | Observed equal distribution |
| Early exit (WF_101, WF_102) | Bernoulli(0.5) after human_review | Complete case evidence |
| Arrival pattern | Bursty (gap ~453s, burst size ~2.83, burst IAT ~1.6s) | detect_release_control |

## 8. Deviations from Evidence

The following spec decisions deviate from raw tool evidence:

| Deviation | Evidence | Spec Decision | Justification |
|---|---|---|---|
| WF_103-WF_1107 early exits | Tool reports 100% mid-process stops | early_exit_probability = 0 | Per user guidance: missing return sequence = window truncation, not real abandonment. Canonical ending added to all variants. |
| WF_104 start activity | Tool: starts at /vgr/pick_up_and_transport | Kept as-is | WF_104 is a special cross-line variant that may start mid-process |
| Variant probabilities | Tool: 0.1333 for 6-variant, 0.0667 for 3-variant | Uniform 0.1111 for all 9 | All 9 variants equally represented in the data (2 cases each except WF_104, WF_108, WF_109 with 1-2) |

## 9. Open Questions

1. **Early exit probability for WF_101/WF_102:** 50% rejection rate at human_review is based on only 2 cases per variant. Is this representative of the true rejection rate?
2. **WF_104 routing:** Only 1 observed case (incomplete). The cross-line routing is assumed intentional per user guidance but cannot be fully validated.
3. **Burst arrival pattern:** Only 6 bursts observed in 53 minutes. The gap distribution (mean 453s) has high variance (CV=1.2). More data needed for reliable arrival modeling.
4. **Failure retry behavior:** 8 failures observed but retry timing is not captured in the event log. The assumption that failures are immediately retried and succeed needs validation.
