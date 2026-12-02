# Topology Report — fischertechnik_lab_A

Run dir: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_A/liberal-cuddly-mink`
Window: 2021-07-06 15:08:27.91 → 16:01:31.12 UTC (T = 3183.2 s). 576 rows, 192 activity instances, 18 cases, 20 activities, 15 resources.

## 1. Resources

15 concrete resources, all capacity 1, in 9 classes. Two "lines" are visible: line-1 resources (`*_1`) and line-2 resources (`*_2`), plus shared `hbw_1` (warehouse return), `hbw_2` (warehouse entry), `hw_1` (human review), `pm_1` (punching), and two VGRs.

| Resource | Class | Capacity | Role (activities observed) |
|---|---|---|---|
| hbw_2 | hbw | 1 | `/hbw/unload` (17), `/hbw/store_empty_bucket` (15) — warehouse entry |
| hbw_1 | hbw | 1 | `/hbw/get_empty_bucket` (11), `/hbw/store` (3) — warehouse return (terminal) |
| vgr_2 | vgr | 1 | `/vgr/pick_up_and_transport` — first transport of every case (16/16) |
| vgr_1 | vgr | 1 | `/vgr/pick_up_and_transport` — all subsequent transports |
| ov_1 / ov_2 | ov | 1 | `/ov/burn`, `/ov/temper` |
| wt_1 / wt_2 | wt | 1 | `/wt/pick_up_and_transport` |
| mm_1 / mm_2 | mm | 1 | `/mm/mill`, `/mm/drill`, `/mm/deburr`, `/mm/transport_from_to` |
| sm_1 / sm_2 | sm | 1 | `/sm/sort`, `/sm/transport` |
| pm_1 | pm | 1 | `/pm/punch_recesses`, `/pm/punch_ribbing`, `/pm/punch_gill` |
| dm_2 | dm | 1 | `/dm/lower`, `/dm/cylindrical_drill` |
| hw_1 | hw | 1 | `/hw/human_review` |

Role-based VGR assignment (context file, confirmed in data): **vgr_2 performs the first transport of each case, vgr_1 the rest** — observed in 16/16 cases; the two documented exceptions (WF_104_20, WF_108_17: vgr_2 performs a second transport) are honored as observed.

## 2. Variant routing

9 variants. Probabilities from released cases (n=15, the 4 incomplete cases excluded from routing inference per context file). All variants share the entry pattern `hbw_2/unload → vgr_2 transport` and the canonical warehouse-return tail `vgr_1 transport → hbw_1/get_empty_bucket → vgr_1 transport → hbw_1/store` (tail order taken from the 3 complete cases; absence in partial cases = truncation per context file).

| Variant | P | Steps | Main process content (between entry and return tail) |
|---|---|---|---|
| WF_101 | 0.1333 | 15 | burn(ov_1) → temper(ov_1) → mill(mm_1) → deburr(mm_1) → sort(sm_1) → human_review(hw_1) |
| WF_102 | 0.1333 | 13 | wt_2 → drill(mm_2) → sm_2 transport → dm_2 lower → human_review |
| WF_103 | 0.1333 | 16 | burn(ov_1) → temper(ov_1) → wt_1 → mill(mm_1) → deburr(mm_1) → sm_1 transport → pm_1 punch_recesses → human_review |
| WF_104 | 0.0667 | 17 | **cross-line two-stage**: enters via vgr_2 (no hbw unload observed) → store_empty_bucket(hbw_2) → burn(ov_2) → wt_2 → mill(mm_2) → sort(sm_2) → wt_1 → deburr(mm_1) → sm_1 transport → pm_1 punch_gill → human_review |
| WF_105 | 0.1333 | 14 | burn(ov_1) → wt_1 → deburr(mm_1) → sort(sm_1) → human_review |
| WF_108 | 0.0667 | 15 | burn(ov_2) → wt_2 → drill(mm_2) → deburr(mm_2) → sort(sm_2) → human_review |
| WF_109 | 0.0667 | 16 | burn(ov_1) → temper(ov_1) → wt_1 → mill(mm_1) → deburr(mm_1) → sm_1 transport → pm_1 punch_ribbing → human_review |
| WF_1106 | 0.1333 | 14 | burn(ov_2) → wt_2 → mm_2 transport_from_to → sm_2 transport → dm_2 cylindrical_drill → human_review (no store_empty_bucket at entry; get_empty_bucket appears mid-route) |
| WF_1107 | 0.1333 | 15 | burn(ov_1) → wt_1 → drill(mm_1) → sm_1 transport → pm_1 punch_ribbing → human_review |

Notes:
- **WF_104 cross-line routing is intentional** (two-stage design, context file); cross-line routing allowed for WF_104 only.
- **Sorting ejection position** is modelled stochastic, uniform over {1,2,3} (context file; the parameter is not populated in the observed `/sm/sort` rows).
- **Failures (8 events: 7× HTTP 418, 1× HTTP 401) are retryable** (context file): operation retries and eventually succeeds; no case is lost.

## 3. Censoring summary

- **Complete (terminal `/hbw/store` observed): 3** — WF_101_30, WF_102_31, WF_1106_22.
- **Right-censored (cut by window end): 3** — WF_104_21, WF_108_18, WF_109_16 (last events 0–43 s before window end).
- **Interior-incomplete: 12** — stop mid-process with no scrap/abandonment activity and no further events until the log ends. Per the context file these are treated as **time-window truncation, not early exits**: the canonical warehouse-return tail is appended, and no early-exit probability is modelled. The 4 cases named in the context file (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference only.
- **Initial WIP at window start: 0** (no case overlaps t0).
- `detect_censoring` flags the 12 interior cases as "not window truncation" (they end 221–2632 s before window end); this is overridden by the context file (see Open Questions).

## 4. Control-logic findings

### 4.1 Queue discipline (`test_dispatching_rules`, per resource)
- **hbw: FIFO rejected.** Best rule = activity priority, **97.1% agreement vs 55.9% FIFO** over 34 decision points (15 mixed-activity). Learned priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`. Dominant overtake: `store_empty_bucket` chosen over waiting `unload` (55×). → model as `simpy.PriorityResource`.
- **vgr: FIFO consistent** (100% over 10 decision points).
- All other classes (ov, wt, mm, sm, pm, dm, hw): no contention observed (≤1 concurrent demand), discipline unidentifiable → FIFO default.

### 4.2 Waiting-time decomposition (`decompose_waiting_times`, n=192 steps)
- Overall mean wait 79.1 s (p90 139.4 s); 64.4% extraneous (resource idle while case waits), 20.2% contention, 15.4% prioritization.
- **hbw**: mean wait 289.0 s (p90 923.6 s) — the dominant bottleneck; 64.3% extraneous (hand-off/transport/release delay), 17.6% prioritization (consistent with the priority queue), 18.1% contention. `/hbw/unload` alone: mean 609.2 s, p90 1131.3 s.
- **vgr**: mean 26.4 s; 45.6% contention (real queueing), 54.4% extraneous.
- All other classes: mean wait ≤ 6.8 s, 100% extraneous (no queueing).

### 4.3 Release control (`detect_release_control`)
- Verdict: **open (bursty releases)**. 18 releases, max WIP 12, time-averaged WIP 7.09.
- Two-regime inter-arrival: **7 bursts** (mean size 2.57, burst IAT mean 1.59 s) separated by **gaps** (mean 377.5 s, median 299.4 s). Model the gap process and burst size, not the mixed mean IAT (134.2 s).
- No completion-triggered release (0% of releases within 30 s of a completion; chance 15.6%) and no WIP cap (WIP at release 0–11, cv 0.545).

### 4.4 Intra-case concurrency (`detect_intra_case_concurrency`)
- 0.722 overlapping steps per case (1.667 for completed cases); 50% of cases have overlap.
- Material pair: **`/hbw/store_empty_bucket` → `/ov/burn`** (4 cases, mean overlap 38.7 s) — the burn is requested while the empty bucket is still being stored. Modelled as concurrent (`concurrent_with_previous: true` on `/ov/burn` in WF_104 and WF_108, where the overlap was observed).
- Remaining overlaps (≤3 cases each, e.g. `store_empty_bucket → vgr transport`, `vgr transport → get_empty_bucket`) are below the materiality threshold and modelled as sequential.

## 5. Spec sections written

`window`, `resources` (15), `variants` (9, canonical tails appended), `control_policies` (hbw priority / vgr FIFO, open bursty release, store_empty_bucket‖burn concurrency), `initial_state` (WIP 0, 4 excluded cases), `assumptions` (12 entries). All deviations from the deterministic evidence are the early-exit overrides justified by the context file (logged).

## 6. Open questions

1. **Interior-incomplete cases (12):** the context file says absence of the warehouse tail = truncation, but `detect_censoring` notes these cases end 221–2632 s before the window end with no further events. Was the log simply cut at 16:01:31 (e.g. the lab run was stopped while cases were still in process)? If so the truncation interpretation holds; if the system was idle at that point, these would be real early exits and the spec must change.
2. **WF_104 entry:** WF_104_20 starts with `/vgr/pick_up_and_transport` (no `/hbw/unload`), and the right-censored WF_104_21 does have the unload. Is the vgr-first entry the intended cross-line entry for WF_104, or was the unload event lost?
3. **WF_108_18 (401 failure):** its only event is a failed `/hbw/unload` (HTTP 401) at 16:00:49 with no retry observed. If failures are retryable, the retry is missing — consistent with truncation, but please confirm the case was not actually lost.
4. **Sorting ejection positions:** the parameter is absent from all 18 `/sm/sort` rows; uniform over {1,2,3} is taken from the context file. Confirm {1,2,3} is the correct position set.
5. **hbw priority order:** learned from 34 decisions (15 mixed-activity) — small sample. Is `store > store_empty_bucket > get_empty_bucket > unload` physically meaningful (e.g. return traffic prioritized over new unloads), or should a different order be enforced?
