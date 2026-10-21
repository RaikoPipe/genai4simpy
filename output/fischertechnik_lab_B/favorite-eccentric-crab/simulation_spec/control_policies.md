# Control Policies

**Source:** `test_dispatching_rules`, `decompose_waiting_times`, `detect_release_control`, `detect_intra_case_concurrency`

---

## 1. Queue Disciplines

### hbw — Priority Queue (case_age)

| Metric | Value |
|---|---|
| Best rule | case_age (98.5% agreement) |
| FIFO agreement | 50.0% (**rejected**) |
| Decision points | 66 |
| Equivalent rule | activity_priority |

**Priority order** (highest → lowest):
1. `/hbw/store` — completed workpieces stored first
2. `/hbw/get_empty_bucket` — bucket retrieval
3. `/hbw/store_empty_bucket` — empty bucket storage
4. `/hbw/unload` — new workpiece loading (lowest priority)

**Interpretation:** The hub prioritizes finishing work over starting new work. Implement with `simpy.PriorityResource`.

### vgr — FIFO

| Metric | Value |
|---|---|
| FIFO agreement | 100% |
| Decision points | 21 |

### All other classes — FIFO (default)

No contention observed at dm, hw, mm, ov, pm, sm, wt resources. All waiting at these resources is extraneous (hand-off delays, not queue contention).

---

## 2. Waiting Time Decomposition

### Overall
| Cause | Share |
|---|---|
| Contention (resource busy with earlier cases) | 29.5% |
| Prioritization (later cases overtook) | 22.6% |
| Extraneous (resource idle while waiting) | 47.9% |

### By Resource Class

| Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| **hbw** | **144.8** | 27.5% | **28.3%** | 44.2% |
| **vgr** | **23.0** | **49.5%** | 0.0% | 50.5% |
| mm | 4.9 | 0.0% | 0.0% | 100% |
| ov | 5.0 | 0.0% | 0.0% | 100% |
| wt | 4.7 | 0.0% | 0.0% | 100% |
| sm | 2.3 | 0.0% | 0.0% | 100% |
| hw | 2.9 | 0.0% | 0.0% | 100% |
| pm | 1.9 | 0.0% | 0.0% | 100% |
| dm | 2.3 | 0.0% | 0.0% | 100% |

**Key bottleneck:** `hbw` (mean wait 144.8s, p90 525.3s). The 28.3% prioritization share confirms non-FIFO behavior.

---

## 3. Release Control

| Metric | Value |
|---|---|
| **Verdict** | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| WIP at release (mean ± std) | 5.0 ± 2.3 |
| Number of bursts | 14 |
| Mean burst size | 2.7 (range: 1–9) |
| Mean gap IAT | 394.7 s (σ = 357.5) |
| Mean burst IAT | 2.4 s (σ = 2.4) |
| Completion-triggered (within 30s) | 23.7% (lift: 1.39 over chance) |

**Modeling guidance:**
- Use a two-regime arrival process: gap process between bursts + burst_size arrivals per burst
- Do NOT use the overall mean IAT (140.3s) — it mixes both regimes
- Modest completion-triggered lift (1.39) suggests some coupling between completions and new releases, but bursty open release is dominant

---

## 4. Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 68.4% |
| Steps overlapping | 8.0% |
| Overlapping steps per completed case | 1.57 |

### Concurrent Step Pairs (modeled)

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

**Modeling:** These pairs are marked `concurrent_with_previous: true` in the variant spec. The next step is requested before the previous one releases its resource. Implement by requesting the next resource before releasing the current one (or as concurrent SimPy processes).

**Physical interpretation:** While the hub stores an empty bucket, the laser can already start burning. While the AGV transports, the hub can prepare the next bucket. These are independent resources operating in parallel.

---

## 5. Failure Handling

| Metric | Value |
|---|---|
| Total failure events | 9 |
| Affected variants | WF_102 (3), WF_104 (4), WF_109 (1), WF_1107 (1) |
| Recovery behavior | None observed — failures cause immediate case termination |

**Modeling:** Failed activity instances cause case termination without retry. Early exit probabilities in the variant spec capture both planned early exits and failure-induced terminations.
