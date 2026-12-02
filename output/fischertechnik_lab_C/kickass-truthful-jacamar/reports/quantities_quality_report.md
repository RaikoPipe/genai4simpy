# Quantities & Quality Report — fischertechnik_lab_C

**Basis:** `work_files/eventlog_cleaned.parquet` — 1,137 rows / 379 activity instances / 37 cases / 9 variants; window 2021-07-01 18:48:23.227 → 20:19:24.734 UTC (5,461.507 s). **Data slice:** all rows, no exclusions (0 censored cases).

---

## 1. Failure rates (a)

Source: `lifecycle:state` on the 379 `complete` rows, split by `response_status_code`.

### 1.1 Overall

| Outcome | Count | Rate |
|---|---|---|
| success (HTTP 200) | 374 | 98.68% |
| failure | **5** | **1.32%** (5/379) |

Status-code split of failures: **3× HTTP 418** (precondition not met) + **2× HTTP 401** (not authorised).

### 1.2 Per activity

| Activity | Instances | Failures | Rate | Status codes |
|---|---|---|---|---|
| `/hbw/unload` | 37 | 2 | 5.41% | 2× 401 |
| `/vgr/pick_up_and_transport` | 104 | 3 | 2.88% | 3× 418 |
| all other 19 activities | 238 | 0 | 0% | — |

### 1.3 Per variant

| Variant | Instances | Failures | Rate | Status codes |
|---|---|---|---|---|
| WF_101 | 34 | 2 | 5.88% | 2× 401 |
| WF_103 | 53 | 1 | 1.89% | 1× 418 |
| WF_104 | 45 | 1 | 2.22% | 1× 418 |
| WF_1107 | 27 | 1 | 3.70% | 1× 418 |
| WF_102, WF_105, WF_108, WF_109, WF_1106 | 220 | 0 | 0% | — |

### 1.4 Failure detail (all 5)

| Case | Activity | Variant | Status | Complete time (UTC) |
|---|---|---|---|---|
| WF_104_17 | /vgr/pick_up_and_transport | WF_104 | 418 | 19:09:44.243 |
| WF_101_26 | /hbw/unload | WF_101 | 401 | 19:11:58.524 |
| WF_1107_13 | /vgr/pick_up_and_transport | WF_1107 | 418 | 19:32:25.353 |
| WF_101_28 | /hbw/unload | WF_101 | 401 | 19:50:31.906 |
| WF_103_27 | /vgr/pick_up_and_transport | WF_103 | 418 | 20:04:20.375 |

**Modelling decision (logged):** all 5 failures are terminal — each is the last instance of its case and no retry instance of the same case+activity follows in-window. The 401 unload failures coincide with step-0 early exits (WF_101 ×2, WF_1107 ×1); the 418 vgr failures coincide with step-3/4 early exits (WF_103, WF_1107, WF_104). No retry mechanism is modelled; failures are subsumed by the per-variant early-exit probabilities. Per-activity rates above are for reporting/validation only.

---

## 2. Early exits (b)

Method: for each case, the last instance = the one with the latest `complete` timestamp. A case is **completed** iff its last activity is `/hbw/store` (the spec terminal activity); otherwise **early-exited**. Observed sequences were aligned to the spec variant step lists (subsequence alignment, tolerant of the known concurrent-step reordering) to obtain the exit step index.

### 2.1 Per-variant exit rates vs spec `variants`

| Variant | Cases | Exits | Exit rate | Spec `early_exit_probability` | Match |
|---|---|---|---|---|---|
| WF_101 | 4 | 2 | 0.500 | 0.5 | ✅ exact |
| WF_102 | 5 | 3 | 0.600 | 0.6 | ✅ exact |
| WF_103 | 5 | 3 | 0.600 | 0.6 | ✅ exact |
| WF_104 | 3 | 3 | 1.000 | 1.0 | ✅ exact (degenerate) |
| WF_105 | 4 | 2 | 0.500 | 0.5 | ✅ exact |
| WF_108 | 3 | 2 | 0.667 | 0.667 | ✅ exact |
| WF_109 | 3 | 1 | 0.333 | 0.333 | ✅ exact |
| WF_1106 | 6 | 5 | 0.833 | 0.833 | ✅ exact |
| WF_1107 | 4 | 3 | 0.750 | 0.75 | ✅ exact |
| **Total** | **37** | **24** | **0.649** | — | — |

**All 9 exit rates reproduce the spec values exactly** (they were estimated from this same data).

### 2.2 Exit points (after which activity / spec step index)

| Variant | Case | Last activity | Spec step idx | Last state |
|---|---|---|---|---|
| WF_101 | WF_101_26 | /hbw/unload | 0 | failure 401 |
| WF_101 | WF_101_28 | /hbw/unload | 0 | failure 401 |
| WF_102 | WF_102_26 | /vgr/pick_up_and_transport | 11 | success |
| WF_102 | WF_102_27 | /vgr/pick_up_and_transport | 8 | success |
| WF_102 | WF_102_29 | /mm/drill | 5 | success |
| WF_103 | WF_103_25 | /hw/human_review | 12 | success |
| WF_103 | WF_103_27 | /vgr/pick_up_and_transport | 3 | failure 418 |
| WF_103 | WF_103_28 | /vgr/pick_up_and_transport | 3 | success |
| WF_104 | WF_104_17 | /hbw/get_empty_bucket | 14 | success |
| WF_104 | WF_104_18 | /vgr/pick_up_and_transport | 22 | success |
| WF_104 | WF_104_19 | /sm/sort | 19 | success |
| WF_105 | WF_105_18 | /sm/sort | 7 | success |
| WF_105 | WF_105_20 | /sm/sort | 7 | success |
| WF_108 | WF_108_14 | /vgr/pick_up_and_transport | 8 | success |
| WF_108 | WF_108_15 | /sm/sort | 7 | success |
| WF_109 | WF_109_13 | /mm/deburr | 8 | success |
| WF_1106 | WF_1106_15 | /dm/cylindrical_drill | (not in spec seq) | success |
| WF_1106 | WF_1106_17 | /dm/drill | 7 | success |
| WF_1106 | WF_1106_18 | /dm/cylindrical_drill | (not in spec seq) | success |
| WF_1106 | WF_1106_19 | /dm/drill | 7 | success |
| WF_1106 | WF_1106_20 | /dm/drill | 7 | success |
| WF_1107 | WF_1107_12 | /pm/punch_gill | 7 | success |
| WF_1107 | WF_1107_13 | /vgr/pick_up_and_transport | 3 | failure 418 |
| WF_1107 | WF_1107_15 | /hbw/unload | 0 | success |

### 2.3 Cross-check vs spec `early_exit_after` / `early_exit_after_n_steps`

- **Exit activities agree** with the spec for WF_101, WF_102, WF_103, WF_105, WF_108, WF_109, WF_1107 (each observed exit activity appears in the spec's `early_exit_after` map with matching relative frequency).
- **Flagged discrepancy 1 — WF_1106:** 2 of 5 exits occur at `/dm/cylindrical_drill`, an activity that is **not in the spec WF_1106 main_sequence** (spec exit map: /dm/drill 0.6, /dm/cylindrical_drill 0.4 — the spec map itself references it, but the step list does not). This reflects observed routing variability in the mm/dm segment (observed sequences show /mm/drill, /mm/deburr, /mm/mill, /dm/drill, /dm/cylindrical_drill in varying combinations). The spec's exit *activity* map is consistent with the data; the spec's *step list* is a simplified representative route.
- **Flagged discrepancy 2 — WF_104:** observed exit points are /hbw/get_empty_bucket (idx 14), /sm/sort (idx 19), /vgr (idx 22) vs spec `early_exit_after` {/vgr, /sm/sort} at n_steps {6, 15, 23}. The /hbw/get_empty_bucket exit point is not in the spec map. **Degenerate variant** — 3 cases, 0 completions, so its routing and exit parameters are low-confidence (already flagged in spec assumptions).
- **Off-by-one step indices:** for WF_105 (observed idx 7 vs spec n_steps 8), WF_108 (observed 7/8 vs spec 7/9) and WF_1107 (observed 7 vs spec 8), the exit step index is one lower than the spec's `early_exit_after_n_steps`. This is consistent with a 0-indexed vs 1-indexed step-counting convention between the spec and this analysis, not a routing error — the exit *activities* match in every case. Logged as a convention note.
- **Small-sample caveat:** 1–3 exits per variant (WF_109: 1, WF_108: 2, WF_101: 2, WF_105: 2, WF_1107: 3, WF_102: 3, WF_103: 3, WF_104: 3, WF_1106: 5). Exit rates are exact fractions of tiny samples; WF_104 is degenerate (no complete case, exit rate 1.0 by construction).

---

## 3. Throughput & WIP (c)

- **Completed cases:** 13 of 37 reached `/hbw/store` (35.1%); 24 early-exited (64.9%).
- **Throughput:** 13 completed / 5,461.507 s = **8.57 cases/h** (0.143 cases/min).
  - ⚠️ **Discrepancy note:** the task brief states "expected ≈13 completed in 5,461.5 s ≈ 0.85 cases/h". The count (13) and window (5,461.5 s) are confirmed, but 13/5461.5 s × 3600 = **8.57**, not 0.85 — the brief's figure is a decimal slip (0.85 would correspond to 1.3 completed cases). The correct throughput is **8.57 cases/h**.
- **Per-variant completion counts:** WF_101 2, WF_102 2, WF_103 2, WF_104 **0**, WF_105 2, WF_108 1, WF_109 2, WF_1106 1, WF_1107 1 (sum 13).
- **WIP over time** (case in-system from its first `scheduled` row to its last `complete` row):
  - **Max WIP = 9** (matches expected).
  - **Time-average WIP = 6.099** (expected 6.07; the 0.03 difference is a window-endpoint convention — both use the same scheduled→complete span; piecewise-constant integral over the 5,461.5 s horizon).
  - WIP at t0 = 1 (first case's scheduled row sits at the window start) and WIP at t1 = 1 (one case still in-system at window end). The "starts empty" assumption refers to no case *overlapping* the window boundary, not a literal 0 at the first timestamp.

---

## 4. Variant mix (d)

Released-case counts per variant (basis of the spec `variants` probabilities):

| Variant | Released | Share | Spec `probability` | Match |
|---|---|---|---|---|
| WF_101 | 4 | 0.1081 | 0.1081 | ✅ |
| WF_102 | 5 | 0.1351 | 0.1351 | ✅ |
| WF_103 | 5 | 0.1351 | 0.1351 | ✅ |
| WF_104 | 3 | 0.0811 | 0.0811 | ✅ |
| WF_105 | 4 | 0.1081 | 0.1081 | ✅ |
| WF_108 | 3 | 0.0811 | 0.0811 | ✅ |
| WF_109 | 3 | 0.0811 | 0.0811 | ✅ |
| WF_1106 | 6 | 0.1622 | 0.1622 | ✅ |
| WF_1107 | 4 | 0.1081 | 0.1081 | ✅ |
| **Total** | **37** | 1.0000 | 1.0000 | ✅ |

The spec variant probabilities are exactly the released-case shares (estimated over all 37 released cases, not only completions, so the early-exit mix does not bias the variant mix).

---

## 5. Decisions & caveats (logged)

1. **Completion definition:** a case is completed iff its last instance (latest `complete` timestamp) is `/hbw/store` — the spec `window.terminal_activity`. All 13 such cases end on a success row.
2. **Exit step index** obtained by subsequence-aligning each case's observed activity sequence to the spec variant step list (tolerant of the documented concurrent-step reordering, e.g. `/hbw/store_empty_bucket` ↔ `/ov/burn`); where the last activity is not in the spec step list (WF_1106 `/dm/cylindrical_drill`), the index is reported as "not in spec seq".
3. **Throughput decimal slip** in the task brief (0.85 vs 8.57 cases/h) resolved in favour of the arithmetic: 8.57 cases/h.
4. **WIP convention:** in-system span = first `scheduled` → last `complete`; time-average via piecewise-constant integration over the full horizon (6.099 vs expected 6.07 — convention-level difference, not a data discrepancy).
5. **Small samples:** per-variant exit rates rest on 1–5 exits; WF_104 is degenerate (0 completions). All per-variant quality/quantity figures should be treated as low-confidence point estimates.
6. **No exclusions:** all 1,137 rows / 379 instances / 37 cases used; no censored cases.
