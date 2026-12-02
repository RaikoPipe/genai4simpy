# Extraction Plan Report — fischertechnik_lab_A / educational-tested-chimpanzee

**Basis:** column_mapping_report.md, topology_report.md, spec (variants / control_policies / initial_state).
**Data:** 576 rows → 192 fully observed activity instances (scheduled + start + complete each), 18 cases, 20 activities, 15 machines, window T ≈ 3183.2 s. 184 success / 8 failure instances.

Binding decisions honoured: early exits = explicit scrap/rejection branches; empirical variant mix & per-variant routings kept; hbw priority dispatching kept; bursty releases = clumped open arrivals; hbw idle-wait = pre-service delay at hbw.

---

## 1. Service times per activity (incl. failure probabilities)

**Sample:** the 184 **successful** instances only. All 192 instances are fully observed (no censored instances), so the 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) **are included** here — their instances are complete.

**Excluded from service-time estimation:** the 8 failed instances (7× HTTP 418, 1× HTTP 401). The 401 failure (`a_34455`, `/hbw/unload`) has a degenerate 0.016 s duration; the 418 failures are precondition rejections, not genuine service. Failed instances are instead used for failure-probability estimation. Retries (new instances of the same case) are treated as ordinary instances.

**Grouping strategy:**
- **Primary: per activity** (20 groups). Service time = `operation_end_time` (complete row) − `time:timestamp` (start row).
- **Per activity × resource: sensitivity check only**, for the 5 activities that run on two machines (`/vgr/pick_up_and_transport`, `/ov/burn`, `/mm/*`, `/sm/*`, `/wt/pick_up_and_transport`). The topology shows no resource-specific behaviour, and per-machine counts are small (4–14), so the default is pooled per-activity estimates; split only if the check reveals a clear, consistent machine difference. Activities structurally bound to one machine (all `/hbw/*` per machine, `/hw/human_review`, `/dm/*`, `/pm/*`) need no split.

**Per-activity outputs:** n, mean, median, p90, CV, min/max; comparison against `planned_operation_time` (24 distinct planned values) as a sanity check.

**Failure probabilities:** per-activity failure counts (8 total) → per-activity failure rate where n justifies; otherwise a pooled global failure probability (8/192 ≈ 4.2%) applied at the activities where failures were observed (dominantly `/vgr/pick_up_and_transport` and `/hbw/unload`). Failed operation → retry as a new instance (already the log's structure).

## 2. hbw pre-service delay (idle-wait)

**Sample:** hbw instances (46) whose scheduled→start gap occurred **while the hbw machine was idle** (the "extraneous" 64% share of hbw waiting; overall hbw mean wait 289 s, p90 924 s).

**Extraction:** gap = start time − scheduled time for those idle-wait instances; fit a distribution (see §5). This becomes the pre-service delay applied at hbw before service begins.

**Excluded:** the remaining ~36% of hbw waiting (contention + prioritization shares) — that waiting is reproduced by the hbw priority queue (`/hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload`) plus real machine busy time, so it must not be double-counted in the pre-service delay.

## 3. Arrival process (case releases)

**Sample:** 18 case release times (first `scheduled` event per case).

**Extraction (two-regime, per binding decision):**
- **Inter-burst gaps:** 6 gap durations (mean ≈ 377 s) — fit a distribution; do **not** drop gaps as outliers.
- **Burst sizes:** 7 bursts (mean size ≈ 2.6) — discrete distribution.
- **Within-burst IAT:** 11 inter-arrival times inside bursts (mean ≈ 1.59 s).

The mixed mean IAT (134 s) is **not** used. Model = clumped open arrivals: gap → burst of size ~B with short within-burst IATs.

## 4. Quantities / quality

- **Quantities:** read `quantity` from the `parameters` column across all 192 instances. If constant (expected for this lab), record the constant and **skip** further quantity extraction.
- **Quality:** `/hw/human_review` pass/reject rate — of the cases reaching the review gate, the fraction exiting immediately after it (rejection). This validates the per-variant early-exit probabilities already in the spec (e.g., WF_101/WF_102 exit after step 12/10 at the gate with p = 0.5). Also record the 418 precondition-failure rate as a process-failure signal.

## 5. Distribution review (all extracted samples)

Fit candidate distributions (exponential, lognormal, gamma; empirical as fallback) with goodness-of-fit tests to:
1. per-activity service times (20 samples, n per activity 4–55),
2. hbw idle-wait pre-service delay,
3. inter-burst arrival gaps (n = 6),
4. burst sizes (n = 7, discrete),
5. within-burst IAT (n = 11).

**Small-sample rule:** for n < 10 (arrival gaps, burst sizes, several activities) report wide confidence intervals and flag low confidence; prefer the empirical distribution or a simple parametric form over over-fitting.

## 6. Exclusions summary

| Item | Treatment | Reason |
|---|---|---|
| 8 failed instances | Excluded from service times; used for failure probabilities | Degenerate durations (401: 0.016 s); 418 = precondition rejection, not service |
| 3 right-censored cases | **Included** in service times & arrivals; excluded from routing/mix (already in spec) | All their instances are fully observed; only case-level completion is censored |
| Censored instances | None — nothing to exclude | All 192 instances have scheduled + start + complete |
| Mixed mean IAT (134 s) | Not used | Two-regime arrivals; would understate gaps and overstate burst frequency |
| Contention/priority share of hbw wait | Not in pre-service delay | Reproduced by priority queue + busy time |

## 7. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason / what to extract |
|---|---|---|
| durations-processing-times-agent | **Yes** | Per-activity service times from the 184 successful instances (per-activity grouping; per-activity × resource sensitivity check for vgr/ov/mm/sm/wt only); hbw idle-wait scheduled→start gaps (pre-service delay); per-activity failure counts (8 failures) |
| inter-arrival-times-agent | **Yes** | 18 case release times; two-regime decomposition: 6 inter-burst gaps, 7 burst sizes, 11 within-burst IATs |
| quantities-quality-agent | **Yes (limited)** | Verify `quantity` constancy in `parameters` (skip if constant); `/hw/human_review` pass/reject rate to validate early-exit probabilities; 418 failure rate |
| distribution-fitting-agent | **Yes** | Fit + GOF for all samples above (service times, hbw pre-service delay, arrival gaps, burst sizes, within-burst IAT) with small-sample confidence flags |
