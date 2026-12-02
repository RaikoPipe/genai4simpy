# Inter-Arrival Times Report — Fischertechnik Lab A

**Generated from:** `extract_inter_arrival_times` tool  
**Observation window:** 2021-07-06 15:08:27 → 16:00:49 UTC (~53.7 min)  
**Cases used:** 15 (3 right-censored cases excluded: WF_104_21, WF_108_18, WF_109_16)  
**Total IATs computed:** 14

---

## 1 Overall Inter-Arrival Time Statistics

| Statistic | Value (seconds) |
|-----------|-----------------|
| Cases | 15 |
| IATs | 14 |
| Time span | 1993.80 |
| Mean | 142.41 |
| Std dev | 261.13 |
| CV | 1.83 |
| Min | 0.51 |
| Median | 1.57 |
| Max | 799.96 |
| Zero IATs | 0 |

The high coefficient of variation (CV = 1.83) and the large gap between the median (1.57 s) and the mean (142.41 s) indicate a **bimodal arrival process**: short within-burst intervals mixed with long between-burst gaps.

---

## 2 Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure:

| Metric | Value |
|--------|-------|
| Regime | `two_regime` |
| Separation threshold | 14.84 s |
| Log separation | 0.95 |
| Gap-to-burst ratio | 358.80 |

### 2.1 Intra-Burst IATs (within-burst spacing)

| Statistic | Value (seconds) |
|-----------|-----------------|
| Count (n) | 9 |
| Mean | 1.11 |
| Std dev | 0.61 |
| CV | 0.55 |
| Min | 0.51 |
| Median | 0.90 |
| Max | 2.36 |

**Fitted distribution:** Triangular
- `loc` (a) = 0.51 s
- `c` = 0.209 (mode at 0.89 s)
- `scale` = 1.85 s → `b` = 2.36 s

### 2.2 Inter-Burst Gaps (between-burst spacing)

| Statistic | Value (seconds) |
|-----------|-----------------|
| Count (n) | 5 |
| Mean | 396.77 |
| Std dev | 309.53 |
| CV | 0.78 |
| Min | 93.41 |
| Median | 317.88 |
| Max | 799.96 |

**Fitted distribution:** Triangular
- `loc` (a) = 93.41 s
- `c` = 0.318 (mode at 317.88 s)
- `scale` = 706.55 s → `b` = 799.96 s

### 2.3 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 6 |
| Mean burst size | 2.5 |
| Observed sizes | [8, 1, 1, 2, 2, 1] |

**Fitted distribution:** Categorical
- P(size=1) = 0.500
- P(size=2) = 0.333
- P(size=8) = 0.167

---

## 3 Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
1. The tool's regime detection found `regime = "two_regime"` with a log separation of 0.95 and a gap-to-burst ratio of 358.8× — a clear bimodal split.
2. The extraction plan report documented a two-phase arrival process: an initial burst of 8 cases at window start, followed by steady-state burst/gap arrivals.
3. The control policy `release_rule = "open (bursty releases)"` confirms arrivals are not WIP-controlled.
4. The first burst (size 8) accounts for the initial load; subsequent bursts are smaller (1–2 cases) with long gaps between them.

**Why not renewal:** A single renewal process would require a distribution with CV ≈ 1.83, which would poorly represent the actual bimodal structure (short bursts separated by long idle periods). The two-regime model preserves both the burst dynamics and the gap dynamics.

**Why not WIP-controlled:** The `release_rule` is "open (bursty releases)", not WIP-capped. There is no evidence of a release gate based on concurrent WIP.

---

## 4 Spec Section Written

The `arrivals` section of the simulation spec has been written with:

```json
{
  "model": "two_regime_bursts",
  "burst_size": {
    "family": "categorical",
    "values": [1, 2, 8],
    "probs": [0.5, 0.3333, 0.1667],
    "mean": 2.5,
    "n": 6,
    "source": "extract_inter_arrival_times"
  },
  "intra_burst_iat": {
    "family": "triang",
    "params": {"c": 0.209064, "loc": 0.509594, "scale": 1.849395},
    "mean": 1.1058,
    "n": 9,
    "source": "extract_inter_arrival_times"
  },
  "inter_burst_gap": {
    "family": "triang",
    "params": {"c": 0.317696, "loc": 93.406176, "scale": 706.550449},
    "mean": 396.7688,
    "n": 5,
    "source": "extract_inter_arrival_times"
  }
}
```

---

## 5 Caveats and Notes

1. **Small sample:** Only 15 cases (14 IATs) were available after excluding 3 right-censored cases. The burst size distribution (n=6) and gap IAT distribution (n=5) are based on very few observations.
2. **Initial burst size 8:** The first burst contains 8 cases, which is the maximum observed burst size. This may be an artifact of the experiment setup (initial loading) rather than a repeatable pattern.
3. **Triangular fits:** Triangular distributions were used for both IAT regimes due to the small sample sizes. With more data, exponential or Weibull distributions might be more appropriate.
4. **No initial_burst override:** The spec does not include a separate `initial_burst` parameter. The first burst is modeled using the same burst_size distribution as subsequent bursts. If the initial burst of 8 is deterministic (always 8 at t=0), consider adding an `initial_burst` override in a later refinement.
