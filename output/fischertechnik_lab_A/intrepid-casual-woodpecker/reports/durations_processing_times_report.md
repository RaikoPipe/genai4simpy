# Durations & Processing Times Report

**Data source:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases)
**Service time definition:** `time:timestamp` on `complete` row − `time:timestamp` on `start` row (in seconds)
**Grouping:** By activity name (20 activities). Not split by resource due to small sample sizes.
**Failures included:** Yes — all 192 instances, including 8 failures, are included in service time estimation.

---

## 1. Summary Statistics by Activity

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| /dm/cylindrical_drill | 2 | 25.39 | 2.37 | 0.094 | 23.71 | 27.07 | constant (25.39) | 0.000 |
| /dm/lower | 2 | 15.24 | 0.11 | 0.007 | 15.16 | 15.32 | constant (15.24) | 0.000 |
| /hbw/get_empty_bucket | 11 | 38.84 | 5.40 | 0.139 | 32.04 | 50.01 | lognorm | 0.000 |
| /hbw/store | 3 | 38.69 | 3.47 | 0.090 | 35.44 | 42.34 | lognorm | 0.000 |
| /hbw/store_empty_bucket | 15 | 42.41 | 7.18 | 0.169 | 34.18 | 65.16 | lognorm | 0.133 |
| /hbw/unload | 17 | 38.76 | 11.56 | 0.298 | 0.02 | 53.55 | weibull_min | 0.059 |
| /hw/human_review | 14 | 15.46 | 19.43 | 1.257 | 1.29 | 63.08 | lognorm | 0.000 |
| /mm/deburr | 9 | 16.25 | 1.84 | 0.113 | 14.90 | 20.90 | lognorm | 0.000 |
| /mm/drill | 4 | 15.78 | 6.78 | 0.430 | 6.15 | 22.06 | weibull_min | 0.000 |
| /mm/mill | 6 | 9.25 | 4.01 | 0.434 | 6.24 | 15.60 | weibull_min | 0.000 |
| /mm/transport_from_to | 2 | 13.69 | 0.30 | 0.022 | 13.47 | 13.90 | constant (13.69) | 0.000 |
| /ov/burn | 13 | 31.35 | 7.09 | 0.226 | 21.44 | 43.07 | weibull_min | 0.000 |
| /ov/temper | 5 | 53.47 | 1.13 | 0.021 | 52.57 | 55.19 | weibull_min | 0.000 |
| /pm/punch_gill | 1 | 28.27 | — | — | 28.27 | 28.27 | constant (28.27) | 0.000 |
| /pm/punch_recesses | 2 | 33.65 | 13.30 | 0.395 | 24.24 | 43.05 | constant (33.65) | 0.000 |
| /pm/punch_ribbing | 2 | 36.82 | 5.79 | 0.157 | 32.73 | 40.91 | constant (36.82) | 0.000 |
| /sm/sort | 6 | 52.00 | 95.55 | 1.837 | 9.68 | 246.97 | weibull_min | 0.000 |
| /sm/transport | 9 | 20.40 | 3.18 | 0.156 | 15.69 | 25.23 | weibull_min | 0.000 |
| /vgr/pick_up_and_transport | 55 | 43.46 | 12.56 | 0.289 | 16.33 | 92.49 | gamma | 0.091 |
| /wt/pick_up_and_transport | 14 | 31.09 | 2.45 | 0.079 | 26.00 | 35.60 | gamma | 0.000 |

**Overall:** 192 instances, mean = 34.34s, std = 21.74s, CV = 0.633

---

## 2. Distribution Fitting Notes

### Small Sample Activities (N ≤ 2)
Activities with ≤2 observations were assigned **constant** distributions at their observed mean:
- `/dm/cylindrical_drill` (N=2): 25.39s
- `/dm/lower` (N=2): 15.24s
- `/mm/transport_from_to` (N=2): 13.69s
- `/pm/punch_gill` (N=1): 28.27s
- `/pm/punch_recesses` (N=2): 33.65s
- `/pm/punch_ribbing` (N=2): 36.82s

### Medium Sample Activities (3 ≤ N ≤ 14)
Fitted using KS-test to select best among expon, lognorm, gamma, weibull_min, norm:
- `/hbw/get_empty_bucket` (N=11): lognorm — low CV (0.139), tight distribution
- `/hbw/store` (N=3): lognorm — low CV (0.090)
- `/hbw/store_empty_bucket` (N=15): lognorm — moderate CV (0.169)
- `/hbw/unload` (N=17): weibull_min — elevated CV (0.298) due to one failed instance
- `/hw/human_review` (N=14): lognorm — high CV (1.257), highly variable human task
- `/mm/deburr` (N=9): lognorm — low CV (0.113), consistent machine operation
- `/mm/drill` (N=4): weibull_min — moderate CV (0.430)
- `/mm/mill` (N=6): weibull_min — moderate CV (0.434)
- `/ov/burn` (N=13): weibull_min — moderate CV (0.226)
- `/ov/temper` (N=5): weibull_min — very low CV (0.021), nearly deterministic
- `/sm/sort` (N=6): weibull_min — extreme CV (1.837) due to one outlier (246.97s)
- `/sm/transport` (N=9): weibull_min — low CV (0.156)
- `/wt/pick_up_and_transport` (N=14): gamma — very low CV (0.079)

### Large Sample Activity (N ≥ 15)
- `/vgr/pick_up_and_transport` (N=55): gamma — best fit by KS test, moderate CV (0.289)

---

## 3. Flagged Outliers (Retained)

### /sm/sort — Extreme Outlier
- **Instance a_32773** (case WF_108_17, resource sm_2): duration = **246.97s**
- Other 5 instances range from 9.68s to 15.46s (mean ≈ 13s without outlier)
- This is ~16× the median and dominates the mean (52.00s) and std (95.55s)
- **Decision: RETAINED** — No evidence of data defect. The sort operation may legitimately take longer for certain parts. This is real process variability.

### /hbw/unload — Failed Instance
- **Instance a_34455** (case WF_108_18, resource hbw_2): duration = **0.016s**, state = failure
- Normal unload durations range from 33.80s to 53.55s
- The near-zero duration reflects an immediate failure upon start
- **Decision: RETAINED** — This is a valid observation of a failed attempt. The failure_probability (0.0588) captures this behavior.

### /hw/human_review — High Variability
- Durations range from 1.29s to 63.08s (CV = 1.257)
- No single outlier; the distribution is genuinely right-skewed
- **Decision: RETAINED** — Human review times are inherently variable.

### /vgr/pick_up_and_transport — Long Tail
- Max duration = 92.49s vs median ≈ 44s
- Two instances above 70s (71.68s, 92.49s)
- **Decision: RETAINED** — Transport times vary with distance and congestion.

---

## 4. Failure Analysis

| Activity | Total Instances | Failures | Failure Probability |
|----------|----------------|----------|---------------------|
| /vgr/pick_up_and_transport | 55 | 5 | 0.0909 |
| /hbw/store_empty_bucket | 15 | 2 | 0.1333 |
| /hbw/unload | 17 | 1 | 0.0588 |
| All other activities | 105 | 0 | 0.0000 |
| **Total** | **192** | **8** | **0.0417** |

Failures are concentrated in 3 activities:
1. `/vgr/pick_up_and_transport` (5 failures) — most common activity, highest absolute failure count
2. `/hbw/store_empty_bucket` (2 failures) — highest per-activity failure rate (13.3%)
3. `/hbw/unload` (1 failure) — near-zero duration, immediate failure

---

## 5. Data Quality Notes

1. **No negative or zero durations** among successful instances. The only near-zero duration (0.016s) is a failed instance.
2. **All 192 instances** have complete start→complete lifecycle transitions.
3. **3 right-censored cases** (WF_104_21, WF_108_18, WF_109_16) are excluded from routing estimation but their completed activity instances are included in service time estimation.
4. **No data-defect removals** were performed. All outliers are retained as real process variability.

---

## 6. Limitations

1. **Small samples:** 6 activities have ≤2 observations and use constant distributions. These should be revisited with more data.
2. **/sm/sort distribution** is heavily influenced by one outlier (246.97s). The weibull_min fit may not generalize well.
3. **Failure probabilities** are based on very small counts (0–5 per activity). The overall rate of 4.2% is more reliable than per-activity rates.
4. **Resource-specific times** were not extracted. Activities like `/vgr/pick_up_and_transport` span multiple resources (vgr_1, vgr_2) which may have different characteristics.
