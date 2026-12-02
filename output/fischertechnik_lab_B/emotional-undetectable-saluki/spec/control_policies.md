# Control Policies

## Overview

Three control dimensions discovered: queue discipline, release control, and intra-case concurrency.

## Queue Discipline

| Resource Class | Discipline | Evidence | Details |
|---|---|---|---|
| **hbw** | **Priority** | FIFO rejected (50% agreement) | case_age rule: 98.5% agreement; activity_priority: 97% |
| **vgr** | FIFO | 100% agreement | No overtaking observed |
| All others | FIFO (default) | No contention | 100% extraneous waiting |

### hbw Priority Order

| Priority | Activity | Rationale |
|---|---|---|
| 1 (highest) | `/hbw/store` | Completion — finish cases first |
| 2 | `/hbw/get_empty_bucket` | Preparing for completion |
| 3 | `/hbw/store_empty_bucket` | Mid-process storage |
| 4 (lowest) | `/hbw/unload` | New arrivals — lowest priority |

**Dominant overtaking:** `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences out of 66 decision points).

## Release Control

| Parameter | Value |
|---|---|
| **Verdict** | Open (bursty releases) |
| Max WIP | 9 |
| Time-averaged WIP | 5.92 |
| WIP at release (mean ± std) | 5.0 ± 2.3 |
| Number of bursts | 14 |
| Mean burst size | 2.7 (range: 1–9) |
| Burst IAT (mean ± std) | 2.4 ± 2.4 s |
| Gap IAT (mean ± std) | 394.7 ± 357.5 s |
| Completion-triggered (within 30s) | 28.9% (lift 1.7x over chance) |

**Modeling guidance:** Use a two-regime arrival process:
1. **Gap process:** Exponential inter-arrival ~395 s between bursts
2. **Burst process:** Geometric burst size ~2.7, with inter-arrival ~2.4 s within bursts

## Intra-Case Concurrency

5 concurrent activity pairs identified (next step requested before previous releases resource):

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 35.8 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 26.5 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 32.6 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 24.8 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 22.8 |

**Physical interpretation:** While the high-bay warehouse stores/retrieves buckets, downstream resources (oven, water tank, gripper) can already begin their operations. Model these as concurrent SimPy processes.

**Statistics:**
- 68.4% of cases have at least one overlapping step pair
- 8.0% of all steps overlap with the previous step
- 1.57 overlapping steps per completed case

## Waiting Time Causes

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 144.8 | 28.4% | 29.3% | 42.3% |
| vgr | 23.0 | 55.6% | 0% | 44.4% |
| All others | 1.9–6.1 | 0% | 0% | 100% |

**Key insight:** Only hbw and vgr show material contention. All other resources have 100% extraneous waiting (delays from hand-off/transport, not resource busy-ness).

## Evidence

- Queue discipline: `test_dispatching_rules` (group_by=resource, 87 decision points)
- Release control: `detect_release_control` (38 releases, first_activity=`/hbw/unload`)
- Concurrency: `detect_intra_case_concurrency` (terminal_activity=`/hbw/store`)
- Waiting times: `decompose_waiting_times` (461 steps with enabled time)
