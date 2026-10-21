# Activities — Service Time Distributions & Failure Probabilities

**Source:** `fit_activity_durations` (group_by=activity, with `/vgr/pick_up_and_transport` split by resource)
**Unit:** seconds
**Excluded cases:** WF_104_21, WF_108_18, WF_109_16 (right-censored)
**Failed instances:** Included in service time estimation

---

## Activity Definitions

### 1. `/dm/cylindrical_drill`
- **Eligible resources:** dm_2
- **N:** 2
- **Mean:** 23.99 s | **Std:** 2.86 s | **CV:** 0.12
- **Distribution:** triang(c=0.5, loc=21.969, scale=4.046) — fallback (N<10)
- **Failure probability:** 0.0

### 2. `/dm/lower`
- **Eligible resources:** dm_2
- **N:** 2
- **Mean:** 14.01 s | **Std:** 0.19 s | **CV:** 0.01
- **Distribution:** triang(c=0.5, loc=13.875, scale=0.266) — fallback (N<10)
- **Failure probability:** 0.0

### 3. `/hbw/get_empty_bucket`
- **Eligible resources:** hbw_1
- **N:** 11
- **Mean:** 37.06 s | **Std:** 5.04 s | **CV:** 0.14
- **Distribution:** empirical_quantiles (21-point quantile table)
- **Failure probability:** 0.0

### 4. `/hbw/store`
- **Eligible resources:** hbw_1
- **N:** 3
- **Mean:** 37.98 s | **Std:** 3.95 s | **CV:** 0.10
- **Distribution:** triang(c=0.302, loc=34.641, scale=7.703) — fallback (N<10)
- **Failure probability:** 0.0

### 5. `/hbw/store_empty_bucket`
- **Eligible resources:** hbw_2
- **N:** 12
- **Mean:** 39.17 s | **Std:** 7.55 s | **CV:** 0.18
- **Distribution:** empirical_quantiles (21-point quantile table)
- **Failure probability:** 0.1429 (2 failures out of 14 attempts)

### 6. `/hbw/unload`
- **Eligible resources:** hbw_2
- **N:** 14
- **Mean:** 39.35 s | **Std:** 11.06 s | **CV:** 0.30
- **Distribution:** empirical_quantiles (21-point quantile table)
- **Failure probability:** 0.0

### 7. `/hw/human_review`
- **Eligible resources:** hw_1
- **N:** 14
- **Mean:** 14.00 s | **Std:** 19.21 s | **CV:** 1.37
- **Distribution:** empirical_quantiles (21-point quantile table)
- **Failure probability:** 0.0
- **Note:** Highly skewed — most reviews are fast (~2-4s) with occasional long reviews up to 62s.

### 8. `/mm/deburr`
- **Eligible resources:** mm_1, mm_2
- **N:** 9
- **Mean:** 14.46 s | **Std:** 0.38 s | **CV:** 0.03
- **Distribution:** triang(c=0.360, loc=14.046, scale=1.001) — fallback (N<10)
- **Failure probability:** 0.0

### 9. `/mm/drill`
- **Eligible resources:** mm_1, mm_2
- **N:** 4
- **Mean:** 14.44 s | **Std:** 6.07 s | **CV:** 0.42
- **Distribution:** triang(c=0.673, loc=5.281, scale=15.625) — fallback (N<10)
- **Failure probability:** 0.0

### 10. `/mm/mill`
- **Eligible resources:** mm_1, mm_2
- **N:** 6
- **Mean:** 6.67 s | **Std:** 3.79 s | **CV:** 0.57
- **Distribution:** triang(c=0.006, loc=5.047, scale=9.39) — fallback (N<10)
- **Failure probability:** 0.0

### 11. `/mm/transport_from_to`
- **Eligible resources:** mm_2
- **N:** 2
- **Mean:** 12.87 s | **Std:** 0.39 s | **CV:** 0.03
- **Distribution:** triang(c=0.5, loc=12.594, scale=0.547) — fallback (N<10)
- **Failure probability:** 0.0

### 12. `/ov/burn`
- **Eligible resources:** ov_1, ov_2
- **N:** 12
- **Mean:** 29.58 s | **Std:** 5.67 s | **CV:** 0.19
- **Distribution:** empirical_quantiles (21-point quantile table)
- **Failure probability:** 0.0

### 13. `/ov/temper`
- **Eligible resources:** ov_1
- **N:** 5
- **Mean:** 51.54 s | **Std:** 0.06 s | **CV:** 0.00
- **Distribution:** triang(c=0.592, loc=51.453, scale=0.157) — fallback (N<10)
- **Failure probability:** 0.0
- **Note:** Very low variability — essentially deterministic at ~51.5s.

### 14. `/pm/punch_gill`
- **Eligible resources:** pm_1
- **N:** 1
- **Mean:** 27.48 s
- **Distribution:** constant(value=27.484) — fallback (N=1)
- **Failure probability:** 0.0
- **Warning:** Single observation — very low confidence.

### 15. `/pm/punch_recesses`
- **Eligible resources:** pm_1
- **N:** 2
- **Mean:** 23.64 s | **Std:** 0.27 s | **CV:** 0.01
- **Distribution:** triang(c=0.5, loc=23.453, scale=0.375) — fallback (N<10)
- **Failure probability:** 0.0

### 16. `/pm/punch_ribbing`
- **Eligible resources:** pm_1
- **N:** 2
- **Mean:** 27.39 s | **Std:** 5.41 s | **CV:** 0.20
- **Distribution:** triang(c=0.5, loc=23.562, scale=7.657) — fallback (N<10)
- **Failure probability:** 0.0

### 17. `/sm/sort`
- **Eligible resources:** sm_1, sm_2
- **N:** 6
- **Mean:** 50.15 s | **Std:** 83.91 s | **CV:** 1.67
- **Distribution:** triang(c=0.016, loc=8.36, scale=237.34) — fallback (N<10)
- **Failure probability:** 0.0
- **Note:** Extreme variability due to sm_2 values (8.36s and 245.70s) vs sm_1 values (8.58-13.95s).

### 18. `/sm/transport`
- **Eligible resources:** sm_1, sm_2
- **N:** 9
- **Mean:** 17.52 s | **Std:** 2.83 s | **CV:** 0.16
- **Distribution:** triang(c=0.537, loc=14.39, scale=7.188) — fallback (N<10)
- **Failure probability:** 0.0

### 19. `/vgr/pick_up_and_transport` (vgr_1)
- **Eligible resources:** vgr_1
- **N:** 37
- **Mean:** 40.20 s | **Std:** 16.21 s | **CV:** 0.40
- **Distribution:** triang(c=0.102, loc=11.371, scale=81.234) — parametric (passed KS, p=0.22)
- **Failure probability:** 0.1351 (5 failures out of 37 attempts)
- **Note:** High variability reflects different transport routes and payloads. All failures occur on vgr_1.

### 20. `/vgr/pick_up_and_transport` (vgr_2)
- **Eligible resources:** vgr_2
- **N:** 18
- **Mean:** 40.76 s | **Std:** 3.73 s | **CV:** 0.09
- **Distribution:** empirical_quantiles (21-point quantile table)
- **Failure probability:** 0.0
- **Note:** Tightly clustered around 40-45s. No failures observed.

### 21. `/wt/pick_up_and_transport`
- **Eligible resources:** wt_1, wt_2
- **N:** 14
- **Mean:** 27.38 s | **Std:** 1.40 s | **CV:** 0.05
- **Distribution:** empirical_quantiles (21-point quantile table)
- **Failure probability:** 0.0

---

## Summary Statistics

| Category | Count |
|----------|-------|
| Total activity entries | 21 |
| Unique activity names | 20 |
| Parametric fits (passed gate) | 1 |
| Empirical quantiles | 7 |
| Triangular fallbacks | 12 |
| Constant fallbacks | 1 |
| Activities with failures | 3 |
| Activities with ≤6 instances | 11 |
