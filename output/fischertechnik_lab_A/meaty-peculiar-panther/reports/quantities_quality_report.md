# Quantities & Quality Report — Fischertechnik Lab A (Phase 4, Agent 3)

**Data basis:** `eventlog_cleaned.parquet` — 576 rows, 192 activity instances (start rows used for all statistics), 18 cases, 9 variants. Duration rule: `operation_end_time − time:timestamp` on the `start` row. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are **retained** per the binding plan. All 11 quantity rows and 19 workpiece_size rows are on successful (inProgress→success) instances; no failed attempt carries a quantity/size parameter.

---

## 1. `quantity` (holes/punches; 11/192 instances, 33/576 rows)

### 1.1 Per-activity value distribution

| Activity | Resource | n | Values observed | Per-value counts |
|---|---|---|---|---|
| `/mm/drill` | mm_1, mm_2 (pooled) | 4 | 4, 6 | 6×3, 4×1 |
| `/dm/cylindrical_drill` | dm_2 | 2 | 4 | 4×2 |
| `/pm/punch_recesses` | pm_1 | 2 | 6 | 6×2 |
| `/pm/punch_gill` | pm_1 | 1 | 8 | 8×1 |
| `/pm/punch_ribbing` | pm_1 | 2 | 6, 10 | 6×1, 10×1 |

Overall value counts: 6×6, 4×3, 8×1, 10×1.

**Finding:** quantity is effectively **deterministic per activity** in this sample — 4 of 5 activities show a single value (or a single value per variant), and the only multi-value activities (`/mm/drill`, `/pm/punch_ribbing`) have n ≤ 4. No stochastic distribution is fitted; per-value samples are too sparse to separate. Recommended model treatment: fixed quantity per activity (drill-family 4–6, punch_recesses 6, punch_gill 8, punch_ribbing 6–10), flagged for revisit if more data becomes available.

### 1.2 Duration dependence (quantity vs processing time)

| Activity | quantity | n | mean (s) | std (s) | min–max (s) |
|---|---|---|---|---|---|
| `/mm/drill` | 4 | 1 | 5.281 | — | 5.281–5.281 |
| `/mm/drill` | 6 | 3 | 17.495 | 2.967 | 15.515–20.906 |
| `/dm/cylindrical_drill` | 4 | 2 | 23.992 | 2.861 | 21.969–26.015 |
| `/pm/punch_recesses` | 6 | 2 | 23.641 | 0.265 | 23.453–23.828 |
| `/pm/punch_gill` | 8 | 1 | 27.484 | — | 27.484–27.484 |
| `/pm/punch_ribbing` | 6 | 1 | 23.562 | — | 23.562–23.562 |
| `/pm/punch_ribbing` | 10 | 1 | 31.219 | — | 31.219–31.219 |

Pooled drill-family (`/mm/drill` + `/dm/cylindrical_drill`, n=6): mean 17.76 s at quantity 4 (n=3) vs 17.49 s at quantity 6 (n=3); **corr(quantity, dur) = −0.020**. The apparent "quantity 4 is faster" signal is entirely the single 5.28 s `/mm/drill` observation (WF_108_17), which is an outlier within `/mm/drill` (other 6-hole drills: 15.5–20.9 s).

**Finding:** **no verified duration dependence on quantity.** The raw correlation across all 11 rows (0.584) is an artifact of mixing activities with different base times. Per the plan, durations are pooled within activity (as done in E1) and the quantity dependence is noted as **unverified**.

---

## 2. `workpiece_size`

### 2.1 At `/ov/burn` — categorical, deterministic per variant (lookup, no distribution)

13 burn instances (ov_1 + ov_2 pooled), each variant maps to exactly one size:

| Variant | Size | n |
|---|---|---|
| WF_101 | regular | 2 |
| WF_102 | middle | 1 |
| WF_103 | large | 2 |
| WF_104 | maxi | 2 |
| WF_105 | regular | 2 |
| WF_108 | maxi | 1 |
| WF_109 | regular | 1 |
| WF_1106 | middle | 1 |
| WF_1107 | large | 1 |

**Finding:** deterministic variant→size mapping confirmed (1 unique size per variant). Model as a **lookup table**, no distribution.

Burn duration by size (pooled ov_1+ov_2):

| Size | n | mean (s) | std (s) | min–max (s) |
|---|---|---|---|---|
| regular | 5 | 23.547 | 2.712 | 21.422–26.563 |
| middle | 2 | 29.369 | 3.500 | 26.894–31.844 |
| large | 3 | 33.301 | 2.920 | 31.562–36.672 |
| maxi | 3 | 38.500 | 2.842 | 36.859–41.782 |

Duration increases **monotonically** with size (~+5 s per size step) with small within-size spread. This is a candidate **size-dependent duration modifier** at `/ov/burn` — flagged for the modeling stage (the E1 pooled burn distribution remains the base estimate).

### 2.2 At drill steps — numeric diameter (30/40/50/60)

6 instances with a diameter (`/mm/drill` n=4, `/dm/cylindrical_drill` n=2; `/dm/lower` n=2 has **no** diameter parameter):

| Diameter | n | mean (s) | min–max (s) |
|---|---|---|---|
| 30 | 3 | 12.286 | 5.281–16.063 |
| 40 | 1 | 20.906 | 20.906 |
| 50 | 1 | 21.969 | 21.969 |
| 60 | 1 | 26.015 | 26.015 |

**corr(diameter, dur) = 0.815** — a positive trend, but per-value samples are n ≤ 3 and confounded with quantity (30 mm rows are quantity 4/6 on `/mm/drill`; 50/60 mm rows are quantity 4 on `/dm/cylindrical_drill`, which has a higher base time). **Finding:** too sparse to separate diameter from activity/quantity effects → **pooled within activity** (per E1) and the diameter dependence is noted as **unverified**.

---

## 3. Reference parameters (not stochastic model inputs)

- **`temper_intensity`** (5/192 instances, all `/ov/temper` on ov_1): constant `ov_1_temper_high` in all 5 observations; durations 51.453–51.610 s (mean 51.537, std 0.056). No variation → no duration-dependence test possible. Recorded for reference only.
- **`burn_workpiece_thickness`** (13/192, all `/ov/burn`): thin 28.57 s (n=8) vs thick 32.67 s (n=5). The ~4 s gap is **confounded with size** (thickness is not independent of the variant→size mapping, e.g. all 3 maxi burns are thin except one thick; regular spans both). No independent effect can be established → **not modelled**; reference only.
- **Skipped per plan:** `hbw_slot`, `use_nfc`, `start_position`, `end_position` (deterministic routing/position data); `sorting_machine_ejection_position` (already specified stochastic uniform over {1,2,3} — no extraction).

---

## 4. Quality

**No quality extraction.** The log contains **no defect, rework, scrap, or quality columns** (confirmed against the column mapping report and the cleaned 22-column schema). Quality is not modelled.

---

## 5. Summary of modelling-relevant findings (recorded in spec `assumptions`)

1. `quantity` deterministic per activity in-sample; no stochastic distribution; per-value samples too sparse (n ≤ 4).
2. No verified duration dependence on `quantity` (pooled drill-family corr = −0.020; the 5.28 s outlier drives the raw signal).
3. Burn `workpiece_size` = deterministic variant→size lookup (9 variants → regular/middle/large/maxi).
4. Burn duration increases monotonically with size (23.5 → 29.4 → 33.3 → 38.5 s) — candidate size modifier, flagged for modeling stage.
5. `burn_workpiece_thickness` confounded with size; no independent effect; reference only.
6. Drill diameter shows a positive trend (corr 0.815, n=6) but is confounded with activity/quantity; pooled within activity, dependence unverified.
7. `temper_intensity` constant (`ov_1_temper_high`, n=5); reference only.
8. No quality columns → no quality model.
9. Skipped parameters: `hbw_slot`, `use_nfc`, `start_position`, `end_position`, `sorting_machine_ejection_position` (already specified).

---

## 6. QUESTIONS FOR USER

*(Autonomous mode — each answered from data evidence / binding plan; logged for review.)*

1. **Should `quantity` be modelled as a stochastic distribution per activity?**
   → **No.** 4 of 5 activities show a single value in-sample and the multi-value ones have n ≤ 4; the plan's sparsity rule applies. Model as fixed per-activity values (drill-family 4–6, punch_recesses 6, punch_gill 8, punch_ribbing 6–10), flagged for revisit.

2. **Does `quantity` drive drill/punch duration?**
   → **Unverified — not modelled.** Pooled drill-family means are nearly identical at quantity 4 vs 6 (17.76 vs 17.49 s); the only "fast" quantity-4 observation (5.28 s) is a single outlier. Per plan: pool within activity and note the unverified dependence.

3. **Should burn duration be split by `workpiece_size` (regular/middle/large/maxi)?**
   → **Flagged, not decided here.** The monotonic +5 s/step trend with small within-size spread is real in-sample, but the E1 pooled burn distribution is the binding base estimate; the size modifier is recorded as an assumption for the modeling stage to adopt or reject.

4. **Should drill duration be split by diameter (30/40/50/60)?**
   → **No — pooled within activity.** n ≤ 3 per diameter and confounded with activity base time and quantity; dependence noted as unverified per plan.

5. **Should `burn_workpiece_thickness` (thin/thick) be a duration modifier?**
   → **No.** Confounded with the variant→size mapping; no independent effect can be isolated from 13 observations. Reference only.

6. **Is `temper_intensity` stochastic?**
   → **No.** Constant `ov_1_temper_high` in all 5 observations; reference only.
