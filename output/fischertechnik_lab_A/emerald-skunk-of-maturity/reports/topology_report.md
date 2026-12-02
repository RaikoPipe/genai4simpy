# Topology Report — Fischertechnik Lab A

## 1. Observation Window

| Parameter | Value |
|-----------|-------|
| Window start (t₀) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3183.2 s (~53 min) |
| Total events | 576 (192 scheduled + 192 start + 192 complete) |
| Total cases | 18 |
| Total variants | 9 |

## 2. Censoring Analysis

| Category | Count | Cases |
|----------|-------|-------|
| **Complete** (full lifecycle incl. /hbw/store) | 3 | WF_101_30, WF_102_31, WF_1106_22 |
| **Right-censored** (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| **Incomplete interior** (stopped mid-process) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| **Initial WIP** | 0 | — |

**Interpretation:** Only 3/18 cases reached the canonical terminal activity `/hbw/store`. The 12 "incomplete interior" cases fall into two categories:
- **Real early exits (rejection at human review):** WF_101_31, WF_102_32, WF_105_22 — these cases completed `/hw/human_review` with success but never proceeded to the warehouse return sequence. These represent genuine workpiece rejection.
- **Window-truncated cases:** All other incomplete cases reached `/hbw/get_empty_bucket` or beyond but were cut before `/hbw/store`. These are NOT early exits — they are right-censored by the observation window.

**Excluded from routing estimation:** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (4 cases with minimal activity due to window truncation).

## 3. Resources

| Resource | Resource Class | Capacity | Role |
|----------|---------------|----------|------|
| hbw_1 | hbw | 1 | Warehouse 1 (return zone) |
| hbw_2 | hbw | 1 | Warehouse 2 (loading zone) |
| vgr_1 | vgr | 1 | VGR robot 1 (secondary transport) |
| vgr_2 | vgr | 1 | VGR robot 2 (primary transport) |
| ov_1 | ov | 1 | Oven 1 (burn/temper) |
| ov_2 | ov | 1 | Oven 2 (burn) |
| mm_1 | mm | 1 | Milling machine 1 |
| mm_2 | mm | 1 | Milling machine 2 |
| sm_1 | sm | 1 | Sorting machine 1 |
| sm_2 | sm | 1 | Sorting machine 2 |
| pm_1 | pm | 1 | Punching machine 1 |
| dm_1 | dm | 1 | Drilling machine (line 1) |
| dm_2 | dm | 1 | Drilling machine 2 |
| wt_1 | wt | 1 | Work transport 1 |
| wt_2 | wt | 1 | Work transport 2 |
| hw_1 | hw | 1 | Human workstation |

**Resource classes:** 9 distinct classes (hbw, vgr, ov, mm, sm, pm, dm, wt, hw).

**VGR role assignment:** vgr_2 performs the first transport from hbw_2; vgr_1 performs all subsequent transports (with documented exceptions for cross-line routing in WF_104).

## 4. Process Variants and Routing

### 4.1 Variant Mix

All 9 variants observed with approximately uniform distribution (1/9 each):

| Variant | Probability | Cases Observed | Completed | Early Exit Prob. |
|---------|-------------|----------------|-----------|-----------------|
| WF_101 | 0.1111 | 2 | 1 | 0.5 (after /hw/human_review) |
| WF_102 | 0.1111 | 2 | 1 | 0.5 (after /hw/human_review) |
| WF_103 | 0.1111 | 2 | 0* | 0.0 |
| WF_104 | 0.1111 | 2 | 0* | 0.0 |
| WF_105 | 0.1111 | 2 | 0* | 0.5 (after /hw/human_review) |
| WF_108 | 0.1111 | 2 | 0* | 0.0 |
| WF_109 | 0.1111 | 2 | 0* | 0.0 |
| WF_1106 | 0.1111 | 2 | 1 | 0.0 |
| WF_1107 | 0.1111 | 2 | 0* | 0.0 |

*No complete cases observed (window truncation), but routing inferred from partial traces.

### 4.2 Routing Sequences

#### WF_101 (15 steps — Line 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport → ov_1/burn → ov_1/temper → mm_1/mill → mm_1/deburr → sm_1/sort → vgr_1/transport → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_102 (13 steps — Line 2)
```
hbw_2/unload → vgr_2/transport → wt_2/transport → mm_2/drill → sm_2/transport → dm_2/lower → hbw_2/store_empty_bucket → vgr_1/transport → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_103 (17 steps — Line 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport → ov_1/burn → ov_1/temper → wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/transport → pm_1/punch_recesses → vgr_1/transport → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_104 (18 steps — Cross-line: Line 2 → Line 1)
```
vgr_2/transport → hbw_2/store_empty_bucket → ov_2/burn → wt_2/transport → mm_2/mill → sm_2/sort → vgr_2/transport → vgr_1/transport → wt_1/transport → mm_1/deburr → sm_1/transport → pm_1/punch_gill → vgr_1/transport → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
**Note:** Intentional two-stage design. First stage on line 2 resources, second stage on line 1 resources. Starts with vgr_2 transport (no hbw_2/unload).

#### WF_105 (14 steps — Line 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport → ov_1/burn → wt_1/transport → mm_1/deburr → sm_1/sort → vgr_1/transport → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_108 (15 steps — Line 2)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → ov_2/burn → wt_2/transport → mm_2/drill → mm_2/deburr → sm_2/sort → vgr_2/transport → vgr_1/transport → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_109 (17 steps — Line 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport → ov_1/burn → ov_1/temper → wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/transport → pm_1/punch_ribbing → vgr_1/transport → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_1106 (14 steps — Line 2)
```
hbw_2/unload → vgr_2/transport → ov_2/burn → wt_2/transport → hbw_1/get_empty_bucket → mm_2/transport_from_to → sm_2/transport → dm_2/cylindrical_drill → vgr_1/transport → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_1107 (15 steps — Line 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport → ov_1/burn → wt_1/transport → mm_1/drill → sm_1/transport → pm_1/punch_ribbing → vgr_1/transport → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

### 4.3 Common Structural Patterns

All variants share:
1. **Start:** `/hbw/unload` at hbw_2 (except WF_104 which starts with vgr_2 transport)
2. **First transport:** vgr_2 always performs the first transport
3. **Mid-process:** Variant-specific machining sequence (burn, temper, mill, deburr, drill, punch, sort)
4. **Quality gate:** `/hw/human_review` at hw_1 (shared resource)
5. **End:** Warehouse return sequence (`/hbw/get_empty_bucket` → vgr_1 transport → `/hbw/store` at hbw_1)

### 4.4 Early Exits

| Variant | Early Exit Probability | Exit Point | Interpretation |
|---------|----------------------|------------|----------------|
| WF_101 | 0.5 | After /hw/human_review (step 11) | Workpiece rejected at human review |
| WF_102 | 0.5 | After /hw/human_review (step 9) | Workpiece rejected at human review |
| WF_105 | 0.5 | After /hw/human_review (step 10) | Workpiece rejected at human review |
| All others | 0.0 | — | No early exits observed |

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Best Rule | Agreement | FIFO Rejected? | Priority Order |
|---------------|-----------|-----------|----------------|----------------|
| **hbw** | activity_priority | 97.1% | **Yes** (55.9% FIFO) | /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload |
| **vgr** | FIFO | 100% | No | — |
| All others | — | — | Insufficient data | — |

**Key finding:** HBW resources use activity-based priority queuing. Store operations (completing cases) are prioritized over unload operations (starting cases). This is consistent with a system that prioritizes finishing work over starting new work.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | P90 Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|--------------|------------|----------------|------------|
| hbw | 289.0 | 923.6 | 0% | 0% | **100%** |
| vgr | 26.4 | 78.7 | 0% | 0% | **100%** |
| mm | 6.2 | 8.9 | 0% | 0% | **100%** |
| ov | 6.2 | 9.5 | 0% | 0% | **100%** |
| wt | 5.5 | 6.8 | 0% | 0% | **100%** |
| hw | 3.9 | 7.5 | 0% | 0% | **100%** |
| sm | 2.7 | 3.0 | 0% | 0% | **100%** |
| dm | 4.1 | 5.4 | 0% | 0% | **100%** |
| pm | 3.2 | 4.7 | 0% | 0% | **100%** |

**Key finding:** 100% of waiting time across ALL resource classes is "extraneous" — the resource is idle while the case waits. This means:
- No resource contention (resources are never busy when cases wait)
- No prioritization effects (no overtaking in queue)
- All delays are due to hand-off/transport/release control mechanisms
- The system is transport/release-bound, not processing-bound

### 5.3 Release Control

| Parameter | Value |
|-----------|-------|
| Verdict | **Open (bursty releases)** |
| Max WIP | 12 |
| Time-averaged WIP | 6.91 |
| Release pattern | Two-regime (bursts + gaps) |
| Burst size (mean) | 2.571 |
| Burst IAT (mean) | 1.589 s |
| Gap IAT (mean) | 377.458 s |
| Completion-triggered | No (0% within 5s/30s of completion) |

**Key finding:** Releases come in bursts of 1-8 cases (mean 2.57), separated by long gaps (mean 377 s). This is NOT completion-triggered release. Model as a bursty arrival process.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|--------|-------|
| Cases with overlapping steps | 0% |
| Steps with overlap | 0% |
| Top overlapping pairs | None |

**Key finding:** No intra-case concurrency detected. All steps within a case are strictly sequential.

## 6. Failure Events

| Response Code | Count | Affected Cases |
|--------------|-------|----------------|
| 418 | 7 | WF_103_29, WF_103_30, WF_104_20, WF_105_22, WF_109_15, WF_1106_21 |
| 401 | 1 | WF_108_18 |

**Interpretation:** All 8 failure events are retryable. The failed operation is retried and eventually succeeds; the workpiece continues through the process. These are NOT early exits.

## 7. Key Modeling Decisions

1. **Terminal activity:** `/hbw/store` (warehouse return sequence) marks case completion for all variants.
2. **Early exits:** Only rejections at `/hw/human_review` are modeled as early exits (WF_101, WF_102, WF_105 each have 50% rejection rate).
3. **WF_104 cross-line routing:** Intentional two-stage design (line 2 → line 1). Starts with vgr_2 transport, not hbw_2/unload.
4. **VGR role assignment:** vgr_2 for first transport, vgr_1 for all subsequent transports.
5. **HBW priority queue:** Activity-based priority (store > store_empty_bucket > get_empty_bucket > unload).
6. **Bursty arrivals:** Model as gap process (mean 377 s) with burst sizes (mean 2.57, IAT 1.59 s).
7. **No concurrency:** Sequential step chains for all variants.
8. **Retryable failures:** Operations retry on failure; workpiece continues.

## 8. Open Questions

1. **WF_102 routing variation:** WF_102_31 follows the canonical line-2 routing, but WF_102_32 shows `/hbw/store_empty_bucket` → `/ov/burn` before the line-2 machining sequence. Is this a routing variant or data anomaly?
2. **WF_1106 routing variation:** WF_1106_21 includes `/hbw/store_empty_bucket` after the first transport, but WF_1106_22 does not. Is this a routing variant?
3. **Early exit mechanism:** The 50% early exit rate at `/hw/human_review` for WF_101, WF_102, WF_105 is based on only 2 cases per variant. Is this a stable rejection rate or sampling noise?
4. **Sorting ejection position:** Context file specifies stochastic uniform over {1,2,3}. How does this map to the simulation model?
5. **Burst arrival process:** The gap IAT (377 s) is much longer than the observation window (3183 s). Is the burst pattern stable over longer observation periods?
