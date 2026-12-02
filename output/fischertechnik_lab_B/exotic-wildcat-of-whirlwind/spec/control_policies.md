# Control Policies

## Queue Disciplines

### hbw (Horizontal Belt Workstation) — **Priority Queue**

- **Best rule:** case_age / activity_priority (98.5% agreement)
- **FIFO agreement:** 50% (rejected)
- **Decision points:** 66
- **Priority order:**
  1. `/hbw/store` (highest — completing cases)
  2. `/hbw/get_empty_bucket`
  3. `/hbw/store_empty_bucket`
  4. `/hbw/unload` (lowest — new cases)

**Interpretation:** The hbw resources prioritize finishing cases over starting new ones. Cases that have completed processing and need to be stored jump ahead of new cases waiting to be unloaded.

### All Other Resource Classes — **FIFO**

| Resource Class | Decision Points | FIFO Agreement | Best Rule |
|---|---|---|---|
| vgr | 21 | 100% | FIFO |
| ov | — | — | FIFO (no contention) |
| mm | — | — | FIFO (no contention) |
| sm | — | — | FIFO (no contention) |
| wt | — | — | FIFO (no contention) |
| pm | — | — | FIFO (no contention) |
| dm | — | — | FIFO (no contention) |
| hw | — | — | FIFO (no contention) |

## Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 144.8 | 27.5% | **28.3%** | 44.2% |
| vgr | 23.0 | 49.5% | 0% | 50.5% |
| mm | 4.9 | 0% | 0% | 100% |
| ov | 5.0 | 0% | 0% | 100% |
| sm | 2.3 | 0% | 0% | 100% |
| wt | 4.7 | 0% | 0% | 100% |
| pm | 1.9 | 0% | 0% | 100% |
| dm | 2.3 | 0% | 0% | 100% |
| hw | 2.9 | 0% | 0% | 100% |

**Key finding:** Only `hbw` shows material prioritization (28.3% of waiting caused by later-enabled steps overtaking). All other resources show 100% extraneous waiting (resource idle while case waits — hand-off/transport delays).

## Release Control

- **Verdict:** Open (bursty releases)
- **Max WIP:** 9
- **Time-averaged WIP:** 5.91
- **Pattern:** Two-regime burst/gap
  - **Burst size (mean):** 2.7 cases
  - **Burst IAT (mean):** 2.4 s
  - **Gap IAT (mean):** 394.7 s
- **Completion-triggered lift:** 1.39 (within 30s) — modest but not dominant

**Modelling guidance:** Use a bursty arrival process rather than a simple Poisson process. Model gap times between bursts and burst sizes separately.

## Intra-Case Concurrency

68.4% of cases have at least one pair of overlapping steps. The next step is often scheduled before the previous step completes (pipelining).

### Concurrent Pairs (modelled)

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

**Modelling guidance:** These pairs should be modelled as concurrent processes (the next step is enabled before the previous completes), not as a strictly sequential chain.

## Initial State

- **WIP at window start:** 0
- **Cases in progress:** None
- All cases start from `/hbw/unload`
