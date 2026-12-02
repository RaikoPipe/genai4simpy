# Extraction Plan Report — fischertechnik_lab_C

Run dir: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/tentacled-cryptic-lizard/`
Window: 2021-07-01 18:48:23 → 20:19:24 UTC (5461.5 s ≈ 91 min) · 37 cases · 379 activity instances · 9 variants · 21 activities · 15 resources

## 1. Inputs

- **Service-time source**: `actual_duration = operation_end_time − time:timestamp` on `start` rows only (379 values, 0 s – 3:05, none negative). Queueing is excluded by construction (start→end, not scheduled→complete).
- **Arrival source**: case arrival = first `/hbw/unload` `scheduled` timestamp per case (37 arrivals).
- **Routing/variant-mix**: already fixed in the spec (13 complete cases; 19 success-ending incomplete cases excluded as missing data; 4 failure-ending cases = real scrap). No re-extraction.

## 2. Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | All 379 instances have complete start/end; per-activity service times needed for all 21 activities; per activity × resource where the topology shows the same activity on multiple physical resources |
| inter-arrival-times-agent | **Yes** | Single global order stream into hbw with bursty open release (12 bursts); need distributions for burst size, burst IAT, gap IAT; stream then split by process-model proportions |
| quantities-quality-agent | **No** | No quantity/quality columns exist in the log (each case = 1 workpiece; no batch sizes, no quality measurements). Failure/scrap probabilities are already in the spec (`early_exit_probability`: WF_101 0.5, WF_103 0.333, WF_1107 0.333, others 0) with documented context-file overrides — nothing to extract |
| distribution-fitting-agent | **Yes** | Fit and review candidate distributions for service times and arrival components; enforce the two data-quality exclusions (burn observed mean, unload outlier) |

## 3. Extraction Details

### 3.1 Service times (durations-processing-times-agent)

**Grouping strategy**
- Primary: **per activity** (21 activities).
- **Per activity × resource** only for activities executed on more than one physical resource (topology: two parallel lines + shared exchange point):
  - `/vgr/pick_up_and_transport` (vgr_1 / vgr_2)
  - `/ov/burn` (ov_1 / ov_2)
  - `/mm/mill` (mm_1 / mm_2), `/mm/deburr` (mm_1 / mm_2), `/mm/transport_from_to` (mm_1 / mm_2)
  - `/wt/pick_up_and_transport` (wt_1 / wt_2)
  - `/sm/sort` (sm_1 / sm_2), `/sm/transport` (sm_1 / sm_2)
- Single-resource activities stay per-activity: `/hbw/unload`, `/hbw/store_empty_bucket` (hbw_2), `/hbw/get_empty_bucket`, `/hbw/store` (hbw_1), `/ov/temper` (ov_1), `/mm/drill` (mm_2), `/pm/*` (pm_1), `/hw/human_review` (hw_1), `/dm/*` (dm_2).
- **Collapse rule**: if an activity × resource cell has n < 5, pool into the per-activity estimate and flag the cell in the output (small cells expected, e.g. `/mm/mill` 7/4, `/ov/temper` 8).

**Exclusions (censored / bad data)**
- `/hbw/unload` 0.03 s instance: **data error — excluded from fitting** (per context decision).
- 5 failed instances (3× `/vgr/pick_up_and_transport` NFC mismatch, 2× `/hbw/unload` missing workpiece): **excluded from service-time fitting** — they represent failure handling, not normal processing. They are already consumed by the spec's early-exit probabilities.
- 19 success-ending incomplete cases: excluded from routing/variant-mix (already handled in spec). Their **completed** activity instances are **kept** for service-time fitting — they are complete start→end observations with no activity-level censoring.
- 4 failure-ending (scrap) cases: completed steps before the failing step are kept; the failing step itself is excluded (covered by the failed-instance rule above).

**Special case**
- `/ov/burn`: use the **actual observed mean (~31 s), not the planned 222 s** — the model is a digital twin of actual behavior. The fitting agent must fit to observed durations only; `planned_operation_time` is not a fitting input anywhere.

### 3.2 Arrival process (inter-arrival-times-agent)

- **Single global arrival process**: one order stream into hbw (37 case arrivals over 5461.5 s). No per-variant arrival processes.
- The 9 process models are **interleaved draws** from this stream; split by the spec's variant proportions (estimated from all 37 released cases): WF_101 0.108, WF_102 0.135, WF_103 0.135, WF_104 0.081, WF_105 0.108, WF_108 0.081, WF_109 0.081, WF_1106 0.162, WF_1107 0.108.
- **Burst structure to fit** (from topology: open, bursty release, no WIP cap): 12 bursts, mean burst size 3.08 (range 1–9), burst IAT mean 1.97 s, gap IAT mean 418.8 s (gap/burst ratio ≈ 212). Fit distributions to: (a) burst size, (b) burst IAT, (c) gap IAT.
- Output: a two-regime arrival model (burst/gap) plus the variant split proportions.

### 3.3 Quantities / quality (not deployed)

- No quantity or quality columns exist in the log; each case is a single workpiece; no batch-size or quality-measurement data. Nothing to extract.
- Failure/scrap probabilities and the WF_104 rework branch are handled as spec values / documented assumptions (Section 4), not as new extractions.

### 3.4 Distribution fitting (distribution-fitting-agent)

- Fit candidate distributions to: per-activity service times (and per activity × resource where n ≥ 5 per cell); burst size, burst IAT, gap IAT.
- Review: goodness-of-fit per group, sample-size adequacy (flag n < 5), outlier screening.
- Enforce: `/ov/burn` observed-mean usage; `/hbw/unload` 0.03 s outlier exclusion.
- Report recommended distribution + parameters per group, with fallback to deterministic (mean) where samples are too small to support a shape.

## 4. Documented Assumptions

1. **`/ov/burn`**: observed mean ~31 s used instead of planned 222 s (digital twin of actual behavior).
2. **`/hbw/unload` 0.03 s**: data error, excluded from fitting.
3. **WF_104 rework branch**: modeled as a probabilistic branch after `/hw/human_review`. p(rework) ≈ 1/3 (1 of 3 observed WF_104 cases shows the rework loop; the other 2 are censored before a decision) — **low confidence, documented assumption**.
4. **WF_104 rework tail** (steps 15–23): inferred from one partial case (WF_104_18); terminal `/hbw/store` assumed by analogy with all other variants. The tail's completed steps are included in service-time fitting (complete observations).
5. **WF_1106 drill vs cylindrical_drill**: branch probabilities **not estimable** from this ~91-min window (1 complete case with drill, 5 partial cases showing the alternatives). Assume the complete-case path (drill) with the alternative documented; revisit with a longer observation window.
6. **Variant mix for arrival splitting**: spec probabilities (all 37 released cases), consistent with the single-stream + split design.
7. **Failed instances** excluded from service-time fitting; their role is captured by the spec's early-exit probabilities.
8. **19 success-ending incomplete cases**: completed steps kept for service times; excluded from routing/variant-mix (spec).

## 5. Skipped Extractions and Why

- **Quantities/quality stats**: no such columns in the log.
- **Per-variant arrival processes**: single global stream by design; variants are interleaved draws.
- **Failure/scrap probability re-extraction**: already in the spec with logged, justified overrides.
- **Queue-wait distributions**: not a model input — contention is reproduced by the simulation (hbw priority queue, vgr FIFO already in spec); service times are pure start→end processing.
- **`human_workstation_green_button_pressed`, `parameters`, `current_task`**: context only, not simulation inputs.
