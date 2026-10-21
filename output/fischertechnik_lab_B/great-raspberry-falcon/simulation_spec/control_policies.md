# Control Policies

## Queue Discipline

| Resource Class | Discipline | Evidence |
|---------------|------------|----------|
| hbw | **priority** | FIFO agreement = 50% (rejected); case_age = 98.5%, activity_priority = 97% over 66 decision points |
| vgr | FIFO | FIFO agreement = 100% over 21 decision points |
| All others | FIFO (default) | 0% contention, 100% extraneous waiting |

### hbw Priority Order

Using `simpy.PriorityResource` with activity-based priority:

| Priority | Activity | Rationale |
|----------|----------|-----------|
| 1 (highest) | `/hbw/store` | Terminal activity — completed cases exit first |
| 2 | `/hbw/get_empty_bucket` | Pre-storage preparation |
| 3 | `/hbw/store_empty_bucket` | Early storage |
| 4 (lowest) | `/hbw/unload` | Initial unloading |

Evidence: `/hbw/store_empty_bucket` overtook `/hbw/unload` 110 times. The `case_age` rule (oldest case first) and `activity_priority` rule are equivalent (~97-98% agreement).

## Release Control

- **Verdict**: Open (bursty releases)
- **Max WIP**: 9
- **Time-averaged WIP**: 5.91
- **Burst pattern**: 14 bursts, mean burst size 2.7 (range: 1–9)
- **Burst IAT**: mean 2.4 s (within burst)
- **Gap IAT**: mean 394.7 s (between bursts)
- **Completion-triggered**: Only 2.6% of releases within 5s of completion (no significant lift over chance)

Model with a burst/gap arrival process rather than Poisson or completion-triggered release.

## Intra-Case Concurrency

68.4% of cases exhibit overlapping steps. The following pairs are modeled as concurrent (next step starts before previous completes):

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|-------------------|---------------|---------------|------------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

These overlaps are physically plausible: while one resource is still processing, the next resource is already being requested (pipelined hand-off). Model these as concurrent SimPy processes.

## Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|------------|----------------|------------|
| hbw | 144.8 | 27.5% | 28.3% | 44.2% |
| vgr | 23.0 | 49.5% | 0% | 50.5% |
| All others | <7 | 0% | 0% | 100% |

- **hbw**: 28% of waiting is caused by later-enabled steps overtaking (non-FIFO behavior). 44% is extraneous (resource idle while case waits).
- **vgr**: 50% contention (resource busy), 50% extraneous (hand-off/transport delays).
- All other resources: 100% extraneous waiting (delays are not caused by resource contention).

## Failure/Rework Policy

Per key context: failures are modeled as **retry-on-same-resource with a delay**. 9 failures observed across 461 activity instances (1.95% failure rate).
