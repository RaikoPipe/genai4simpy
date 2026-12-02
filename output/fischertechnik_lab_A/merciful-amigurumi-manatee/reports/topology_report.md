# Topology Report — Fischertechnik Lab Event Log

**Window:** 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (T = 3183.2 s ≈ 53 min)
**Volume:** 18 cases (workpieces/orders), 192 activity instances (184 success / 8 failure), 20 activities, 15 resources, 9 product variants (WF_101…WF_1107).
**Spec:** all numbers below are written verbatim into the typed spec (`resources`, `variants`, `control_policies`, `initial_state`, `assumptions`).

---

## 1. Censoring (window edges)

| Category | Cases | Treatment |
|---|---|---|
| Complete (reach `/hbw/store`) | WF_101_30, WF_102_31, WF_1106_22 (3/18) | Used for routing/variant-mix estimation |
| Right-censored (cut at window end) | WF_104_21 (last event 43 s before end), WF_108_18 (41 s), WF_109_16 (0 s) | **Excluded** from routing/variant-mix estimation; included in arrival/service-time estimation |
| Left-censored (started before window) | none | — |
| Incomplete interior (stop mid-process, well inside window) | 12 cases (gaps to window end 175–2590 s) | **Not** truncation → modelled as early exits (scrap/abandonment) |

- Inferred first activity: `/hbw/unload`; terminal activity: `/hbw/store`.
- Initial WIP at window start: **0** (no case has events before t0).
- Variant mix (all 18 released cases): 6 variants × 2 cases (0.111 each) + 3 variants × 1 case (0.067 each). Spec uses share-of-released over the 15 non-censored cases: 0.1333 × 6 variants, 0.0667 × 3 variants.
- **Confidence flag:** only 3 complete cases exist; per-variant early-exit probabilities (0.5–1.0) rest on 1–2 cases each, and main sequences for WF_103/104/105/108/109/1107 are the longest observed *partial* sequences.

## 2. Resources (15 machines, all capacity 1)

| Class | Machines | Activities (observed instances) |
|---|---|---|
| hbw | hbw_1, hbw_2 | hbw_1: `/hbw/get_empty_bucket` (11), `/hbw/store` (3) · hbw_2: `/hbw/unload` (17), `/hbw/store_empty_bucket` (15) |
| vgr | vgr_1, vgr_2 | `/vgr/pick_up_and_transport` (55): vgr_1 × 37, vgr_2 × 18 |
| ov | ov_1, ov_2 | `/ov/burn` (13): ov_1 × 8, ov_2 × 5 · `/ov/temper` (5): ov_1 only |
| mm | mm_1, mm_2 | `/mm/mill` (6), `/mm/drill` (4), `/mm/deburr` (9), `/mm/transport_from_to` (2, mm_2 only) |
| sm | sm_1, sm_2 | `/sm/sort` (6), `/sm/transport` (9) |
| wt | wt_1, wt_2 | `/wt/pick_up_and_transport` (14): wt_1 × 8, wt_2 × 6 |
| pm | pm_1 | `/pm/punch_recesses` (2), `/pm/punch_ribbing` (2), `/pm/punch_gill` (1) |
| dm | dm_2 | `/dm/lower` (2), `/dm/cylindrical_drill` (2) |
| hw | hw_1 | `/hw/human_review` (14) |

**Machine-assignment rule (deterministic, not a random pool):** the executing machine's floor suffix follows the *previous* step's floor — verified 13/13 (`/ov/burn`), 6/6 (`/mm/mill`), 4/4 (`/mm/drill`), 9/9 (`/mm/deburr`), 6/6 (`/sm/sort`), 9/9 (`/sm/transport`), 14/14 (`/wt/pick_up_and_transport`). Exception: `/vgr/pick_up_and_transport` runs on **vgr_2 for its first occurrence in a case (16/16)** and on **vgr_1 for all later occurrences** (40/54 suffix matches; all 14 mismatches are vgr_2→vgr_1). The spec encodes this as fixed per-step resources.

## 3. Variant routings (9 variants)

All variants share the skeleton: `/hbw/unload` → `/vgr/pick_up_and_transport` → (bucket handling) → machining (ov/mm/sm/pm/wt) → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`. Differences are the machining block and bucket-handling order.

| Variant | p (released) | Steps | Completed | Early exit (prob, after step) |
|---|---|---|---|---|
| WF_101 | 0.1333 | 15 | 1/2 | 0.5 after 12 (`/hw/human_review`) |
| WF_102 | 0.1333 | 13 | 1/2 | 0.5 after 10 (`/hw/human_review`) |
| WF_103 | 0.1333 | 14* | 0/2 | 1.0: 0.5 after 13 (failed `/vgr/pick_up_and_transport`), 0.5 after 14 (`/hbw/get_empty_bucket`) |
| WF_104 | 0.0667 | 15* | 0/1 | 1.0 after 15 (failed `/vgr/pick_up_and_transport`) |
| WF_105 | 0.1333 | 12* | 0/2 | 1.0: 0.5 after 9 (failed `/vgr/pick_up_and_transport`), 0.5 after 12 (`/hw/human_review`) |
| WF_108 | 0.0667 | 13* | 0/1 | 1.0 after 13 (`/hbw/get_empty_bucket`) |
| WF_109 | 0.0667 | 14* | 0/1 | 1.0 after 14 (`/hbw/get_empty_bucket`) |
| WF_1106 | 0.1333 | 14 | 1/2 | 0.5 after 9 (failed `/vgr/pick_up_and_transport`) |
| WF_1107 | 0.1333 | 13* | 0/2 | 1.0: 0.5 after 3 (`/hbw/store_empty_bucket`), 0.5 after 13 (`/hbw/get_empty_bucket`) |

\* no complete case — longest observed partial sequence (low confidence).
Machining blocks: WF_101 = burn→temper→mill→deburr→sort; WF_102 = wt→drill→transport→lower; WF_103/109 = burn→temper→wt→mill→deburr→transport→punch (recesses/ribbing); WF_104 = burn→wt→mill→sort→deburr→transport→punch_gill; WF_105 = burn→wt→deburr→sort; WF_108 = burn→wt→drill→deburr→sort; WF_1106 = burn→wt→get_empty_bucket→transport_from_to→transport→cylindrical_drill; WF_1107 = burn→wt→drill→transport→punch_ribbing.

## 4. Control logic

### 4.1 Queue discipline (test_dispatching_rules, 44 decision points)
- **hbw: FIFO rejected** (55.9% agreement). Best rule: **activity priority** (97.1%): `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`. Dominant overtake: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (55 times). → model with `simpy.PriorityResource`.
- **vgr: FIFO** (100% over 10 decision points).
- All other classes: no contention at all (100% extraneous waiting) → FIFO.

### 4.2 Waiting-time decomposition (192 steps)
Overall mean wait 79.1 s, p90 139.4 s; shares: contention 20.2%, prioritization 15.4%, **extraneous 64.4%** (resource idle while case waits → hand-off/transport/release delay, not machine load). Hot spots: `/hbw/unload` mean 609 s (p90 1131 s), `/hbw/get_empty_bucket` mean 261 s, `/vgr/pick_up_and_transport` mean 26.4 s (45.6% contention).

### 4.3 Release control (detect_release_control)
Verdict: **open (bursty releases)** — no WIP cap (WIP at release 0–11, mean 5.5, CV 0.545; max WIP 12), no completion trigger (0% of releases within 30 s of a completion; chance 15.6%). Arrivals come in **7 bursts** of size 1–8 (mean 2.57; burst IAT mean 1.59 s, median 0.91 s) separated by **6 gaps** (mean 377.5 s, median 299.4 s, max 800 s). Model as burst/gap process — never a single exponential IAT.

### 4.4 Intra-case concurrency (detect_intra_case_concurrency)
0.72 overlapping steps/case overall (1.67 in completed cases); 50% of cases have overlap. Top pairs: `/hbw/store_empty_bucket`→`/ov/burn` (4×, mean overlap 38.7 s), `/hbw/store_empty_bucket`→`/vgr/pick_up_and_transport` (3×, 35.1 s), `/vgr/pick_up_and_transport`→`/hbw/get_empty_bucket` (2×, 26.5 s). Physically plausible: the next resource is requested while the previous machine still works. → these 3 pairs modelled as `concurrent_with_previous` in the spec.

### 4.5 Failures & retries (8 failed instances)
7× HTTP 418 (precondition not met) on `/vgr/pick_up_and_transport` (5) and `/hbw/store_empty_bucket` (2); 1× HTTP 401 (not authorised) on `/hbw/unload` (WF_108_18, right-censored). **No failed instance is re-attempted as a new instance of the same activity in the log.** Observed post-failure behaviour: the case either continues with the next workflow step (WF_109_15 and WF_103_30 continue to `/hbw/get_empty_bucket` after a failed `/vgr/pick_up_and_transport`) or the case ends at the failure (WF_103_29, WF_104_20, WF_1106_21, WF_105_22). Modelled as: on failure the case proceeds to its next step or terminates (early exit); no automatic retry loop. Failure probabilities are a service-time-phase concern.

### 4.6 Preemption
None observed — no instance is interrupted and resumed.

## 5. Initial state
`wip_at_start = 0`; no cases in progress at t0. Excluded from estimation (right-censored): WF_104_21, WF_108_18, WF_109_16.

## 6. Assumptions (recorded in spec `assumptions`)
1. 12 interior stops = early exits (scrap/abandonment), not truncation — all end 175–2590 s before window end.
2. Early-exit probabilities and partial-sequence routings are low confidence (1–2 cases per variant; only 3 complete cases total).
3. Machine choice is deterministic per step position (floor-suffix inheritance + vgr_2-first rule), encoded as fixed per-step resources.
4. hbw priority queue with learned order; vgr FIFO; all other classes FIFO (no contention observed).
5. Open, bursty release: burst/gap arrival process (burst size 1–8, mean 2.57; burst IAT mean 1.59 s; gap mean 377.5 s).
6. 3 concurrent (previous, next) step pairs modelled as intra-case concurrency.
7. No automatic retry after failure; case continues or terminates.
8. No preemption.

## 7. QUESTIONS FOR USER
1. **Early exits:** 12/18 cases stop mid-process without `/hbw/store` (e.g. after `/hw/human_review` or `/hbw/get_empty_bucket`). Are these scrap/rework-removed workpieces (model as early exits, as done), or is the log simply missing their later steps?
2. **Failure handling:** failed operations (418/401) are never re-attempted in the log, yet some cases continue after a failure. Is the retry done outside the logged workflow (e.g. manual re-dispatch not captured), or does the system genuinely proceed/terminate after a failure?
3. **hbw priority:** the learned order puts `/hbw/store` (finished-part storage) above `/hbw/unload` (new-part intake). Is this an intentional "finish before starting" policy, or an artefact of the small sample (34 decision points)?
4. **Bursty releases:** 7 bursts (up to 8 cases at once) with ~6-min gaps — is this batch release (e.g. a tray of workpieces released together), and should the burst size distribution be capped at 8?
5. **vgr_2-first rule:** the first `/vgr/pick_up_and_transport` of every case runs on vgr_2, later ones on vgr_1. Is vgr_2 the "intake" robot and vgr_1 the "process" robot (fixed roles), or is this a scheduling artefact?
6. **WF_104_20** has no `/hbw/unload` (starts directly with `/vgr/pick_up_and_transport`) — is its first step genuinely different, or was the unload logged under another case?
