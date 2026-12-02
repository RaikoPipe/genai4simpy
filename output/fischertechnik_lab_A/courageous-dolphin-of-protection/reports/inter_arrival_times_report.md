# Inter-Arrival Times Report — Arrival / Release Process (Extraction B)

**Source data:** `work_files/eventlog_cleaned.parquet` (576 rows × 23 cols; 18 cases).
**Release time definition (binding):** timestamp of the case's first `scheduled` row.
**Cases included:** all **18** (the 4 incomplete cases WF_104_21, WF_108_18, WF_109_16, WF_1107_17 are retained for arrival statistics per the extraction plan; initial WIP = 0, so no left-censoring correction).
**Release window:** 2021-07-06 15:08:27.914751 → 15:46:30.148432 UTC (release span ≈ 2282.23 s).
**Tool:** `extract_inter_arrival_times` (case_col=`case`, timestamp_col=`time:timestamp`, no exclusions).

---

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| n IATs | 17 |
| Mean | 134.249 |
| Std | 242.763 |
| CV | 1.808 |
| Min | 0.510 |
| Median | 2.000 |
| Max | 799.957 |

The CV ≈ 1.81 and the two-regime decomposition (below) show the arrival process is **not** a single renewal stream. The overall mean (134.249 s) mixes two regimes and is reported **only as a diagnostic — it must not be used as a model parameter**.

## 2. Two-phase structure (binding context)

### Phase 1 — initial burst (releases 1–8, first 8 cases)

The first 8 cases are released near-simultaneously within ≈ 6.9 s (15:08:27.9 → 15:08:34.8).

**7 intra-burst IATs (s):** 0.906, 1.656, 1.485, 0.641, 0.813, 0.510, 0.896

| Statistic | Value (s) |
|---|---|
| n | 7 |
| Mean | 0.9865 |
| Std | 0.4258 |
| CV | 0.432 |
| Median | 0.896 |
| Min / Max | 0.510 / 1.656 |

Near-constant sub-2-second spacing — consistent with a batch release (e.g. a single operator action or batch import), not a stochastic stream.

### Phase 2 — steady state (releases 9–18, remaining 10 cases)

**9 steady-state IATs (s):** 799.957, 317.875, 2.359, 139.110, 0.687, 93.406, 5.531, 2.000, 280.906

| Statistic | Value (s) |
|---|---|
| n | 9 |
| Mean | 182.426 |
| Std | 261.842 |
| CV | 1.435 |
| Median | 93.406 |
| Min / Max | 0.687 / 799.957 |

### Diagnostic — burst/gap sub-structure inside steady state

The tool's two-regime decomposition (threshold 22.73 s, log-separation 0.932, regime = `two_regime`) splits the 17 IATs into:

- **Intra-burst IATs (n = 11, pooled Phase 1 + Phase 2):** mean **1.5894 s**, std 1.440, CV 0.906, median 0.906, min 0.510, max 5.531. (Phase 1 alone: 7 IATs, mean 0.9865 s; Phase 2 alone: 4 IATs, mean 2.6444 s.)
- **Inter-burst gaps (n = 6):** 633.497, 799.957, 317.875, 139.110, 93.406, 280.906 s — mean **377.458 s**, std 280.866, CV 0.744, median 299.390, min 93.406, max 799.957.
  - Note: the first gap (633.497 s) is the Phase 1 → Phase 2 transition (case 8 → case 9); the 5 gaps strictly inside steady state have mean 326.251 s.
- **Gap-to-burst ratio:** **237.48** — the regimes are strongly separated.
- **Burst sizes (7 bursts):** [8, 1, 1, 2, 2, 3, 1], mean 2.571. Categorical: P(1)=0.4286, P(2)=0.2857, P(3)=0.1429, P(8)=0.1429. (Steady-state-only burst sizes: [1, 1, 1, 2, 2, 3, 1].)

**Interpretation for the distribution-fitting agent:** steady state is best represented as a **burst/gap mixture** (small batches of 1–3 cases spaced by ~1–3 s, separated by long gaps of ~93–800 s), not as a single IAT distribution. A single distribution fitted to the 9 steady-state IATs would be forced to span three orders of magnitude (CV 1.44) and would misrepresent both the tight within-burst spacing and the long idle gaps. The mixed overall mean (134.249 s) must not be used as a parameter.

## 3. Chosen model and parameters (written to spec `arrivals`)

**Model: `two_regime_bursts`** — justified by `regimes.regime == "two_regime"` (CV 1.81, gap-to-burst ratio 237.5, log-separation 0.93). Control policy `release_rule` is "open (bursty releases)" — no WIP cap, so `wip_controlled` does not apply.

| Component | Family | Parameters | n | Source |
|---|---|---|---|---|
| `burst_size` | categorical | values [1, 2, 3, 8], probs [0.4286, 0.2857, 0.1429, 0.1429], mean 2.571 | 7 | extract_inter_arrival_times |
| `intra_burst_iat` | empirical_quantiles | mean 1.5894 s; quantiles 0.510 → 5.531 s (21-point empirical CDF in spec) | 11 | extract_inter_arrival_times |
| `inter_burst_gap` | triang | loc 93.406, scale 706.550, c 0.291535 (mean 377.458 s) | 6 | extract_inter_arrival_times |

**Why these families (small-n policy):**
- `intra_burst_iat` (n=11): non-parametric empirical quantiles — no distributional assumption on a tiny, near-constant sample; the fitting agent may later simplify to a near-constant ≈ 1.6 s if desired.
- `inter_burst_gap` (n=6): triangular (3 parameters, bounded) — the lowest-parameter continuous family that matches min/mean/max; an exponential (1 parameter) is a reasonable alternative the fitting agent may prefer.
- `burst_size` (n=7): empirical categorical — with 7 bursts, no parametric family is defensible.

**Confidence: low-to-moderate.** All components rest on n ≤ 11; the gap distribution in particular (n=6) is wide (93–800 s). Parameters should be treated as point estimates with large uncertainty and revisited if more log data becomes available.

## 4. Assumptions (autonomous decisions)

1. **Release time = first `scheduled` row per case** (binding rule), not service start (which is delayed by queueing at the first resource).
2. **All 18 cases included.** The 4 incomplete cases are retained for arrival statistics (excluded from routing only); initial WIP = 0 ⇒ no left-censoring correction.
3. **Phase split at release 8/9** per binding context: first 8 cases = initial burst, releases 9–18 = steady state.
4. **The 633.497 s gap (case 8 → case 9)** is counted as an inter-burst gap (it is the Phase 1 → Phase 2 transition and is part of the 6-gap pool, mean 377.458 s, matching the Phase 2 evidence).
5. **Overall mean IAT 134.249 s is diagnostic only** — never used as a model parameter (mixed regimes).
6. **Spec correction:** `draft_arrivals_spec` by default excluded the 4 incomplete cases (per `initial_state.excluded_from_estimation`), producing burst_size n=5 / intra n=9 (mean 1.106) / gap n=4 (mean 472.6). This contradicted the binding context (all 18 cases; Phase 2 evidence: burst IAT mean ≈ 1.59 s, 6 gaps mean ≈ 377.5 s, ratio ≈ 237). The spec `arrivals` section was therefore overwritten with the verbatim `recommended` values from the all-18-cases tool run (justification logged in the spec write).
7. **Steady state modeled as burst/gap mixture** (diagnostic passed to the fitting agent); a single steady-state IAT distribution is not recommended given the 237× gap-to-burst separation.
