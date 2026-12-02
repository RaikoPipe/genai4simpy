# Quantities & Quality Report — fischertechnik_lab_A (luminous-cordial-zebra)

**Phase 4, task E3.** Data: `work_files/eventlog_cleaned.parquet` (576 rows = 192 instances × 3 lifecycle rows scheduled/start/complete; 18 cases, 9 variants). The `parameters` column is a **Python-repr string** (not JSON — parse with `ast.literal_eval`, shape `{'value': None, 'children': [(key, value), ...]}`); it was parsed into typed columns on the `start` row of each instance. Parameters are identical across the 3 lifecycle rows of every instance (verified: 0 of 192 event_ids inconsistent).

> **Revision note (re-verification pass):** this rewrite corrects several errors in the previous version: quantity value counts (6 occurred 6×, not 5×; std 1.79, not 1.83), thickness counts (thin 8 / thick 5, not 7/6) and per-variant thickness for WF_103 (thin) and WF_1106 (thick), the swapped drill case labels for WF_1106_21/22, the human_review instance count (14 instances / 42 rows, not 42 instances), and the distinct position-label count (21, not 19). All numbers below were re-computed directly from the parquet file.

## 1. Parameter Parsing

| Parsed column | Source key | Present on (activity → n instances) |
|---|---|---|
| `start_position` | `parameter_start_position` | 114 instances across 12 activities (absent on hbw/hw/ov steps) |
| `end_position` | `parameter_end_position` | 114 instances across 12 activities |
| `quantity` | `parameter_quantity` | 11 instances: `/mm/drill` (4), `/dm/cylindrical_drill` (2), `/pm/punch_gill` (1), `/pm/punch_recesses` (2), `/pm/punch_ribbing` (2) |
| `workpiece_size` | `parameter_burn_workpiece_size` | 19 instances: `/ov/burn` (13, categorical), `/mm/drill` (4, numeric), `/dm/cylindrical_drill` (2, numeric) |
| `workpiece_thickness` | `parameter_burn_workpiece_thickness` | 13 instances: `/ov/burn` only |
| `hbw_slot` | `parameter_hbw_slot` | 46 instances: `/hbw/*` (32× `hbw_2_automatic_pos`, 14× `hbw_1_automatic_pos`) |
| `use_nfc` | `parameter_use_nfc` | 52 instances: 46× `true`, 6× `false` (the 6 `false` are all `/sm/sort`) |
| `temper_intensity` | `parameter_temper_intensity` | 5 instances: `/ov/temper` only |
| `ejection_position` | `parameter_sorting_machine_ejection_position` | 6 instances: `/sm/sort` only |

`/hw/human_review` (14 instances, 42 rows) carries an empty parameter dict — no parameters to parse. All other 178 instances parsed successfully (100% of non-empty dicts).

## 2. `parameter_quantity` — NOT constant (contradicts the "1 workpiece per batch" expectation)

`quantity` is present **only** on drill and punch activities (11 instances) and **varies**:

| Activity | Values (per case) | n | min | max |
|---|---|---|---|---|
| `/mm/drill` | 6 (WF_102_31), 4 (WF_108_17), 6 (WF_1107_16), 6 (WF_102_32) | 4 | 4 | 6 |
| `/dm/cylindrical_drill` | 4 (WF_1106_21), 4 (WF_1106_22) | 2 | 4 | 4 |
| `/pm/punch_gill` | 8 (WF_104_20) | 1 | 8 | 8 |
| `/pm/punch_recesses` | 6 (WF_103_29), 6 (WF_103_30) | 2 | 6 | 6 |
| `/pm/punch_ribbing` | 10 (WF_1107_16), 6 (WF_109_15) | 2 | 6 | 10 |

- Overall: n = 11, raw values [4, 4, 4, 6, 6, 6, 6, 6, 6, 8, 10]; value counts {4: 3, 6: 6, 8: 1, 10: 1}; min 4, max 10, mean 6.0, std 1.79 (sample, ddof=1).
- **Not constant** → not deterministic. Also not constant per case: WF_1107_16 has drill quantity 6 and punch_ribbing quantity 10 in the same case, so quantity is an **activity-level** parameter.
- Interpretation: number of holes drilled / punches made per workpiece (a count of sub-operations), not a batch size.
- **Modelling decision:** model as a per-activity discrete distribution (samples above). Low-n flag: `/pm/punch_gill` n=1, `/dm/cylindrical_drill` n=2, `/pm/punch_recesses` n=2 — point estimates only, no fit.

## 3. `parameter_burn_workpiece_size` — context-dependent (split by activity)

### 3a. At `/ov/burn` — categorical, DETERMINISTIC per variant (confirmed)

13 burn instances; each variant maps to exactly one size (nunique = 1 for all 9 variants, **no variant has conflicting values across cases**):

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

→ Deterministic variant → size mapping; no distribution needed. (Confidence: WF_102, WF_108, WF_109, WF_1106, WF_1107 rest on a single burn instance each.)

### 3b. At drill steps — NUMERIC (hole diameter, mm), varies

| Activity | Sample set | n | min | max | mean | std (sample) |
|---|---|---|---|---|---|---|
| `/mm/drill` | [30, 30, 30, 40] | 4 | 30 | 40 | 32.5 | 5.0 |
| `/dm/cylindrical_drill` | [50, 60] | 2 | 50 | 60 | 55.0 | 7.07 |

- Pooled across both drill activities: n = 6, raw values [30, 30, 30, 40, 50, 60], min 30, max 60, mean 40.0, std 12.65 (sample).
- Per-case detail: `/mm/drill` — WF_102_31: 30, WF_108_17: 30, WF_1107_16: 40, WF_102_32: 30; `/dm/cylindrical_drill` — WF_1106_21: 60, WF_1106_22: 50.
- Not deterministic per variant: WF_1106 shows 60 (WF_1106_21) and 50 (WF_1106_22) at `/dm/cylindrical_drill`.
- **Sample sets extracted for distribution fitting (E5).** Low-n flag: n=4 and n=2; fits will be low-confidence.

## 4. `parameter_burn_workpiece_thickness` — NOT globally constant; deterministic per variant

13 instances (all `/ov/burn`): thin × 8, thick × 5. Not constant overall, but **deterministic per variant** (nunique = 1 for all 9 variants):

| Variant | Thickness | n |
|---|---|---|
| WF_101 | thin | 2 |
| WF_102 | thin | 1 |
| WF_103 | thin | 2 |
| WF_104 | thin | 2 |
| WF_105 | thick | 2 |
| WF_108 | thick | 1 |
| WF_109 | thin | 1 |
| WF_1106 | thick | 1 |
| WF_1107 | thick | 1 |

→ Model as a deterministic variant attribute (paired with the size mapping in 3a), not a distribution.

## 5. `parameter_sorting_machine_ejection_position` — uniform assumption CONFIRMED

6 instances (all `/sm/sort`), observed frequencies:

| Position | Count | Share |
|---|---|---|
| 1 | 2 | 1/3 |
| 2 | 2 | 1/3 |
| 3 | 2 | 1/3 |

Perfectly uniform over {1, 2, 3} — validates the existing spec assumption ("Sorting ejection position is stochastic: uniform over {1,2,3}"). No spec change needed. (Small n = 6; uniformity is consistent with, not statistically proven by, the data.)

## 6. Other parameters — parsed for completeness, not fitted

- `start_position` / `end_position`: 21 distinct position labels in the union (18 distinct start positions, 15 distinct end positions; e.g. `mm_1_initial_pos`, `sm_1_lb_1_pos`, `hbw_1_waiting_platform_pos`); deterministic per activity step in the observed routes. No simulation role identified beyond routing (already captured in `variants` steps).
- `hbw_slot`: deterministic per hbw resource (`hbw_2_automatic_pos` on hbw_2 steps, 32×; `hbw_1_automatic_pos` on hbw_1 steps, 14×).
- `use_nfc`: 46× true / 6× false; the only `false` values are on `/sm/sort`. No simulation role identified.
- `temper_intensity`: **constant** — all 5 `/ov/temper` instances use `ov_1_temper_high`. Deterministic; no distribution needed.

## 7. Findings recorded in spec

Recorded in `assumptions` (with a correction entry superseding the earlier draft entries): quantity is a varying per-activity count (raw values listed); burn size variant→size mapping (9 variants, no conflicts); thickness variant→thickness mapping (not globally constant); drill-step numeric size sample sets; temper intensity constant; ejection position uniformity confirmed.

## 8. Quality notes

- Parsing: 100% of non-empty parameter dicts parsed; 14 instances (`/hw/human_review`) legitimately empty.
- Consistency: parameters identical across the scheduled/start/complete rows of every instance (0 mismatches of 192).
- Types: `quantity` and drill `workpiece_size` arrive as strings in the log (cast to int/float); `ejection_position` arrives as float (1.0/2.0/3.0).
- No yield/scrap/defect columns exist in the log — quality is limited to the 8 failure events (handled by E4), so no yield statistics are reported here.
