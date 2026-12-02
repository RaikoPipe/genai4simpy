# Quantities & Quality Report — fischertechnik_lab_C (run: sturdy-friendly-marten)

## 1. Scope

Per extraction plan §4: **quantities are skipped** (no quantity columns); **quality** is extracted from the single quality column `human_workstation_green_button_pressed` on `/hw/human_review` instances, to calibrate the WF_104 rework branch probability.

Data basis: `work_files/eventlog_cleaned.parquet` (1,137 rows, 379 instances, 37 cases, window 2021-07-01 18:48:23 → 20:19:24 UTC).

## 2. Quantities — SKIPPED (explicit)

**No quantity columns exist in the log.** The 12 cleaned columns contain no batch/quantity field; each case (`case`, e.g. `WF_108_14`) is a single workpiece processed end-to-end. There is therefore no quantity statistic (batch size, pieces per case, yield per batch) to extract. The simulation models one workpiece per case; no quantity parameter is needed.

## 3. Quality — Human Review Pass Rate

### 3.1 Flag semantics

- `human_workstation_green_button_pressed` ∈ {1.0, 0.0}, present on all 3 lifecycle rows of each `/hw/human_review` instance and **constant within an instance** (verified: 0 of 17 instances have more than one distinct value across rows).
- 1.0 = green button pressed = **accept**; 0.0 = **reject** (per extraction plan).

### 3.2 Pass rate (point estimate)

| Metric | Value |
|---|---|
| `/hw/human_review` instances | 17 (across 17 distinct cases, 9 variants) |
| Accepted (flag = 1.0) | 15 |
| Rejected (flag = 0.0) | 2 |
| **Pass rate** | **15/17 = 0.8824** |
| Wilson 95% CI (pass) | [0.6566, 0.9671] |
| **Rework branch probability** | **2/17 = 0.1176** |
| Wilson 95% CI (rework) | [0.0329, 0.3434] |

Rejected instances: `WF_103_25` (19:25:36) and `WF_104_18` (19:30:27).

Per-variant breakdown (small n, for context only — not used for calibration): WF_101 2/2, WF_102 3/3, WF_103 2/3, WF_104 1/2, WF_105 2/2, WF_108 1/1, WF_109 2/2, WF_1106 1/1, WF_1107 1/1.

### 3.3 Cross-check against observed rework loops

- **WF_104_18 (flag = 0.0)** — the only case in the log with a **second `/ov/burn`** (2 burns total, 23 steps). After the rejected review it re-enters the rework loop exactly as specified in the WF_104 variant: `vgr_2 → store_empty_bucket[hbw_2] → burn[ov_2] → wt_2 → mill[mm_2] → sort[sm_2] → vgr_2 → vgr_1 → vgr_1` (spec steps 15–23). This is the observed rework loop.
- **WF_104_17 (flag = 1.0)** — took the normal post-review path (`get_empty_bucket[hbw_1] → vgr_1`), i.e. the accept branch, and later failed at `/vgr/pick_up_and_transport` (scrap; unrelated to review).
- **No case re-enters `/hw/human_review`** (max 1 review per case, verified) → the rework loop does **not** re-review; it exits after the second burn cycle.
- **WF_103_25 (flag = 0.0)** — the case ends at the review step (early exit, success-ending). WF_103 has no rework loop in its variant definition, so the rejected workpiece was simply removed from the line. This is consistent with the existing early-exit model (early exit after `/hw/human_review` is already in the WF_103 early-exit table) and requires no new parameter.
- All 15 accepted cases proceed to the normal post-review steps (get_empty_bucket / vgr transport / store) — no accepted case re-enters processing.

**Cross-check conclusion:** the flag and the observed routing agree 17/17 — every rejection is followed by the rework loop (WF_104) or early exit (WF_103), every acceptance by the normal continuation. The flag is a valid proxy for the review outcome.

### 3.4 Calibration of the WF_104 rework branch

- **Rework branch probability after human review: p_rework = 2/17 = 0.1176** (accept = 0.8824).
- The WF_104-only reject rate is 1/2 = 0.5, but n = 2 is far too small to use alone (95% CI ≈ [0.03, 0.97]); the **pooled estimate over all 17 reviews** is used, assuming the review outcome distribution is variant-independent (no evidence of variant-specific review behaviour in the data; the two rejections occur in two different variants).
- **Caveat (per plan):** no WF_104 case completes within the window — WF_104_17 ends in scrap at vgr after the accept branch, and WF_104_18's rework loop is observed through its final step (`vgr_1`, 23rd step) but the case never reaches `/hbw/store`. The **loop exit after the second burn cycle is inferred** from the variant's step list, not observed end-to-end.

## 4. Parameters for the Simulation Spec

| Parameter | Value | Source | n |
|---|---|---|---|
| Human review pass rate (accept) | 0.8824 | `human_workstation_green_button_pressed` on `/hw/human_review` | 17 |
| WF_104 rework branch probability (reject → rework loop) | 0.1176 | same, pooled over all variants | 17 |
| Rework loop re-review | none (loop exits after 2nd burn cycle) | observed sequences | 1 |

## 5. Assumptions & Notes

1. Quantities skipped: no quantity columns; one workpiece per case (binding requirement, stated explicitly in §2).
2. Flag constant within instance (verified on all 3 lifecycle rows) → one outcome per review.
3. Pooled pass rate used for the WF_104 branch because the WF_104-only sample (n = 2) is too small; variant-independence of review outcomes is assumed (no contradicting evidence).
4. WF_103 rejection → early exit (workpiece removed), consistent with the existing WF_103 early-exit-after-`/hw/human_review` parameter; no new parameter introduced.
5. The 5 failed instances (3× vgr_1, 2× hbw_2) are transport/handling failures, not quality rejections — they are handled by the per-activity failure probabilities, not by the review branch.
6. Small-sample caveat: with n = 17 the rework probability CI is wide ([0.033, 0.343]); the point estimate 0.1176 is the best available calibration.
