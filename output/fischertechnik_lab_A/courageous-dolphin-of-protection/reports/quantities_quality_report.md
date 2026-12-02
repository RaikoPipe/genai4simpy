# Quantities & Quality Report — Fischertechnik Lab A (Phase 4, Extraction C)

**Source:** `work_files/eventlog_cleaned.parquet` (576 rows × 23 cols; 192 activity instances × 3 lifecycle rows; 18 cases; 20 activities). All statistics below are computed on **start rows** (one per instance); consistency across the 3 lifecycle rows of each instance was verified (0 instances with conflicting values).

---

## 1. `quantity` (parameter_quantity)

### 1.1 Coverage — differs from extraction-plan expectation

The extraction plan expected quantity on entry/exit handling (/hbw/unload, /hbw/store). **It is not there.** Quantity is present on exactly **11 of 192 instances (33/576 rows)**, exclusively on the 5 drilling/punching activities, with **100% coverage** of those instances:

| Activity | Instances | Quantity values |
|---|---|---|
| /mm/drill | 4 | 6, 6, 4, 6 |
| /dm/cylindrical_drill | 2 | 4, 4 |
| /pm/punch_recesses | 2 | 6, 6 |
| /pm/punch_ribbing | 2 | 10, 6 |
| /pm/punch_gill | 1 | 8 |

Value counts (instance level): 4×3, 6×5, 8×1, 10×1. The `current_task` text confirms the semantics: quantity = **number of holes drilled / punches made** (e.g. "drilling 6 holes in size 30", "punching it for 10 times in the ribbing pattern").

### 1.2 Determinism — deterministic per variant × activity

Quantity is **constant across all cases of a variant** for every variant×activity pair (no within-variant variability; no distribution to fit):

| Variant | Activity | Quantity | n (cases) |
|---|---|---|---|
| WF_102 | /mm/drill | **6** | 2 (WF_102_31, WF_102_32) |
| WF_108 | /mm/drill | **4** | 1 (WF_108_17) |
| WF_1107 | /mm/drill | **6** | 1 (WF_1107_16) |
| WF_1106 | /dm/cylindrical_drill | **4** | 2 (WF_1106_21, WF_1106_22) |
| WF_103 | /pm/punch_recesses | **6** | 2 (WF_103_29, WF_103_30) |
| WF_109 | /pm/punch_ribbing | **6** | 1 (WF_109_15) |
| WF_1107 | /pm/punch_ribbing | **10** | 1 (WF_1107_16) |
| WF_104 | /pm/punch_gill | **8** | 1 (WF_104_20) |

**Recommendation to fitting agent:** model quantity as a **variant-level constant** per activity (deterministic mapping above). No discrete distribution over {4,6,8,10} is warranted — the observed spread is fully explained by variant identity.

---

## 2. `burn_workpiece_size` (parameter_burn_workpiece_size) — context-dependent, handled per activity

### 2.1 At /ov/burn — categorical, deterministic per variant

13 burn instances across 9 variants. Size is **constant within every variant** (no within-variant variability):

| Variant | Burn size | n (burn instances) | Cases |
|---|---|---|---|
| WF_101 | **regular** | 2 | WF_101_30, WF_101_31 |
| WF_103 | **large** | 2 | WF_103_29, WF_103_30 |
| WF_104 | **maxi** | 2 | WF_104_20, WF_104_21 |
| WF_105 | **regular** | 2 | WF_105_21, WF_105_22 |
| WF_102 | **middle** | 1 | WF_102_32 (WF_102_31's route contains no /ov/burn) |
| WF_108 | **maxi** | 1 | WF_108_17 |
| WF_109 | **regular** | 1 | WF_109_15 |
| WF_1106 | **middle** | 1 | WF_1106_22 (WF_1106_21's route contains no /ov/burn) |
| WF_1107 | **large** | 1 | WF_1107_16 |

Observed counts: regular 5, large 3, maxi 3, middle 2 (n=13).

**Note vs. plan:** the plan assumed "deterministic per variant → mapping, no distribution". The data **confirms** this: the apparent within-variant spread in the raw column (e.g. WF_102 middle vs. WF_1106 middle) is an artifact of the two variants sharing the same size label, not of variability within a variant. Each variant has at most one burn size.

**Recommendation:** per-variant constant mapping (table above). Variants with a single burn observation (WF_102, WF_108, WF_109, WF_1106, WF_1107) are lower confidence but consistent with the deterministic pattern. No distribution.

### 2.2 At drill steps (/mm/drill, /dm/cylindrical_drill) — numeric (mm)

| Variant | Activity | Size (mm) | n | Cases |
|---|---|---|---|---|
| WF_102 | /mm/drill | **30** | 2 | WF_102_31, WF_102_32 |
| WF_108 | /mm/drill | **30** | 1 | WF_108_17 |
| WF_1107 | /mm/drill | **40** | 1 | WF_1107_16 |
| WF_1106 | /dm/cylindrical_drill | **60 / 50** | 2 | WF_1106_21 (60), WF_1106_22 (50) |

- /mm/drill: deterministic per variant (30, 30, 40).
- /dm/cylindrical_drill: **the only within-variant variability in the entire extraction** — WF_1106's two cases drill 60 mm and 50 mm respectively. With n=2 no distribution can be fitted.
- **Recommendation:** per-variant constants for /mm/drill; for /dm/cylindrical_drill either per-case constants (60, 50) or, if a single variant-level parameter is required, uniform over {50, 60} — decision left to the fitting agent.

### 2.3 Diagnostic: size/thickness vs. actual burn duration

Actual /ov/burn durations (start-row span, successful attempts): regular 21.4–26.6 s, middle 26.9–31.8 s, large 31.6–36.7 s, maxi 36.9–41.8 s. Duration increases monotonically with size, and `planned_operation_time` is constant (3:42) for all burns — the plan does not encode size. This is a **diagnostic for the durations agent** (size/thickness may explain within-activity duration spread); not modeled here.

---

## 3. Quality — N/A (no data)

- The log contains **no quality/defect/scrap/yield column** (verified: no column name matching quality/defect/scrap/reject/yield/good/bad).
- The 8 failed attempts (7× HTTP 418 precondition, 1× HTTP 401 auth) are **retryable process failures** (precondition/auth checks at completion), not quality defects; every failed operation was retried and eventually succeeded, and **no case is scrapped**.
- **Quality statistics: N/A. No quality modeling is planned.** Nothing is fabricated.

---

## 4. Assumptions recorded (autonomous decisions)

1. Quantity is a **variant-level constant** per activity (deterministic mapping, §1.2); no distribution fitted.
2. Quantity's absence from /hbw/unload and /hbw/store is accepted as-is (the plan's expectation was wrong); quantity semantics = hole/punch count per `current_task` text.
3. /ov/burn size is a **per-variant constant** (deterministic mapping, §2.1); single-observation variants flagged lower confidence.
4. /dm/cylindrical_drill size variability within WF_1106 (60 vs 50, n=2) is passed to the fitting agent as per-case constants or uniform {50,60}; no distribution fitted here.
5. Quality = N/A; failures are process failures, not defects (consistent with existing spec assumption on retryable failures).
6. All statistics computed on start rows; per-instance consistency across lifecycle rows verified (0 conflicts).

## 5. Handoff to distribution-fitting agent (Extraction D)

| Item | Type | Parameters | n |
|---|---|---|---|
| quantity @ /mm/drill | variant constant | WF_102=6, WF_108=4, WF_1107=6 | 4 |
| quantity @ /dm/cylindrical_drill | variant constant | WF_1106=4 | 2 |
| quantity @ /pm/punch_recesses | variant constant | WF_103=6 | 2 |
| quantity @ /pm/punch_ribbing | variant constant | WF_109=6, WF_1107=10 | 2 |
| quantity @ /pm/punch_gill | variant constant | WF_104=8 | 1 |
| burn size @ /ov/burn | variant constant (categorical) | WF_101=regular, WF_102=middle, WF_103=large, WF_104=maxi, WF_105=regular, WF_108=maxi, WF_109=regular, WF_1106=middle, WF_1107=large | 13 |
| drill size @ /mm/drill | variant constant | WF_102=30, WF_108=30, WF_1107=40 | 4 |
| drill size @ /dm/cylindrical_drill | per-case constant or uniform {50,60} | WF_1106: 60, 50 | 2 |
| quality | N/A | — | — |
