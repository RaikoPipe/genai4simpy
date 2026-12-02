# Topology & Control-Logic Report — Fischertechnik Lab Event Log

**Window:** 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (T = 3183.2 s ≈ 53 min)
**Volume:** 576 rows = 192 activity instances × 3 lifecycle rows (scheduled/start/complete); 18 cases, 9 variants, 20 activities, 15 resources.
**Outcomes:** 184 success, 8 failure (7× HTTP 418, 1× HTTP 401).

---

## 1. Resources

15 concrete machines, all capacity 1. Suffix `_1`/`_2` = the two shop-floor instances of a machine class.

| Resource | Class | Capacity | Activities observed | Instances |
|---|---|---|---|---|
| hbw_1 | hbw | 1 | /hbw/get_empty_bucket, /hbw/store | 14 |
| hbw_2 | hbw | 1 | /hbw/unload, /hbw/store_empty_bucket | 32 |
| vgr_1 | vgr | 1 | /vgr/pick_up_and_transport | 37 |
| vgr_2 | vgr | 1 | /vgr/pick_up_and_transport | 18 |
| wt_1 | wt | 1 | /wt/pick_up_and_transport | 8 |
| wt_2 | wt | 1 | /wt/pick_up_and_transport | 6 |
| mm_1 | mm | 1 | /mm/mill, /mm/deburr, /mm/drill | 14 |
| mm_2 | mm | 1 | /mm/drill, /mm/deburr, /mm/mill, /mm/transport_from_to | 7 |
| ov_1 | ov | 1 | /ov/burn, /ov/temper | 13 |
| ov_2 | ov | 1 | /ov/burn | 5 |
| sm_1 | sm | 1 | /sm/sort, /sm/transport | 9 |
| sm_2 | sm | 1 | /sm/sort, /sm/transport | 6 |
| pm_1 | pm | 1 | /pm/punch_recesses, /pm/punch_gill, /pm/punch_ribbing | 5 |
| dm_2 | dm | 1 | /dm/lower, /dm/cylindrical_drill | 4 |
| hw_1 | hw | 1 | /hw/human_review | 14 |

**Routing notes:**
- `hbw` is split by function: **hbw_2** = raw-material side (unload, store_empty_bucket); **hbw_1** = finished-product side (get_empty_bucket, store). A case touches both.
- `vgr` (vision-guided robot) is the dominant mover: 55 instances, the first pick always on **vgr_2**, subsequent picks on **vgr_1**.
- `mm`, `ov`, `sm`, `wt` are parallel-machine classes (both `_1` and `_2` used); `pm`, `dm`, `hw` are single machines.
- `/hw/human_review` (hw_1) is the only human-resource activity.

---

## 2. Product Variants & Routings

9 variants (`process_model_id`), 1:1 with case. **Only 3/18 cases are complete** (reach terminal `/hbw/store`), so per-variant sequences and early-exit probabilities are **low confidence** (thin sample). Main sequences below are from complete cases where available, else the longest observed partial sequence.

| Variant | Share | Steps | Terminal reached | Main sequence (activity → resource) |
|---|---|---|---|---|
| WF_101 | 0.133 | 15 | yes (1/2) | unload→hbw_2, vgr_pick→vgr_2, store_empty_bucket→hbw_2, vgr_pick→vgr_1, burn→ov_1, temper→ov_1, mill→mm_1, deburr→mm_1, sort→sm_1, vgr_pick→vgr_1, human_review→hw_1, vgr_pick→vgr_1, get_empty_bucket→hbw_1, vgr_pick→vgr_1, store→hbw_1 |
| WF_102 | 0.133 | 13 | yes (1/2) | unload→hbw_2, vgr_pick→vgr_2, wt_pick→wt_2, drill→mm_2, transport→sm_2, lower→dm_2, store_empty_bucket→hbw_2, vgr_pick→vgr_1, human_review→hw_1, vgr_pick→vgr_1, get_empty_bucket→hbw_1, vgr_pick→vgr_1, store→hbw_1 |
| WF_103 | 0.133 | 14 | no (0/2) | unload, vgr_pick, store_empty_bucket, vgr_pick, burn, temper, wt_pick, mill, deburr, transport, punch_recesses, vgr_pick, human_review, get_empty_bucket |
| WF_104 | 0.067 | 15 | no (0/1) | vgr_pick, store_empty_bucket, burn, wt_pick, mill, sort, vgr_pick, vgr_pick, wt_pick, deburr, transport, punch_gill, vgr_pick, human_review, get_empty_bucket |
| WF_105 | 0.133 | 12 | no (0/2) | unload, vgr_pick, store_empty_bucket, vgr_pick, burn, wt_pick, deburr, sort, vgr_pick, human_review, get_empty_bucket, vgr_pick |
| WF_108 | 0.067 | 13 | no (0/1) | unload, vgr_pick, store_empty_bucket, burn, wt_pick, drill, deburr, sort, vgr_pick, vgr_pick, human_review, vgr_pick, get_empty_bucket |
| WF_109 | 0.067 | 14 | no (0/1) | unload, vgr_pick, store_empty_bucket, vgr_pick, burn, temper, wt_pick, mill, deburr, transport, punch_ribbing, vgr_pick, human_review, get_empty_bucket |
| WF_1106 | 0.133 | 14 | yes (1/2) | unload, vgr_pick, burn, wt_pick, get_empty_bucket, transport_from_to, transport, cylindrical_drill, vgr_pick, human_review, vgr_pick, get_empty_bucket, vgr_pick, store |
| WF_1107 | 0.133 | 13 | no (0/2) | unload, vgr_pick, store_empty_bucket, vgr_pick, burn, wt_pick, drill, transport, punch_ribbing, vgr_pick, human_review, vgr_pick, get_empty_bucket |

**Common skeleton:** `unload (hbw_2) → vgr pick (vgr_2) → [variant-specific machining on mm/ov/sm/pm/dm/wt] → vgr pick (vgr_1) → human_review (hw_1) → vgr pick (vgr_1) → get_empty_bucket (hbw_1) → vgr pick (vgr_1) → store (hbw_1)`. The variant-specific middle block (mill/temper vs drill/lower vs punch_* vs cylindrical_drill) is what differentiates the 9 models.

**Early exits / routing branches:**
- No variant has a *probabilistic* branch in the data — every observed case of a variant follows the same main sequence. The "branches" are **early terminations**, not skipped optional steps.
- Early-exit points (where a case stops without reaching `/hbw/store`): after `human_review` (WF_101, WF_102), after a `vgr_pick` failure (WF_103, WF_104, WF_1106), after `get_empty_bucket` (WF_103, WF_108, WF_109, WF_1107), after `store_empty_bucket` (WF_1107).
- **Caveat:** several "early exits" stop at non-scrap points (e.g. WF_1107_17 after only 3 steps; WF_105_21 after a successful pick). Combined with the fact that the 8 failures are transient HTTP errors (not quality scrap), these are more plausibly **missing data / incomplete log capture** than true scrap. See open questions.

---

## 3. Censoring Summary

- **Initial WIP at window start = 0** (no left-censored cases).
- **Right-censored (cut by window end):** 3 cases — WF_104_21, WF_108_18, WF_109_16. Excluded from routing/variant-mix estimation.
- **Incomplete-interior (end inside window, no terminal activity):** 12 cases. Per the binding `detect_censoring`/`discover_variant_routings` evidence these are modelled as **early exits** (not truncation). Physical caveat noted above.
- **Complete:** 3 cases (WF_101_30, WF_102_31, WF_1106_22) — the only basis for confirmed full routings.

---

## 4. Control Logic

### 4.1 Queue discipline (per resource class)

| Class | FIFO agr. | Best rule | Best agr. | Decision |
|---|---|---|---|---|
| **hbw** | 0.559 | **activity_priority** | **0.971** | **PRIORITY** (FIFO rejected) |
| **vgr** | 1.000 | FIFO | 1.000 | FIFO |
| dm, hw, mm, ov, pm, sm, wt | — | — | — | FIFO (no contention; waiting occurs while resource idle) |

- **hbw priority order (learned, leave-one-out):** `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`.
- **Evidence:** 34 hbw decision points; top overtaking = `store_empty_bucket` chosen over waiting `unload` (55×). The pooled result is driven almost entirely by **hbw_2** (55 FIFO violations) vs **hbw_1** (1 violation) — this may be a per-machine behaviour of hbw_2 rather than a system-wide policy.
- **vgr:** 10 decision points, 100% FIFO, no overtakes.

### 4.2 Waiting-time decomposition (why cases wait)

Overall mean wait 79.1 s (p90 139.4 s). Share of waiting by cause:

| Class | n | mean wait | contention | prioritization | extraneous (idle) |
|---|---|---|---|---|---|
| hbw | 46 | 289.0 s | 0.181 | 0.176 | **0.643** |
| vgr | 55 | 26.4 s | 0.456 | 0.000 | 0.544 |
| mm | 21 | 6.2 s | 0.000 | 0.000 | 1.000 |
| ov | 18 | 6.2 s | 0.000 | 0.000 | 1.000 |
| wt | 14 | 5.5 s | 0.000 | 0.000 | 1.000 |
| hw | 14 | 3.9 s | 0.000 | 0.000 | 1.000 |
| pm | 5 | 3.2 s | 0.000 | 0.000 | 1.000 |
| sm | 15 | 2.7 s | 0.000 | 0.000 | 1.000 |
| dm | 4 | 4.1 s | 0.000 | 0.000 | 1.000 |

- **hbw** is the bottleneck: 64% of its waiting happens while the machine is *idle* (hand-off / transport / release delay, not queueing); 18% is contention, 18% is prioritization (the priority rule overtaking).
- **vgr** has the only real contention (46%) — it is the shared mover.
- All other classes: 100% extraneous → they are never the bottleneck; waiting is upstream release/hand-off delay.

### 4.3 Release control (arrival process)

- **Verdict: OPEN with BURSTY releases** (no WIP cap, no completion-triggered release).
- 18 releases; max WIP 12, time-avg WIP 7.09. WIP at release: mean 5.5 (min 0, max 11) — no cap.
- Completion-triggered release: 0% of releases within 5 s / 30 s of a completion (lift 0.0) → **not** completion-triggered.
- **Two-regime arrival:** 7 bursts (sizes 8, 1, 1, 2, 2, 3, 1). Burst IAT mean **1.59 s** (within-burst spacing); gap IAT mean **377.5 s** (between bursts). Model a burst/gap process, **not** the mixed mean IAT (134 s).

### 4.4 Intra-case concurrency

- 50% of cases have ≥1 overlapping step; 6.8% of steps overlap; 1.67 overlapping steps per completed case → **material**. The next step is requested before the previous releases its resource.
- **Concurrent (previous ∥ next) pairs modelled:**
  1. `/hbw/store_empty_bucket` ∥ `/ov/burn` (4×, mean overlap 38.7 s)
  2. `/hbw/store_empty_bucket` ∥ `/vgr/pick_up_and_transport` (3×, 35.1 s)
  3. `/vgr/pick_up_and_transport` ∥ `/hbw/get_empty_bucket` (2×, 26.5 s)
  4. `/hbw/store_empty_bucket` ∥ `/wt/pick_up_and_transport` (1×, 30.1 s)
  5. `/hbw/get_empty_bucket` ∥ `/mm/transport_from_to` (1×, 31.2 s)
- Physically plausible: a follow-up resource is called while the machine still works (e.g. burn is queued on ov while the empty bucket is still being stored on hbw_2).

---

## 5. Failure & Retry Behaviour

**8 failures: 7× HTTP 418 (precondition not met), 1× HTTP 401 (not authorised).**

| Case | Failed activity @ resource | Code | What happens next |
|---|---|---|---|
| WF_103_29 | /hbw/store_empty_bucket @ hbw_2 | 418 | continues → next vgr_pick (skips the failed store) |
| WF_103_29 | /vgr/pick_up_and_transport @ vgr_1 | 418 | **case ends** (no retry) |
| WF_103_30 | /vgr/pick_up_and_transport @ vgr_1 | 418 | continues → get_empty_bucket |
| WF_104_20 | /vgr/pick_up_and_transport @ vgr_1 | 418 | **case ends** (no retry) |
| WF_105_22 | /hbw/store_empty_bucket @ hbw_2 | 418 | continues → next vgr_pick |
| WF_108_18 | /hbw/unload @ hbw_2 | 401 | **case ends** (no retry) |
| WF_109_15 | /vgr/pick_up_and_transport @ vgr_1 | 418 | continues → get_empty_bucket |
| WF_1106_21 | /vgr/pick_up_and_transport @ vgr_1 | 418 | **case ends** (no retry) |

**Key finding — retries do NOT appear as re-instances of the same activity in this dataset.** After a failure the case either (a) **continues, skipping the failed step**, or (b) **terminates**. There is no observed "same activity, new instance" retry. The spec captures the termination behaviour via `early_exit_probability`; the "continue/skip" behaviour is not explicitly modelled (open question).

**The multiple `/vgr/pick_up_and_transport` instances per case (up to 5) are legitimate repeated routing steps** (the workpiece is moved between machines at different stages), **not** retries of a failed pick.

---

## 6. Open Questions

**QUESTIONS FOR USER**

1. **Early exits vs missing data:** 12/18 cases end inside the window without reaching `/hbw/store`, and several stop at non-scrap points (e.g. WF_1107_17 after 3 steps, WF_105_21 after a successful pick). The 8 failures are transient HTTP errors (418/401), not quality scrap. Are these cases genuinely **scrap/abandoned**, or is the log **incomplete** (later steps not captured)? This determines whether `early_exit_probability` should be high (as currently modelled) or near-zero.

2. **Failure handling / retries:** The context states "a retry of a failed operation appears as a new activity instance of the same case," but the data shows **no** same-activity re-instances after a failure — cases either skip the failed step or terminate. Should the model (a) retry the failed activity, (b) skip it and continue, or (c) terminate? What is the intended retry policy for 418 vs 401?

3. **hbw priority — system-wide or per-machine?** The activity-priority dispatching (FIFO rejected, 56% vs 97%) is driven almost entirely by **hbw_2** (55 FIFO violations) while **hbw_1** is near-FIFO (1 violation). Is the priority rule a system-wide hbw policy, or specific to hbw_2? Should hbw_1 be modelled as FIFO?

4. **Arrival process:** Releases are bursty (7 bursts, within-burst IAT ~1.6 s, between-burst gap ~377 s). Is the burst structure a real scheduling behaviour (e.g. batch release) to be modelled, or an artifact of the short 53-min window? What is the intended inter-arrival distribution for a longer horizon?

5. **Variant mix:** Only 3/18 cases are complete, so per-variant routing/early-exit estimates are low confidence. Is the 9-variant mix (≈0.133 each, WF_104/108/109 ≈0.067) representative, or should variants be pooled for estimation?
