# Topology Report — fischertechnik_lab_B (gifted-electronic-owl)

## 1. Observation Window & Censoring

- **Window:** 2021-06-30 15:24:34.013 → 17:03:37.726 UTC (horizon 5943.7 s, single shift segment).
- **Volume:** 38 cases (workpieces/orders), 461 activity instances (all with scheduled/start/complete rows), 9 variants, 20 activities, 15 machines.
- **Censoring (detect_censoring):** no right-censored, no left-censored cases; initial WIP at window start = 0. First activity `/hbw/unload`, terminal activity `/hbw/store`.
- **Early exits (NOT truncation):** 24 of 38 cases end well inside the window without `/hbw/store`. Dominant exit point is **after a successful `/hw/human_review`** (10 cases: WF_101×3, WF_102×1, WF_103×4, WF_104×1, WF_108×1, WF_109×4, WF_1106×1) — interpreted as a **quality gate / rejection after human inspection**. Other exits: after `/vgr/pick_up_and_transport` (WF_101×1, WF_102×1 failure), after `/ov/burn` (WF_103×1, WF_104×1), after `/sm/sort` (WF_105×2), after `/dm/cylindrical_drill` (WF_1106×1), and 2 cases that failed at `/hbw/unload` (WF_102, WF_104) before any successful step.
- **Failures/retries:** 9 failed instances (7× HTTP 418 precondition not met, 2× HTTP 401 not authorised). A retry appears as a **new activity instance of the same case** on the same resource (e.g. WF_104_8: 3 instances of `/wt/pick_up_and_transport` on wt_1).

## 2. Resources

15 machines, each single-capacity; suffix `_1`/`_2` = shop floor.

| Class | Machines | Activities observed | Notes |
|---|---|---|---|
| hbw | hbw_1, hbw_2 | /hbw/unload, /hbw/store_empty_bucket, /hbw/get_empty_bucket, /hbw/store | **Shared bottleneck**: unload/store_empty_bucket on hbw_2 (floor 2), get_empty_bucket/store on hbw_1 (floor 1). Mean wait 144.8 s (p90 525 s) — by far the longest waits in the system. |
| vgr | vgr_1, vgr_2 | /vgr/pick_up_and_transport (127 instances, most frequent activity) | **Shared transport resource** used by every variant at many sequence positions; floor 2 for the first pick, floor 1 for later picks. Mean wait 23.0 s. |
| ov | ov_1, ov_2 | /ov/burn, /ov/temper | burn on both floors; temper only on ov_1 (WF_101/103/109). |
| wt | wt_1, wt_2 | /wt/pick_up_and_transport | |
| mm | mm_1, mm_2 | /mm/mill, /mm/deburr, /mm/drill, /mm/transport_from_to | |
| sm | sm_1, sm_2 | /sm/sort, /sm/transport | |
| pm | pm_1 | /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing | single machine, floor 1 only. |
| dm | dm_2 | /dm/lower, /dm/cylindrical_drill | single machine, floor 2 only. |
| hw | hw_1 | /hw/human_review | single human workstation; mean wait 2.9 s. |

Parallelism: every activity runs on exactly one machine per case, but **vgr_1/vgr_2 and hbw_1/hbw_2 are shared across variants and sequence positions** (the main shared resources). No activity is observed on both machines of a class within one case.

## 3. Variant Routing (complete cases only; shares of 38 released cases)

| Variant | Share | Cases | Completed | Main sequence (steps) | Early exit |
|---|---|---|---|---|---|
| WF_101 | 0.158 | 6 | 2 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket → vgr → vgr → store (16) | p=0.667, after 12 steps (0.75) / 15 steps (0.25) |
| WF_102 | 0.132 | 5 | 2 | unload → vgr → burn → wt → drill → sm/transport → dm/lower → vgr → human_review → vgr → get_empty_bucket → vgr → store (13); 1 case inserts store_empty_bucket after the first vgr | p=0.6, after 0/8/10 steps |
| WF_103 | 0.132 | 5 | 0 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm/transport → pm/punch_recesses → vgr → human_review (13, longest partial; tail after review inferred) | p=1.0, after 5 (0.2) / 13 (0.8) steps |
| WF_104 | 0.132 | 5 | 2 | unload → vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → wt → deburr → sm/transport → pm/punch_gill → vgr → human_review → vgr → get_empty_bucket → vgr → store (19); 1 case omits store_empty_bucket | p=0.6, after 0/4/14 steps |
| WF_105 | 0.105 | 4 | 2 | unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store (14); 1 case omits one vgr before store | p=0.5, after 8 steps (at /sm/sort) |
| WF_108 | 0.079 | 3 | 2 | unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → get_empty_bucket → vgr → vgr → store (15) | p=0.333, after 10 steps |
| WF_109 | 0.105 | 4 | 0 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm/transport → pm/punch_ribbing → vgr → human_review (13, longest partial; tail inferred) | p=1.0, after 13 steps |
| WF_1106 | 0.105 | 4 | 2 | unload → vgr → store_empty_bucket → burn → wt → mill → sm/transport → dm/cylindrical_drill → vgr → human_review → get_empty_bucket → vgr → vgr → store (14); 1 case swaps mill → mm/transport_from_to | p=0.5, after 8 (0.5) / 10 (0.5) steps |
| WF_1107 | 0.053 | 2 | 2 | unload → vgr → store_empty_bucket → vgr → burn → wt → mm/transport_from_to → sm/transport → pm/punch_ribbing → vgr → human_review → get_empty_bucket → vgr → vgr → store (15); 1 case uses mill + pm/punch_recesses instead | p=0.0 |

Common skeleton: **/hbw/unload (hbw_2) → /vgr pick (vgr_2) → [optional /hbw/store_empty_bucket (hbw_2)] → process steps on floor 2 (ov/wt/mm/sm/dm/pm) → /vgr pick (vgr_1) → /hw/human_review (hw_1) → [quality gate: reject or continue] → /hbw/get_empty_bucket (hbw_1) → /vgr pick (vgr_1) → /hbw/store (hbw_1)**. Conditional branches: presence of store_empty_bucket (WF_102/104/1106/1107 ~50%), temper (WF_101/103/109), and the mill vs transport_from_to / punch-variant choices (WF_1106/1107).

## 4. Control Logic

### 4.1 Queue discipline (test_dispatching_rules, per concrete resource)
- **hbw: FIFO rejected** (50% agreement over 66 decision points). Best rule **case_age** (98.5%), equivalent to learned activity priority **/hbw/store > /hbw/get_empty_bucket > /hbw/store_empty_bucket > /hbw/unload** (97%). Top overtaking: store_empty_bucket chosen over waiting unload 110 times. → model as priority queue.
- **vgr: FIFO consistent** (100% over 21 decision points).
- All other classes (dm, hw, mm, ov, pm, sm, wt) show no overtaking; FIFO assumed.

### 4.2 Waiting-time causes (decompose_waiting_times, n=461)
- Overall mean wait 41.0 s (p90 66.6 s); shares: contention 29.5%, prioritization 22.6%, extraneous (resource idle) 47.9%.
- **hbw**: mean wait 144.8 s (p90 525.3 s); 28.3% prioritization (later-enabled steps overtake) + 27.5% contention + 44.2% extraneous. `/hbw/unload` alone: mean 385.6 s (p90 700 s) — new cases queue at the entry machine while finishing cases get priority.
- **vgr**: mean 23.0 s; 49.5% contention, 50.5% extraneous (hand-off/transport time while vgr idle).
- All other classes: waits ≤ 6 s, 100% extraneous (not resource-limited).

### 4.3 Release control (detect_release_control, n=38 releases)
- **Verdict: open (bursty releases).** No WIP cap (WIP at release 0–8, mean 5.0, CV 0.465; max WIP 9, time-avg 5.91) and no completion-triggered release (within-5 s share 2.6%, lift 0.86 < 1).
- Two-regime arrivals: **14 bursts** (mean size 2.7, range 1–9; intra-burst IAT mean 2.4 s) separated by **gaps** (mean 394.7 s, median 294.1 s). Model burst/gap process, not the mixed mean IAT (140.3 s).

### 4.4 Intra-case concurrency (detect_intra_case_concurrency)
- 68.4% of cases have at least one overlapping step pair; 1.57 overlapping steps per completed case (> 0.3 threshold → material). The next step is **requested before the previous step releases its resource**.
- Pairs to model as concurrent (prev → next, count, mean overlap):
  1. /hbw/store_empty_bucket → /ov/burn (12, 34.5 s)
  2. /hbw/store_empty_bucket → /vgr/pick_up_and_transport (11, 25.3 s)
  3. /hbw/get_empty_bucket → /vgr/pick_up_and_transport (6, 31.4 s)
  4. /vgr/pick_up_and_transport → /hbw/get_empty_bucket (5, 20.7 s)
  5. /hbw/store_empty_bucket → /wt/pick_up_and_transport (3, 21.7 s)

### 4.5 Failure/retry handling
Failed operations (418/401) do not block the case: a **new instance of the same activity on the same resource** is scheduled (re-enters the queue). 9 failures across 6 cases; all cases with failures eventually proceed (except the 2 that exit at the failed /hbw/unload).

## 5. Initial State
WIP at window start = 0; no cases in progress; no cases excluded from estimation (no censored cases).

## 6. Spec Decisions & Assumptions (recorded in spec `assumptions`)
1. Early exits modelled as scrap/rejection after a successful step (quality gate after human review), not truncation.
2. Retries modelled as new activity instances re-entering the same resource queue.
3. WF_103/WF_109 tails after /hw/human_review inferred from sibling variants (no complete case observed).
4. Open bursty release: 14 bursts, mean size 2.7, intra-burst IAT 2.4 s, inter-burst gap 394.7 s.
5. hbw priority queue (case_age ≡ activity priority store > get_empty_bucket > store_empty_bucket > unload); vgr FIFO; all other classes FIFO.
6. Five concurrent (prev, next) pairs modelled as intra-case concurrency.
7. All 15 machines single-capacity.
8. Initial WIP 0.

## 7. Open Questions
- **Early-exit semantics:** the dominant exit after a *successful* human review is assumed to be a quality rejection (scrap). If it is instead "case left the observed system for a later phase" (e.g. shipped elsewhere), the early-exit probabilities would overstate scrap. Best assumption kept: rejection/scrap.
- **WF_103 / WF_109 tails:** no complete case observed; the post-review tail (get_empty_bucket → vgr → store) is inferred from sibling variants. Best assumption kept: same tail as siblings.
- **hbw priority vs case_age:** the two rules are statistically equivalent here (98.5% vs 97%); the spec uses the activity-priority form (store > get_empty_bucket > store_empty_bucket > unload) because it is directly implementable with simpy.PriorityResource.
- **Burst structure:** burst/gap parameters are descriptive of this 99-min window; whether bursts reflect batch releases (e.g. per production order) is not resolvable from the log. Best assumption kept: model the observed burst/gap statistics.
