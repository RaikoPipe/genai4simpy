# Control Policies

## Queue Discipline

| Resource Class | Discipline | Evidence |
|---|---|---|
| `hbw` | activity_priority | 97.1% agreement vs 55.9% FIFO (34 decisions) |
| `vgr` | FIFO | 100% agreement (10 decisions) |
| All others | FIFO | Negligible contention |

### HBW Priority Order
1. `/hbw/store` (highest — finishing)
2. `/hbw/store_empty_bucket`
3. `/hbw/get_empty_bucket`
4. `/hbw/unload` (lowest — initial)

HBW serves finishing activities before initial activities, creating a priority queue. This explains 17.6% of hbw waiting time as prioritization (overtaking).

## Release Control

- **Verdict:** Open (bursty releases)
- **Bursts:** 7 bursts, mean size 2.57 cases
- **Gap IAT:** mean 377.5 s between bursts
- **Burst IAT:** mean 1.6 s within bursts
- **Max WIP:** 12; time-averaged WIP: 7.09
- **Completion-triggered:** 0% (no lift over chance)

Cases arrive in bursts separated by long gaps. No evidence of WIP cap or completion-triggered release.

## Intra-Case Concurrency

3 overlapping step pairs modelled as concurrent:

| Previous | Next | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 2 | 26.5 |

50% of cases show at least one overlapping pair. The system pipelines hand-offs by requesting the next resource before the current activity completes.

## Waiting Time Causes

| Resource Class | Contention | Prioritization | Extraneous |
|---|---|---|---|
| hbw | 18.1% | 17.6% | **64.3%** |
| vgr | 45.6% | 0% | 54.4% |
| All others | 0% | 0% | 100% |

64% of hbw waiting is extraneous (resource idle while case waits), indicating hand-off/transport delays. Only vgr shows material contention (45.6%).
