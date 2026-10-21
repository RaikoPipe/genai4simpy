# Control Policies Spec

## Queue Disciplines

| Resource Class | Discipline | Evidence |
|---------------|------------|----------|
| `hbw` | **priority** (activity_priority) | 97.1% agreement vs 55.9% FIFO (34 decision points) |
| `vgr` | FIFO | 100% agreement (10 decision points) |
| `mm` | FIFO (default) | No contention detected |
| `ov` | FIFO (default) | No contention detected |
| `sm` | FIFO (default) | No contention detected |
| `wt` | FIFO (default) | No contention detected |
| `pm` | FIFO (default) | No contention detected |
| `dm` | FIFO (default) | No contention detected |
| `hw` | FIFO (default) | No contention detected |

### hbw Priority Order
```
1. /hbw/store (highest priority)
2. /hbw/store_empty_bucket
3. /hbw/get_empty_bucket
4. /hbw/unload (lowest priority)
```

**Evidence:** Top overtaking pattern is `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (55 occurrences). Storing empty buckets is prioritized over unloading new material.

## Release Control

| Parameter | Value |
|-----------|-------|
| Rule | **open (bursty releases)** |
| Total releases | 17 |
| Max WIP | 12 |
| Time-averaged WIP | 6.87 |
| Burst count | 6 |
| Mean burst size | 2.8 (range: 1–8) |
| Burst IAT | 1.6s (mean) |
| Gap IAT | 453s (mean) |
| Completion-triggered | 0% (no lift over chance) |

Releases come in bursts (up to 8 cases within seconds), separated by long gaps (up to 1433s). Not completion-triggered and not WIP-capped.

## Intra-Case Concurrency

Two concurrent step pairs identified (overlap in ≥20% of cases):

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|-------------------|---------------|-------|-----------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.1 |

**Interpretation:** The next step is requested before the previous step releases its resource. The system calls the next resource while the current machine is still working. Model these as concurrent SimPy processes.

## Waiting Time Causes

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|------------|----------------|------------|
| `hbw` | 289.0 | 18.1% | 17.6% | **64.3%** |
| `vgr` | 26.4 | 45.6% | 0.0% | 54.4% |
| Others | <7 | 0.0% | 0.0% | 100% |

- `hbw`: 64% extraneous — delays are hand-off/transport, not resource busy
- `vgr`: 46% contention — genuine resource busy delays
- All others: 100% extraneous — no genuine contention

## Early Exit Modelling

12/18 cases (67%) never reach `/hbw/store`. Early exits are modelled per variant:

| Variant | Early Exit Prob. | Exit After Step | Exit Activity |
|---------|-----------------|-----------------|---------------|
| WF_101 | 0.5 | 12 | `/hw/human_review` |
| WF_102 | 0.5 | 10 | `/hw/human_review` |
| WF_103 | 1.0 | 13/14 | `/vgr/pick_up_and_transport` / `/hbw/get_empty_bucket` |
| WF_104 | 1.0 | 15 | `/vgr/pick_up_and_transport` |
| WF_105 | 1.0 | 9/12 | `/vgr/pick_up_and_transport` / `/hw/human_review` |
| WF_108 | 1.0 | 13 | `/hbw/get_empty_bucket` |
| WF_109 | 1.0 | 14 | `/hbw/get_empty_bucket` |
| WF_1106 | 0.5 | 9 | `/vgr/pick_up_and_transport` |
| WF_1107 | 1.0 | 3/13 | `/hbw/store_empty_bucket` / `/hbw/get_empty_bucket` |

## Failure Handling

8 failed activity instances (4.2% of 192):
- HTTP 418 (precondition not met): 7 occurrences
- HTTP 401 (unauthorized): 1 occurrence

Failed instances are retried with new instance IDs. Retries appear as additional activity instances in the same case.
