# Control Policies Specification

## Overview

This document specifies the queue disciplines, release control, intra-case concurrency, and failure handling policies discovered from the event log data.

## Queue Disciplines

### hbw — Priority Queue

**Decision:** Priority queue (NOT FIFO)

**Evidence:**
- FIFO agreement: 50.0% (rejected)
- Best rule: `case_age` (98.5% agreement)
- Equivalent rule: `activity_priority` (97.0% agreement)
- Decision points: 66 (34 with mixed activities)

**Priority order (highest → lowest):**
1. `/hbw/store` — completion activity (highest priority)
2. `/hbw/get_empty_bucket` — prepare for final storage
3. `/hbw/store_empty_bucket` — store empty bucket after unload
4. `/hbw/unload` — new arrivals (lowest priority)

**Dominant overtaking pattern:** `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences). This means storing empty buckets is prioritized over unloading new workpieces.

**Implementation:** Use `simpy.PriorityResource` for hbw resources with the above priority order.

### vgr — FIFO Queue

**Decision:** FIFO queue

**Evidence:**
- FIFO agreement: 100% over 21 decision points
- No overtaking observed

**Implementation:** Standard `simpy.Resource` (FIFO by default).

### Other Resource Classes (dm, hw, mm, ov, pm, sm, wt)

**Decision:** Queue discipline irrelevant (no contention)

**Evidence:**
- 0% contention share for all these resource classes
- 100% extraneous waiting (resource idle when case arrives)
- Delays are caused by hand-off/transport, not resource contention

**Implementation:** Standard `simpy.Resource` (FIFO by default, but never contested).

## Waiting Time Causes

### Overall Decomposition

| Cause | Share | Description |
|-------|-------|-------------|
| Contention | 31.2% | Resource busy with earlier-enabled cases (FIFO queueing) |
| Prioritization | 23.4% | Resource busy with later-enabled cases that overtook (non-FIFO) |
| Extraneous | 45.4% | Resource idle while case waited (hand-off, transport, release control) |

### Key Findings

- **hbw:** 29% of waiting is due to prioritization (overtaking). This is the main bottleneck with mean wait 144.8s.
- **vgr:** 55.6% contention, 0% prioritization. Moderate queueing delays.
- **All other resources:** 100% extraneous waiting. Delays are transport/hand-off delays, not resource contention.

## Release Control

**Decision:** Open (bursty releases)

**Evidence:**
- Release regime: Two-regime (bursty)
- Number of bursts: 14
- Mean burst size: 2.7 cases (range: 1–9)
- Burst IAT (mean): 2.4 s
- Gap IAT (mean): 394.7 s
- Gap-to-burst ratio: 161.5
- Max WIP: 9
- Time-averaged WIP: 5.92
- Completion-triggered lift (30s): 1.7× (modest, not conclusive)

**Interpretation:** Releases come in bursts of 1–9 cases spaced ~2.4s apart, with long gaps (~395s) between bursts. There is a modest lift for releases within 30s of a completion, but the 5s window shows no lift over chance. The system does NOT use a strict WIP cap or completion-triggered release policy.

**Implementation:** Model as a two-regime arrival process:
1. **Gap process:** Exponential inter-arrival time between bursts (mean ~395s)
2. **Burst process:** Random burst size (mean ~2.7), with cases spaced ~2.4s apart within a burst

## Intra-Case Concurrency

**Decision:** 4 concurrent step pairs

**Evidence:**
- 68.4% of cases have overlapping steps
- 8.0% of steps overlap
- 1.57 overlapping steps per completed case

**Concurrent pairs (previous || next):**

| # | Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|-------------------|---------------|-------|------------------|
| 1 | `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 35.8 |
| 2 | `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 26.5 |
| 3 | `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 32.6 |
| 4 | `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 24.8 |

**Physical interpretation:** While the hbw stores an empty bucket, the next processing station (ov/burn) is already being prepared. Similarly, while a vgr transports, the next hbw activity is being scheduled. This is physically plausible — the next resource is requested before the previous one releases.

**Implementation:** Model these pairs as concurrent SimPy processes. The next step should request its resource before the previous step releases its resource. Use `concurrent_with_previous: true` in the variant step definitions.

## Failure Handling

**Decision:** Retry-on-same-resource with delay

**Evidence:**
- 9 failures observed: `/hbw/store_empty_bucket` (2), `/wt/pick_up_and_transport` (4), `/hbw/unload` (2), `/vgr/pick_up_and_transport` (1)
- Failures lead to case termination in observed data
- Per modelling context: model as retry-on-same-resource with a delay

**Implementation:** When an activity fails, the case retries the same activity on the same resource after a delay. The delay duration should be estimated from the data (time between failure and retry, if retries are observed). If no retries are observed, use a configurable delay parameter.

## Early Exit Modelling

**Decision:** Model per-variant early exit probabilities

**Evidence:**
- 24/38 cases exit mid-process (genuine early exits, not window truncation)
- Early exits predominantly occur after `/hw/human_review` (quality gate rejection)
- Some variants (WF_103, WF_109) have 100% early exit rates

**Implementation:** Each variant has an `early_exit_probability` and `early_exit_after_n_steps` distribution. When a case reaches the specified step count, it exits with the given probability. Cases that exit are removed from the system (scrap/abandonment).

## Evidence Sources

| Policy | Tool | Key Numbers |
|--------|------|-------------|
| hbw priority queue | `test_dispatching_rules` | FIFO 50%, case_age 98.5%, activity_priority 97% |
| vgr FIFO | `test_dispatching_rules` | FIFO 100% over 21 decisions |
| Waiting decomposition | `decompose_waiting_times` | 31.2% contention, 23.4% prioritization, 45.4% extraneous |
| Bursty releases | `detect_release_control` | 14 bursts, mean size 2.7, gap IAT 395s |
| Intra-case concurrency | `detect_intra_case_concurrency` | 68.4% cases with overlap, 4 concurrent pairs |
| Early exits | `discover_variant_routings` | Per-variant exit probabilities and points |
