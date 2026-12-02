# Quantities & Quality Report — fischertechnik_lab_B (gifted-electronic-owl)

**Data:** `work_files/eventlog_cleaned.parquet` (1,383 rows; lifecycle layout; 38 cases, 461 activity instances, 9 variants, 20 activities, 15 single-capacity machines). Window 2021-06-30 15:24:34 → 17:03:37 UTC (~99 min). All numbers below computed directly from the cleaned log (pandas); spec values verified against them.

## 1. Quantities — SKIPPED (explicit)

**No quantity / batch-size columns exist in the log.** Each `case` (e.g. `WF_101_13`) is exactly one workpiece; there is no batch, lot, or quantity field in the raw or cleaned schema (column mapping report §2). Quantity extraction is therefore skipped by design, per the extraction plan. The simulation models one workpiece per case.

## 2. Variant shares (verified)

Counts of the 38 cases by `process_model_id`; shares match the spec `variants.probability` values exactly:

| Variant | n | Share (observed) | Spec | Match |
|---|---|---|---|---|
| WF_101 | 6 | 0.1579 | 0.1579 | ✓ |
| WF_102 | 5 | 0.1316 | 0.1316 | ✓ |
| WF_103 | 5 | 0.1316 | 0.1316 | ✓ |
| WF_104 | 5 | 0.1316 | 0.1316 | ✓ |
| WF_105 | 4 | 0.1053 | 0.1053 | ✓ |
| WF_108 | 3 | 0.0789 | 0.0789 | ✓ |
| WF_109 | 4 | 0.1053 | 0.1053 | ✓ |
| WF_1106 | 4 | 0.1053 | 0.1053 | ✓ |
| WF_1107 | 2 | 0.0526 | 0.0526 | ✓ |

Small-sample caveat: n = 2–6 per variant; shares are point estimates from a single 99-min window.

## 3. Early-exit (rejection) probabilities

**Overall: 24 of 38 cases (0.6316) exit early** — they end inside the window without reaching the terminal activity `/hbw/store`. 21 of the 24 exit immediately after a **successful** step (quality-gate rejection/scrap); 3 exit after a **failed** step that was never retried (WF_102_16 after a 418 on `/vgr/pick_up_and_transport`; WF_104_9 and WF_102_17 after a 401 on `/hbw/unload`). The dominant exit point is after successful `/hw/human_review` (15 of 24), confirming the human review as the main quality gate.

Per-variant probabilities and exit points (exit point = last activity of the case; probabilities match the spec `early_exit_probability` / `early_exit_after` exactly):

| Variant | n | Early exits | p (observed) | Spec p | Exit points (count) | Spec exit points |
|---|---|---|---|---|---|---|
| WF_101 | 6 | 4 | 0.667 | 0.667 | /hw/human_review (3), /vgr/pick_up_and_transport (1) | same ✓ |
| WF_102 | 5 | 3 | 0.600 | 0.6 | /hw/human_review (1), /vgr/pick_up_and_transport (1), /hbw/unload (1) | same ✓ |
| WF_103 | 5 | 5 | 1.000 | 1.0 | /hw/human_review (4), /ov/burn (1) | same ✓ |
| WF_104 | 5 | 3 | 0.600 | 0.6 | /hw/human_review (1), /hbw/store_empty_bucket (1)*, /hbw/unload (1) | /hw/human_review, /ov/burn, /hbw/unload ✓* |
| WF_105 | 4 | 2 | 0.500 | 0.5 | /sm/sort (2) | /sm/sort ✓ |
| WF_108 | 3 | 1 | 0.333 | 0.333 | /hw/human_review (1) | same ✓ |
| WF_109 | 4 | 4 | 1.000 | 1.0 | /hw/human_review (4) | same ✓ |
| WF_1106 | 4 | 2 | 0.500 | 0.5 | /hw/human_review (1), /dm/cylindrical_drill (1) | same ✓ |
| WF_1107 | 2 | 0 | 0.000 | 0.0 | — | same ✓ |

\* WF_104_7's last logged step is `/hbw/store_empty_bucket`, which ran **concurrently** with `/ov/burn` (both scheduled 15:34:11); the spec attributes the exit to `/ov/burn`, the process step of that stage. This is a reasonable modelling choice (the bucket step is a concurrent housekeeping step, not a process gate) and is kept as-is.

Notes:
- WF_103 and WF_109 have **no complete case** in the window (p = 1.0 with n = 5 and n = 4 respectively); their post-review tails are inferred from sibling variants (existing spec assumption).
- The spec's `early_exit_after_n_steps` keys use a mixed counting convention (0-indexed for the unload exits, 1-indexed elsewhere, e.g. WF_102 "0" = exit at step 1, WF_101 "12" = exit at step 12). The unambiguous `early_exit_after` activity mapping matches the data in all 24 cases; the n_steps keys are off-by-one in places but do not affect probabilities. (Variants section is owned by another agent; flagged here only.)
- WF_102's spec step list omits `/hbw/store_empty_bucket`, yet 4 of 5 observed WF_102 cases contain it (concurrent with `/ov/burn`; WF_102_14 has two). Flagged for the variants owner; does not affect the quality statistics above.

## 4. Failure probabilities per activity

**Overall: 9 failures / 461 instances = 0.0195** (95% Wilson CI [0.0103, 0.0367]). Breakdown: 7× HTTP 418 (precondition not met), 2× HTTP 401 (not authorised). **7 cases** are affected (the extraction plan said 6 — corrected here): WF_102_15, WF_102_16, WF_102_17, WF_104_8, WF_104_9, WF_109_6, WF_1107_7 (per-case probability of ≥1 failure: 7/38 = 0.184).

Per-activity counts and rates (n = instances of the activity; 95% Wilson CI):

| Activity | n | Failures | Rate | 95% CI |
|---|---|---|---|---|
| /wt/pick_up_and_transport | 41 | 4 | 0.0976 | [0.0386, 0.2255] |
| /hbw/unload | 38 | 2 | 0.0526 | [0.0146, 0.1729] |
| /hbw/store_empty_bucket | 37 | 2 | 0.0541 | [0.0150, 0.1770] |
| /vgr/pick_up_and_transport | 127 | 1 | 0.0079 | [0.0014, 0.0433] |
| /ov/burn | 33 | 0 | 0 | upper 0.1043 |
| /hw/human_review | 30 | 0 | 0 | upper 0.1135 |
| /mm/deburr | 25 | 0 | 0 | upper 0.1332 |
| /sm/transport | 21 | 0 | 0 | upper 0.1546 |
| /mm/mill | 19 | 0 | 0 | upper 0.1682 |
| /sm/sort | 16 | 0 | 0 | upper 0.1936 |
| /hbw/get_empty_bucket | 15 | 0 | 0 | upper 0.2039 |
| /hbw/store | 14 | 0 | 0 | upper 0.2153 |
| /ov/temper | 14 | 0 | 0 | upper 0.2153 |
| /mm/drill | 7 | 0 | 0 | upper 0.3543 |
| /pm/punch_recesses | 5 | 0 | 0 | upper 0.4345 |
| /pm/punch_ribbing | 5 | 0 | 0 | upper 0.4345 |
| /dm/cylindrical_drill | 4 | 0 | 0 | upper 0.4899 |
| /dm/lower | 4 | 0 | 0 | upper 0.4899 |
| /mm/transport_from_to | 3 | 0 | 0 | upper 0.5615 |
| /pm/punch_gill | 3 | 0 | 0 | upper 0.5615 |

**Small-sample caveat:** with 9 failures in 461 instances, per-activity rates are very noisy (CI widths span an order of magnitude). Following the extraction plan, activities with 0–1 observed failures (all except the three above) use the **conservative pooled rate 0.0195 (≈ 0.02)** as the modelled per-attempt failure probability; the three activities with ≥2 failures keep their observed rates (0.0976, 0.0526, 0.0541). The pooled rate is conservative for /vgr (observed 0.0079) and for all zero-failure activities (observed 0).

Failures by resource: hbw_2 ×4 (2× 418 store_empty_bucket, 2× 401 unload), wt_1 ×4 (all 418 pick_up_and_transport), vgr_1 ×1 (418). No failures on any `_2` machine other than hbw_2, and none on ov/mm/sm/dm/pm/hw — consistent with the 418s being precondition/positioning errors on the transport and bucket-handling steps rather than machine faults.

## 5. Retry behaviour (model validation, not a fitted parameter)

Confirmed: **a retry is a new `identifier:id` instance of the same case, same activity, same resource, re-entering the resource queue** (new `scheduled` row after the failed `complete` row).

- **4 of 9 failures were retried**, all on `/wt/pick_up_and_transport` at wt_1:
  - WF_104_8: 3 consecutive attempts (fail 418 → fail 418 → success), retries scheduled 6.0 s and 66.1 s after the preceding failed completion;
  - WF_109_6: fail → success, retry scheduled 11.0 s later;
  - WF_1107_7: fail → success, retry scheduled 16.1 s later.
  - Observed retry scheduling delay: 6–66 s (mean ≈ 25 s). No fixed retry delay is evident; the delay is consistent with operator re-dispatch.
- **5 of 9 failures were NOT retried:**
  - 2× `/hbw/store_empty_bucket` (418, hbw_2, WF_102_15 and WF_104_8): concurrent bucket step — the case simply continued without it (the workpiece path was unaffected);
  - 2× `/hbw/unload` (401, hbw_2, WF_104_9 and WF_102_17): case abandoned at entry (these are 2 of the 3 early exits ending on a failed step);
  - 1× `/vgr/pick_up_and_transport` (418, vgr_1, WF_102_16): case abandoned (3rd early exit ending on a failed step).
- All repeated (case, activity, resource) triples that are not retries are legitimate repeated steps of the variant routing (e.g. multiple `/vgr/pick_up_and_transport` steps per case) and all succeeded.

**Modelling implication:** the retry model (failure → new instance of same activity on same resource, re-enters queue) is validated by the data. Retry is not automatic for every failure: 401s at `/hbw/unload` and the un-retried 418s lead to case abandonment (scrap at entry). A reasonable model: retry on 418 for process/transport steps (observed 4/4 for wt_1 pick_up_and_transport), abandon on 401 at unload, and drop un-retried concurrent bucket-step failures.

## 6. Assumptions recorded (this agent)

1. One workpiece per case; no quantity/batch dimension exists in the log, so quantity extraction is skipped.
2. Early exits after a successful step (21 of 24, dominantly after `/hw/human_review`) are quality-gate rejections/scrap, not window truncation; 3 early exits end on an un-retried failed step (401 at unload ×2, 418 at vgr ×1) and are treated as case abandonment.
3. Per-attempt failure probability: observed rates for /wt/pick_up_and_transport (0.0976), /hbw/unload (0.0526), /hbw/store_empty_bucket (0.0541); conservative pooled rate 0.0195 for all other activities (0–1 observed failures, 95% Wilson CIs are wide).
4. Retry = new instance of the same activity on the same resource, re-entering the queue; observed retry scheduling delay 6–66 s (no fixed delay fitted); 401 at /hbw/unload and un-retried 418s lead to case abandonment rather than retry.
5. WF_104_7's exit is attributed to the /ov/burn stage (its last logged step, /hbw/store_empty_bucket, ran concurrently with /ov/burn), matching the spec.

## 7. Discrepancies / flags for other agents

- Extraction plan said "6 cases affected" by failures; the data shows **7** (see §4).
- Spec `variants` WF_102 step list omits `/hbw/store_empty_bucket`, which 4 of 5 observed WF_102 cases contain (concurrent with `/ov/burn`).
- Spec `early_exit_after_n_steps` keys use a mixed 0-/1-indexed counting convention (probabilities and exit activities are correct).

## QUESTIONS FOR USER

None — all items were resolvable from the log. Best assumptions made: pooled failure rate 0.0195 for sparse activities; un-retried failures modelled as case abandonment (scrap); WF_104_7 exit attributed to the /ov/burn stage.
