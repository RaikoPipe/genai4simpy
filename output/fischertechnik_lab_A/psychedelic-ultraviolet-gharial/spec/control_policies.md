# Control Policies Specification

## Overview

This document specifies the control logic governing resource allocation, queue disciplines, release patterns, and intra-case concurrency in the Fischertechnik Lab A system.

## 1 Queue Disciplines

### 1.1 HBW (High-Bay Warehouse) — Activity Priority

**Discipline:** Activity-based priority queue (NOT FIFO)

**Evidence:**
- FIFO agreement: 55.9% over 34 decision points → **FIFO rejected**
- Activity priority agreement: 97.1% → **best rule**
- 15 decision points had mixed activities waiting

**Priority Order** (lower number = higher priority):
```
1. /hbw/store              (highest priority)
2. /hbw/store_empty_bucket
3. /hbw/get_empty_bucket
4. /hbw/unload             (lowest priority)
```

**Top overtaking patterns:**
- `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload`: 55 occurrences
- `/hbw/store` chosen over waiting `/hbw/get_empty_bucket`: 1 occurrence

**Modeling:** Use `simpy.PriorityResource` for hbw class with the above priority order.

### 1.2 VGR (Automated Guided Vehicles) — FIFO

**Discipline:** First-In-First-Out

**Evidence:**
- FIFO agreement: 100% over 10 decision points
- No overtaking observed

**Modeling:** Standard FIFO queue for vgr class.

### 1.3 All Other Resource Classes — FIFO (Default)

**Discipline:** First-In-First-Out (default)

**Evidence:** No contention observed at these resources (0 decision points with multiple waiting steps). All waiting is extraneous (hand-off/transport delays).

## 2 Waiting Time Analysis

### 2.1 Overall Waiting

| Metric | Value |
|--------|-------|
| Mean wait (all steps) | 79.1 s |
| P90 wait | 139.4 s |
| Contention share | 21.6% |
| Prioritization share | 15.8% |
| Extraneous share | 62.5% |

### 2.2 By Resource Class

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous | Interpretation |
|---------------|---------------|------------|----------------|------------|----------------|
| hbw | 289.0 | 19.1% | 18.1% | 62.8% | Long waits; mostly hand-off delays |
| vgr | 26.4 | 51.6% | 0.0% | 48.4% | Primary bottleneck; real contention |
| mm | 6.2 | 0.0% | 0.0% | 100.0% | No contention; hand-off only |
| ov | 6.2 | 0.0% | 0.0% | 100.0% | No contention; hand-off only |
| wt | 5.5 | 0.0% | 0.0% | 100.0% | No contention; hand-off only |
| sm | 2.7 | 0.0% | 0.0% | 100.0% | No contention; hand-off only |
| hw | 3.9 | 0.0% | 0.0% | 100.0% | No contention; hand-off only |
| dm | 4.1 | 0.0% | 0.0% | 100.0% | No contention; hand-off only |
| pm | 3.2 | 0.0% | 0.0% | 100.0% | No contention; hand-off only |

**Key insight:** 62.5% of all waiting time is "extraneous" — the resource is idle while the case waits. This delay is caused by transport/hand-off times, not resource contention. The VGR is the only resource class with material contention (51.6%).

## 3 Release Control

### 3.1 Verdict: Open (Bursty Releases)

| Metric | Value |
|--------|-------|
| Verdict | Open (bursty releases) |
| Max WIP | 12 |
| Time-averaged WIP | 7.1 |
| Mean WIP at release | 5.5 (std: 3.0) |
| Completion-triggered (within 5s) | 0% |
| Completion-triggered (within 30s) | 0% |

### 3.2 Burst/Gap Structure

| Parameter | Value |
|-----------|-------|
| Number of bursts | 7 |
| Burst size (mean) | 2.57 (range: 1–8) |
| Burst IAT (mean) | 1.59 s |
| Gap IAT (mean) | 377.46 s |
| Gap-to-burst ratio | 237.5 |

**Interpretation:** Arrivals come in bursts of ~2.6 cases spaced ~1.6 s apart, with long gaps (~377 s) between bursts. No evidence of completion-triggered release or WIP cap control.

**Modeling:** Model as an open arrival stream with burst/gap structure. Do not use a single mean IAT (134.2 s) as it mixes both regimes.

## 4 Intra-Case Concurrency

### 4.1 Overlap Statistics

| Metric | Value |
|--------|-------|
| Cases with overlap | 50% (9/18) |
| Steps with overlap | 6.8% (13/192) |
| Overlapping steps per completed case | 1.67 |

### 4.2 Top Overlapping Pairs

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|-------------------|---------------|-------|------------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 39.8 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 2 | 30.5 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 1 | 28.2 |
| `/hbw/get_empty_bucket` | `/mm/transport_from_to` | 1 | 34.4 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 1 | 31.3 |

### 4.3 Modeling Decision

The dominant overlap is `/hbw/store_empty_bucket` → `/ov/burn` (4 cases, 39.8s mean overlap). This is physically plausible: the oven is requested while the warehouse is still storing the empty bucket.

**Implemented as:** `concurrent_with_previous: true` for `/ov/burn` in variants WF_104 and WF_108.

**Modeling approach:** Request the next resource before releasing the current one (overlapping processes), not as a strictly sequential chain.

## 5 Failure Handling

### 5.1 Failure Events

| Status Code | Count | Type |
|-------------|-------|------|
| 200 | 184 | Success |
| 418 | 7 | Precondition failed |
| 401 | 1 | Authentication error |

### 5.2 Policy

Failures are **retryable**: the operation retries and eventually succeeds. The workpiece continues through the process. Failures do NOT cause early exits or scrap.

**Modeling:** Failed attempts should be modeled as retries with the same activity eventually succeeding. The failed attempt counts as an activity instance but does not terminate the case.

## 6 Evidence Summary

| Policy | Resource Class | Evidence Source | Key Metric |
|--------|---------------|-----------------|------------|
| Activity Priority | hbw | test_dispatching_rules | 97.1% agreement vs 55.9% FIFO |
| FIFO | vgr | test_dispatching_rules | 100% FIFO agreement |
| Bursty release | — | detect_release_control | 7 bursts, mean size 2.57 |
| Concurrency | — | detect_intra_case_concurrency | 50% cases with overlap |
| No contention | mm, ov, wt, sm, hw, dm, pm | decompose_waiting_times | 100% extraneous waiting |
