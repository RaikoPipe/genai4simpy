# Extraction Plan — fischertechnik_lab_C

**Data basis:** `reports/eventlog_cleaned.parquet` — 1,137 rows = 379 activity instances × 3 lifecycle rows (scheduled/start/complete); 37 cases, 21 activities, 15 single-server resources, 9 variants; window 2021-07-01 18:48:23 → 20:19:24 UTC (≈ 91 min).
**Service-time definition:** `operation_end_time − time:timestamp` on the `start` row (pure processing time, queueing excluded). Mean 31.2 s, max 185 s.
**Censoring:** none — 0 left-censored, 0 right-censored, 0 initial WIP. All 379 instances have complete start/end pairs, so **all instances are usable for service-time estimation**. The 24 interior-incomplete cases are early exits (scrap/abandonment), not truncation; they affect routing/flow-time estimation only, not per-activity service times.

---

## 1. Required Parameter Extractions

### 1.1 Per-activity service times (incl. failure probabilities) — REQUIRED
- Extract observed service time for each of the 21 activity types from all 379 instances.
- **Failure probability per activity:** 5 of 379 instances failed (3× HTTP 418 precondition not met, 2× HTTP 401 not authorised). Estimate the failure rate per activity (overall ≈ 1.3%); report which activities the failures occurred on. Failed instances' service times (time-to-failure) are kept in the sample but reported separately; a full failure/retry model is deferred per the spec's assumptions.
- **Grouping strategy:**
  - **Per activity × resource** for the 7 activities that are executed on more than one machine (topology shows resource-specific behaviour — different floors, different variant families):
    | Activity | Resources |
    |---|---|
    | `/vgr/pick_up_and_transport` | vgr_1, vgr_2 |
    | `/ov/burn` | ov_1, ov_2 |
    | `/mm/deburr` | mm_1, mm_2 |
    | `/mm/transport_from_to` | mm_1, mm_2 |
    | `/sm/sort` | sm_1, sm_2 |
    | `/sm/transport` | sm_1, sm_2 |
    | `/wt/pick_up_and_transport` | wt_1, wt_2 |
  - **Per activity only** for the remaining 14 activities, each bound to a single resource (`/hbw/unload`→hbw_2, `/hbw/store_empty_bucket`→hbw_2, `/hbw/get_empty_bucket`→hbw_1, `/hbw/store`→hbw_1, `/ov/temper`→ov_1, `/mm/mill`→mm_1, `/mm/drill`→mm_2, `/dm/drill`, `/dm/cylindrical_drill`, `/dm/lower`→dm_2, `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing`→pm_1, `/hw/human_review`→hw_1).
  - No per-variant split: variants share the same activity/resource pairs; variant mix is already captured in the spec's routing.
- **Edge cases:**
  - 2 zero-duration `/hw/human_review` instances (`a_27823`, `a_28778`): treated as a logging artifact of the human step — **excluded from the human_review distribution fit**, noted in the output.
  - Small samples: several activities have < 10 instances (e.g. `/dm/cylindrical_drill`, `/pm/punch_recesses`, `/pm/punch_ribbing`). Where n < 10, report the raw sample and fall back to a conservative default (e.g. mean or a low-variance distribution) rather than over-fitting.

### 1.2 Arrival / release process — REQUIRED
- 37 case releases (first `/hbw/unload` per case). The release control is **open with a two-regime burst/gap structure** (no WIP cap, no completion-triggered release):
  - **Bursts:** 12 bursts, mean size 3.08, within-burst IAT mean 1.97 s.
  - **Gaps:** between bursts, mean 418.8 s (min 33.3 s, max 989.3 s).
- Extract: burst-size distribution, within-burst IAT distribution, gap IAT distribution. Do **not** fit a single mixed IAT (mean 129.3 s would be misleading).
- Note: the window is short (91 min, 12 bursts), so gap statistics are low-confidence; flag for validation.

### 1.3 Quantity / quality statistics — NOT REQUIRED (skip)
- The cleaned log contains **no quantity columns and no quality/defect columns** (the dropped `parameters` string holds start/end positions, not quantities; `response_status_code` is a success/failure signal already covered in 1.1). Nothing to extract.

### 1.4 Distribution review — REQUIRED
- Fit candidate distributions to: (a) service times per activity (and per activity × resource where applicable), (b) within-burst IAT, (c) gap IAT, (d) burst size.
- Report fit statistics (e.g. KS/AIC-style comparison) and recommend one distribution per parameter; for small samples (n < 10) prefer simple forms (constant/mean, exponential, uniform) and flag confidence.
- Cross-check fitted service times against `planned_operation_time` (nominal durations) as a sanity reference.

---

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | 379 complete instances across 21 activities; per-activity service times plus per-activity failure probabilities; per-activity × resource split for the 7 multi-resource activities. |
| inter-arrival-times-agent | **Yes** | 37 releases with a burst/gap structure; must extract burst size, within-burst IAT, and gap IAT separately. |
| quantities-quality-agent | **No** | No quantity or quality columns exist in the cleaned log; nothing to extract. |
| distribution-fitting-agent | **Yes** | Distribution review is always required: fit and select distributions for service times, IATs, burst size, and gaps; handle small-sample fallbacks. |

### Task descriptions

1. **durations-processing-times-agent**
   - Input: cleaned event log (start rows with `operation_end_time`), schema from the column mapping report.
   - Task: compute service time per instance; group per activity, and per activity × resource for `/vgr/pick_up_and_transport`, `/ov/burn`, `/mm/deburr`, `/mm/transport_from_to`, `/sm/sort`, `/sm/transport`, `/wt/pick_up_and_transport`; exclude the 2 zero-duration `/hw/human_review` instances from fitting; compute per-activity failure counts/probabilities (5 failures: 3× 418, 2× 401) and report time-to-failure separately.
   - Output: per-group sample statistics (n, mean, std, min, max, percentiles), failure rates, and the raw samples for the fitter.

2. **inter-arrival-times-agent**
   - Input: release timestamps (first `/hbw/unload` per case, n=37).
   - Task: segment the release stream into bursts and gaps (burst = releases separated by short IATs; use the detected structure: 12 bursts, within-burst IAT ≈ 1.97 s, gaps ≈ 418.8 s); extract burst-size, within-burst IAT, and gap IAT samples.
   - Output: the three sample sets with statistics; flag the low sample count (12 bursts) for the gap process.

3. **distribution-fitting-agent**
   - Input: all sample sets from the two agents above.
   - Task: fit candidate distributions (e.g. constant, exponential, gamma, lognormal, normal, uniform, Poisson for burst size) to each sample; select the best fit per parameter with reported fit statistics; apply small-sample fallbacks (n < 10 → simple form + confidence flag); sanity-check service-time fits against `planned_operation_time`.
   - Output: one recommended distribution + parameters per extracted parameter, with fit quality and confidence notes.

---

## 3. Assumptions (best guesses, noted per instruction)

1. The 2 zero-duration `/hw/human_review` instances are logging artifacts and are excluded from the human_review fit (kept in the raw sample for transparency).
2. Failed instances (5) are included in service-time samples but reported separately; failure/retry modelling is deferred to a later phase per the spec.
3. Early-exit cases (24) contribute their completed activity instances to service-time estimation; they are not censored.
4. No per-variant service-time split: the same activity on the same machine is assumed to have the same processing-time distribution across variants.
5. The burst/gap segmentation thresholds follow the topology report's detected structure (12 bursts); with only 12 bursts, gap-IAT estimates are low-confidence.
6. `planned_operation_time` is used only as a sanity reference, never as an observed value.
7. Quantities/quality extraction is skipped entirely because no such columns exist in the cleaned log.
