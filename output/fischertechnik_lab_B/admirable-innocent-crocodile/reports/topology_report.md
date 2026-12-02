# Topology Report — Fischertechnik Lab B

**Window:** 2021-06-30 15:24:34.013 → 17:03:37.726 UTC (T = 5943.7 s)
**Cases:** 38 released · **Activity instances:** 461 · **Activities:** 20 · **Resources:** 15 · **Variants:** 9
**Outcomes:** 452 success / 9 failure (kept as real factory behavior)

---

## 1. Censoring & Window Edges

| Item | Value |
|---|---|
| First activity (case start) | `/hbw/unload` |
| Terminal activity (case completion) | `/hw/human_review` |
| Complete cases | 30 |
| Right-censored (cut by window end) | 0 |
| Left-censored (started before window) | 0 |
| Initial WIP at window start | 0 |
| Interior-incomplete cases | 8 |

The 8 interior-incomplete cases split into two groups:

**Failure-terminated (truncation artifacts — excluded from estimation, per context rule "exclude only cases that terminate immediately after a failure with no recovery"):**
- `WF_102_16` — ends on `/vgr/pick_up_and_transport` **failure** (vgr_1), no recovery
- `WF_102_17` — single `/hbw/unload` **failure** (hbw_2), no recovery
- `WF_104_9` — single `/hbw/unload` **failure** (hbw_2), no recovery

**Success-terminated (real early exits — scrap/abandonment, modelled):**
- `WF_103_14` — stops after `/ov/burn` (5 steps)
- `WF_104_7` — stops after `/ov/burn` (4 steps)
- `WF_105_10`, `WF_105_11` — stop after `/sm/sort` (8 steps)
- `WF_1106_9` — stops after `/dm/cylindrical_drill` (8 steps)

> **Terminal-activity decision:** the draft tool defaulted to `/hbw/store` as terminal, but the context file states the storage step (`get_empty_bucket → store`) is **conditional/optional**. The true last *mandatory* activity is `/hw/human_review`. All routing/censoring evidence was therefore computed with `terminal=/hw/human_review` (30 complete, 8 interior-incomplete). This is logged as a context-file override.

---

## 2. Resources (15, all capacity 1)

| Resource | Class | Activities served | Notes |
|---|---|---|---|
| hbw_1 | hbw | `/hbw/store`, `/hbw/get_empty_bucket`, (2nd `/hbw/store_empty_bucket`) | priority queue |
| hbw_2 | hbw | `/hbw/unload`, `/hbw/store_empty_bucket` | priority queue |
| vgr_1 | vgr | `/vgr/pick_up_and_transport` | FIFO |
| vgr_2 | vgr | `/vgr/pick_up_and_transport` | FIFO |
| ov_1 | ov | `/ov/burn`, `/ov/temper` | |
| ov_2 | ov | `/ov/burn` | |
| wt_1 | wt | `/wt/pick_up_and_transport` | |
| wt_2 | wt | `/wt/pick_up_and_transport` | |
| mm_1 | mm | `/mm/mill`, `/mm/deburr`, `/mm/transport_from_to` | |
| mm_2 | mm | `/mm/drill`, `/mm/deburr`, `/mm/mill`, `/mm/transport_from_to` | |
| sm_1 | sm | `/sm/sort`, `/sm/transport` | |
| sm_2 | sm | `/sm/sort`, `/sm/transport` | |
| dm_2 | dm | `/dm/lower`, `/dm/cylindrical_drill` | |
| pm_1 | pm | `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` | |
| hw_1 | hw | `/hw/human_review` | gated by green-button flag |

Two-resource classes (hbw, vgr, ov, wt, mm, sm) route to a concrete resource per observed share (see `resources_by_step` in the spec).

---

## 3. Variant Routing (9 variants)

Variant mix from all 38 released cases; sequences & step presence from the 30 complete cases.

| Variant | Share | Main sequence (mandatory core) | Optional / alternative steps | Early exit |
|---|---|---|---|---|
| WF_101 | 0.158 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → **human_review** | storage block (get_empty_bucket→vgr→vgr→store) p≈0.5 | none |
| WF_102 | 0.132 | unload → vgr → store_empty_bucket → wt → drill → sm/transport → dm/lower → vgr → **human_review** | `/ov/burn` p≈0.67; 2nd `store_empty_bucket` p≈0.33; storage block p≈0.67 | none (2 failure cases excluded) |
| WF_103 | 0.132 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm/transport → punch_recesses → vgr → **human_review** | — | p=0.2 after `/ov/burn` (5 steps) |
| WF_104 | 0.132 | unload → vgr → store_empty_bucket → wt → mill → sort → vgr → vgr → wt → deburr → sm/transport → punch_gill → vgr → **human_review** | `/ov/burn` p≈0.67; storage block p≈0.67 | p=0.25 after `/ov/burn` (4 steps) |
| WF_105 | 0.105 | unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → **human_review** | storage block p=1.0 (both complete) | p=0.5 after `/sm/sort` (8 steps) |
| WF_108 | 0.079 | unload → vgr → store_empty_bucket → wt → drill → deburr → sort → vgr → vgr → **human_review** | `/ov/burn` p≈0.67; storage block p≈0.67 | none |
| WF_109 | 0.105 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm/transport → punch_ribbing → vgr → **human_review** | — | none |
| WF_1106 | 0.105 | unload → vgr → store_empty_bucket → burn → wt → **mm-branch** → sm/transport → cylindrical_drill → vgr → **human_review** | mm-branch: deburr / mill / transport_from_to (1 each, p≈0.33); storage block p≈0.67 | p=0.25 after `/dm/cylindrical_drill` (8 steps) |
| WF_1107 | 0.053 | unload → vgr → store_empty_bucket → vgr → burn → wt → **mm-branch** → sm/transport → **pm-branch** → vgr → **human_review** | mm-branch: transport_from_to / mill (p=0.5); pm-branch: punch_ribbing / punch_recesses (p=0.5); storage block p=1.0 | none |

**Common skeleton:** every variant starts `unload → vgr → store_empty_bucket` and ends `… → vgr → human_review`, with an optional trailing storage block `get_empty_bucket → vgr → vgr → store`. The middle is variant-specific (burn/temper, mill/drill/deburr, sort/transport, punch, dm operations).

**Non-deterministic routing captured** (per context rule "capture ALL observed variants as separate sub-types"): the mm-branch in WF_1106 (3-way) and WF_1107 (2-way), the pm-branch in WF_1107 (2-way), and the optional `/ov/burn` in WF_102/WF_104/WF_108 are all modelled as alternative/optional steps with observed probabilities.

---

## 4. Control Logic

### 4.1 Queue discipline (source: `test_dispatching_rules`, 87 decision points)

| Class | FIFO | Best rule | Verdict |
|---|---|---|---|
| **hbw** | 50% | **case_age 98.5%** (≡ activity_priority 97%) | **FIFO rejected** → priority queue |
| **vgr** | 100% | FIFO | FIFO |

- **hbw is NOT FIFO.** Later-enabled steps overtake earlier ones (top overtake: `/hbw/store_empty_bucket` over `/hbw/unload`, 110×). Modelled as `simpy.PriorityResource` with learned activity order:
  `[/hbw/store, /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload]`
  (case_age and activity_priority are equivalent here; the activity order is the implementable form).
- **vgr is FIFO** (100% agreement, 21 decision points).

### 4.2 Waiting-time causes (source: `decompose_waiting_times`, 461 steps)

| Class | n | mean wait | p90 | contention | prioritization | extraneous |
|---|---|---|---|---|---|---|
| **hbw** | 104 | 144.8 s | 525.3 s | 27.5% | **28.3%** | 44.2% |
| **vgr** | 127 | 23.0 s | 65.0 s | 49.5% | 0% | 50.5% |
| all others | 230 | < 6 s | < 7 s | 0% | 0% | 100% |

- **hbw** is the dominant bottleneck: 28% of its waiting is *prioritization* (overtaking) — consistent with the non-FIFO finding — plus 28% contention and 44% extraneous (hand-off/release).
- **vgr** waiting is half contention (FIFO queueing), half extraneous.
- All other classes wait < 6 s and 100% of that is extraneous (hand-off/transport, not resource saturation).

### 4.3 Release control (source: `detect_release_control`, 38 releases)

- **Verdict: open (bursty releases).** No WIP cap, no completion-triggered release (lift 0.86 within 5 s, 1.39 within 30 s — not significant).
- Arrivals come in **14 bursts**: mean burst size **2.71**, burst IAT mean **2.44 s** (cv 0.98), gap IAT mean **394.67 s** (cv 0.91). Max WIP 9, time-avg WIP 5.91.
- Model a two-regime arrival process (burst + gap), not the mixed mean IAT.

### 4.4 Intra-case concurrency (source: `detect_intra_case_concurrency`)

1.57 overlapping steps per completed case (68% of cases have ≥1 overlap). The next step is requested before the previous one releases its resource. Modelled concurrent (previous, next) pairs:

| previous → next | cases | mean overlap |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 12 | 34.5 s |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 11 | 25.3 s |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 6 | 31.4 s |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 5 | 20.7 s |

Physically plausible: the follow-up resource (burn / next vgr / empty bucket) is called while the machine still works. These are modelled as concurrent SimPy processes, not a strictly sequential chain.

### 4.5 Failure / rework (context rule: retry-on-same-resource with a delay)

9 failures kept: `wt_1` ×4, `hbw_2` ×4, `vgr_1` ×1. Observed retries on the same resource:
- `/wt/pick_up_and_transport` retried on `wt_1` (WF_104_8 ×2, WF_1107_7 ×1, WF_109_6 ×1)
- Failure rates & retry delays to be fitted in Phase 3.

---

## 5. Initial State

- **WIP at window start: 0** (no cases in progress).
- **Excluded from estimation** (failure-terminated truncation artifacts): `WF_102_16`, `WF_102_17`, `WF_104_9`.

---

## 6. Open Questions / Decisions Logged

1. **Terminal activity = `/hw/human_review`, not `/hbw/store`.** The draft tool defaulted to `/hbw/store`; the context file says the storage step is conditional/optional, so the last *mandatory* step is `human_review`. **Chosen answer: `/hw/human_review`** (context-file override, logged).
2. **3 failure-terminated cases excluded as truncation artifacts** (WF_102_16, WF_102_17, WF_104_9) per the context rule; the 5 success-terminated interior cases are real early exits. **Chosen answer: exclude the 3 failure cases, model the 5 success cases as early exits** (context-file override, logged).
3. **hbw queue is priority, not FIFO** (case_age 98.5% vs FIFO 50%). **Chosen answer: priority queue** with order [store, get_empty_bucket, store_empty_bucket, unload] (tool evidence, binding).
4. **Release is open + bursty** (no WIP cap / completion trigger). **Chosen answer: two-regime burst/gap arrival process** (tool evidence, binding).
5. **Intra-case concurrency** on 4 (prev,next) pairs. **Chosen answer: model as concurrent processes** (tool evidence, binding).
6. **Failure/rework = retry-on-same-resource with delay.** Rates/delays deferred to Phase 3 (context rule).
