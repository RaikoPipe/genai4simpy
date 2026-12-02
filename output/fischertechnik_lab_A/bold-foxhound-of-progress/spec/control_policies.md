# Control Policies

## Queue Disciplines

### hbw (Handling Bucket Workstation) — Activity Priority
- **Rule:** Activity-based priority queue (not FIFO)
- **Priority order:** `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`
- **Evidence:** 97.1% agreement with activity priority vs 55.9% for FIFO (34 decision points)
- **Interpretation:** Completed cases (`/hbw/store`) are prioritized over new entries, ensuring finished workpieces exit first.

### vgr (Vertical Gantry Robot) — FIFO
- **Rule:** First-in-first-out
- **Evidence:** 100% FIFO agreement over 10 decision points

### All Other Resource Classes — FIFO (default)
- **Classes:** mm, ov, sm, wt, dm, pm, hw
- **Evidence:** No contention observed; all waiting is extraneous (resource idle while case waits)

## Release Control

- **Rule:** Open (bursty releases)
- **Pattern:** 7 bursts with mean size 2.57 cases
  - Burst inter-arrival time: ~1.6s (rapid arrivals within burst)
  - Gap inter-arrival time: ~377.5s (long gaps between bursts)
- **Max WIP:** 12, **Time-averaged WIP:** 7.09
- **No WIP cap detected:** WIP at release ranges from 0 to 11
- **No completion-triggered release:** 0% of releases occur within 30s of a completion

## Intra-Case Concurrency

Three concurrent step pairs are modelled (next step starts before previous completes):

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|-------------------|---------------|--------------|-----------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 2 | 26.5 |

- **50% of cases** exhibit overlapping steps
- **Interpretation:** The system initiates the next transport while the current operation is still finishing. These must be modelled as parallel processes.

## Early Exits

Early exits are modelled per variant. 12 of 18 cases (67%) exit before reaching `/hbw/store`:

| Variant | Early Exit Probability | Exit Points |
|---------|----------------------|-------------|
| WF_101 | 50% | After `/hw/human_review` (step 12) |
| WF_102 | 50% | After `/hw/human_review` (step 10) |
| WF_103 | 100% | After step 13 or 14 |
| WF_104 | 100% | After step 15 |
| WF_105 | 100% | After step 9 or 12 |
| WF_108 | 100% | After step 13 |
| WF_109 | 100% | After step 14 |
| WF_1106 | 50% | After step 9 |
| WF_1107 | 100% | After step 3 or 13 |

## Failure and Retry

- 8 of 192 activity instances failed (4.2%)
- Failure codes: 418 (precondition not met, 7 cases), 401 (unauthorized, 1 case)
- Failed operations are retried as new activity instances of the same case
