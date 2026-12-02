# Dossier: pipeline changes and experiments since frozen v1

Branch `feature/proposal-implementation`, frozen v1 = commit `5e53fb4` (2026-10-21; code tags
`holdout-freeze-v1`, `holdout2-freeze`; scores in `results/final_v1/`). This dossier covers
everything after that point, up to commit `cc99650` (2026-12-02).

## 1. Summary

- **The task decomposition is what makes Qwen usable.** A single-agent baseline (one LLM with a
  Python sandbox, same data and context) reaches 128–217 % mean in-sample flow-time bias with
  Qwen3.6, against 4.5–16.8 % for the multi-agent pipeline, and 13 of its 33 Qwen3.6 deliverables
  crash in scoring.
- **Most remaining LLM error comes from context-file directives overriding the evidence.** A
  section-swap ablation of the 30 frozen runs isolates two harmful decisions: early exits set to
  0 because the block-A context says "absence = truncation", and intra-case concurrency pairs,
  which help in-sample but hurt on hold-out.
- **New pipeline stage: an out-of-sample decision gate.** After a run, every modelling
  decision that deviates from the evidence default is re-validated on later parts of the
  training log and reverted unless it holds up. The gate now covers five decisions: concurrency
  pairs, priority classes, early exits (per variant), the arrival model and an initial arrival
  burst.
- **Result (30 fresh Qwen3.6 runs, k = 5 per block × context):**

  | Flow time of completed cases, mean bias in %: in-sample / cross-block / hold-out H1–H5 / G1 | |
  |---|---|
  | Full context, frozen v1 | 16.8 / 28.4 / 22.9 / 16.5 |
  | Full context, current gate | **7.8 / 16.3 / 14.8 / 8.5** |
  | Semantics-only context, frozen v1 | 4.5 / 13.1 / 18.6 / 13.1 |
  | Semantics-only context, current gate | 7.1 / 17.1 / **14.0 / 7.5** |
  | Deterministic discovery (no LLM) | 5.8 / 17.5 / 14.2 / 7.9 |

  With the gate, both LLM arms reach the deterministic baseline on the untouched hold-out tiers.
  In frozen v1 they were 4–9 points behind it there. The full-context arm also beats it
  cross-block.
- **What it costs:**
  - Reverting concurrency pairs roughly doubles the overlap-KPI bias (about 20–30 % → 43–52 %).
  - In-sample and cross-block bias rise for the semantics-only arm (4.5 → 7.1 % and 13.1 → 17.1 %).
- **Still open:**
  - Completed cases do not transfer for any arm (cross-block about 65 %, G1 about 66 %), the
    deterministic baseline included.
  - Whether block A should go back to its original context file (section 7).

## 2. Pipeline changes since frozen v1

| # | Change | Where | Commit |
|---|---|---|---|
| 1 | Context-overflow guard on every pipeline agent and on the orchestrator | `agent.py`, `src/single_agent/agent.py` (`ContextOverflowGuard`) | `d86174d`, `98b2c73` |
| 2 | Decision gate as an end-of-run stage | `src/genai4simpy_agent/decision_gate.py`, `experiment.py` (`_decision_gate`) | `b55c842` |
| 3 | Gate: `initial_burst` decision, checked on the full training block | `decision_gate.py` | `28fa52e` |
| 4 | Gate: per-variant early exits (`exit_variants`) replace the all-or-nothing `include_early_exits` | `decision_gate.py` | `cc99650` |
| 5 | Gate: log-schema normalisation; no reverts when validation fails | `decision_gate.py` | `cc99650` |
| 6 | Block-A full context file revised (original kept) | `data/fischertechnik_lab_A/user_context.md`, `user_context_orig.md` | `28fa52e` |
| 7 | Run infrastructure: resume job, explicit run queues, context filter, 7 h limit, 4 runs at a time | `scripts/batch_replicate.sbatch`, `scripts/batch_resume.sbatch` | `04e5a89` … `28fa52e` |

The drafting tools, the compiler (v1, `concurrency_join="end"`, as frozen), the agent prompts
and the LLM evaluator agent are unchanged since frozen v1. The only code change to the agents is
the overflow guard (1).

### 2.1 Context-overflow guard

**What it does when a model call fails with a context-length error:**
- It clears old tool messages and their call arguments.
- It caps the content and arguments of the messages it keeps at 8,000 characters.
- It retries in escalating steps: no compression, then keeping the configured number of recent
  exchanges, then keeping one.
- It raises only after the last step fails, or on any error that is not a context overflow.

It was developed for the single-agent baseline, where one degenerate tool argument inside the
kept history broke every retry. It was then ported to the pipeline as insurance. No pipeline run
has overflowed before or since.

### 2.2 Decision gate

**Decisions it checks.** The drafting tools reduce the structural modelling choices to a few
decisions. Each has an evidence default, which is what the tools choose when the LLM passes
nothing:

| Decision | Evidence default |
|---|---|
| `concurrent_pairs` (activities run concurrently within a case) | detected intra-case concurrency |
| `priority_classes` (non-FIFO queue disciplines) | resource classes where FIFO is rejected and an activity priority is learned |
| `exit_variants` (variants that keep their early exits) | every variant with observed mid-process stops |
| `arrival_model` (`two_regime_bursts` / `renewal`) | regime test on inter-arrival times |
| `initial_burst` (extra arrivals at window start) | none |

**Validation procedure.**
- **Splits:** the training log is cut at 50, 60 and 70 % of the window by activity-instance start
  time; all rows of one instance go to the same side.
- **Refit:** a spec is drafted from the first part for each candidate decision set. That means
  the run's own decisions, the evidence default, and the run's decisions with one deviation
  reverted.
- **Start state:** cases in progress at the cut become the start state (variant and current
  activity only, no case IDs).
- **Scoring:** each candidate is compiled and simulated with 30 seeded replications against the
  later part. The loss is the mean bias of completed cases, flow time and time in system,
  averaged over the three cuts.
- **Rule:** a deviation is kept only if reverting it raises the loss by more than 2 points.
  Ties revert to the evidence default. Tie margins 0 and 1 were tested and change nothing
  material (section 5.3).
- **Window-start decisions (`initial_burst`):** these can't be tested on a later slice, because
  that slice doesn't start at the window start. They are scored in-sample on the full block
  against the run's decisions. The split candidates use the default for them, so no burst is
  injected at a cut.
- **Per-variant early exits:** the decision is the set of variants that keep their evidence
  exits. Removing them for any variant is a deviation. Reverting restores the evidence exit
  probability and step distribution for those variants only.
- **Robustness:**
  - The spec's log schema is normalised: with a lifecycle layout, an end-time column equal to
    the start-time column is cleared, so end times come from the complete event. Without this,
    no refit could estimate durations.
  - If the spec candidate and the default both fail validation, nothing is reverted and the run
    gets `validation_failed`.

**What a run writes.** The gate runs only for successful compiler-mode runs. It writes
`experiment_results/decision_gate.json`: deviations, kept, reverted, losses per candidate, and
`validation_failed`. It replaces `reports/simulation_spec.json` and
`reports/simulation/simulation.py` with the gated versions and keeps the originals as
`*_ungated.*`. `DECISION_GATE=off` disables the stage. `DECISION_GATE_KEYS` restricts which
decisions it may revert; for example, leave out `concurrent_pairs` to keep overlap fidelity.

**Cost.** A few minutes of CPU per run; no LLM calls.

### 2.3 Block-A context file

Both overrides that the gate had to catch came from two lines of the block-A full context file.
Those lines were rewritten:

| Original (`user_context_orig.md`, = commit `3c13aba`) | Revised (`user_context.md`) |
|---|---|
| "… warehouse-return sequence … as canonical for every variant. Any absence is time-window truncation, not optionality." | "… as the canonical ending of a completed case … truncation only for cases still in progress at the end of the window; cases that stop earlier (e.g. rejected at the human workstation) are real early exits …" |
| "Model inter-arrivals as two-phase: initial near-simultaneous burst (first 8 cases) followed by steady-state arrivals" | "… bursts … separated by longer gaps … The first 8 cases form one such burst …; it is already part of the observed burst sizes, not an extra arrival stream on top of them." |

The revision removed both original overrides, but its example was read as exhaustive (section
5.4). Whether to keep it is open (section 7).

## 3. Experiment setup

| Item | Setting |
|---|---|
| LLM | Qwen3.6-27B BF16, served by vLLM in a container on 1× A100 80 GB (gpu01) |
| vLLM | max model length 131,072; up to 16 concurrent sequences; prefix caching; MTP speculative decoding (3 tokens); qwen3 reasoning parser; qwen3_coder tool parser |
| Sampling | temperature 0.2 |
| Code generation | compiler mode, compiler v1 (`CODEGEN_CONCURRENCY_JOIN=end`, as in frozen v1) |
| Contexts | full (`user_context.md`) and semantics-only (`user_context_semantics.md`) |
| Training blocks | A, B, C (Fischertechnik lab, one per day) |
| Replication | k = 5 runs per block × context = 30 runs |
| Concurrency and limits | 6 runs at a time with a 5 h limit (step 5); now 4 runs at a time with a 7 h limit |
| Decision gate | on; 30 replications, cuts 0.5 / 0.6 / 0.7, margin 2.0 |

**Scoring** (`analysis/score_all.py`, `analysis/score_gated_runs.py`). Every model is simulated
with 100 replications on every target block. The bias is the KPI's relative error against that
block's ground truth, in %, and tables report its mean absolute value. KPIs: completed cases,
flow time of completed cases, overlapping steps per case, time in system. Model × target pairs
are grouped as:

- **In-sample:** the model's own block (15 pairs per arm).
- **Cross-block:** the other two training blocks (30).
- **Hold-out H1–H5:** five untouched blocks from two unused days, frozen before scoring (75).
- **Hold-out G1:** tier-2 block from 2021-06-23 with 13 cases; rules frozen before extraction (15).

Where a table says "hold-out" without a tier, H1–H5 and G1 are pooled (90 pairs).

**Comparison arms.** Frozen v1 (the 30 Qwen3.6 BF16 compiler-mode runs), deterministic discovery
(the same drafting tools with all evidence defaults, no LLM), deterministic naive, SIMOD one-shot
and optimised, and the paper models.

## 4. Updated evaluation

The pipeline's evaluation now has a deterministic out-of-sample stage after the LLM evaluator
agent, the decision gate (section 2.2). The scoring harness was extended to match:

- **`analysis/score_gated_runs.py`:**
  - Scores every run twice, gated and ungated, on all 9 target blocks.
  - Runs cut off by the time limit never reach the in-run gate. It applies the gate to their
    last spec offline.
  - `REGATE=1` re-gates every run offline with the current gate, starting from its pre-gate spec.
  - `EXCLUDE` drops runs that were replaced by re-runs.
  - `MARGINS` scores the decisions the gate would make at other tie margins.
  - Results sit next to frozen v1 and the deterministic baseline.
- **`analysis/section_ablation.py`:** recompiles each frozen run with one spec section, or a
  combination joined by "+", taken from the deterministic spec, to measure which LLM decisions
  help or hurt.
- **`analysis/decision_gate_offline.py`:** gates the 30 frozen v1 runs offline.
- **`analysis/score_all.py`:** `ARM_CONTAINS` filter to score a subset of runs.

## 5. Experiments and results

### 5.1 Single-agent baseline (control for the task decomposition)

**Setup.** One LLM agent with a persistent Python sandbox, the same data and context files, and
a generic modelling checklist; 8 h limit; Qwen3.6 and Qwen3.8, both contexts
(`single_agent_experiment.py`, `results/score_single_agent/`).

Flow-time bias, mean / median in %:

| Model, context | Runs | Crash in scoring | In-sample | Cross-block | H1–H5 | G1 |
|---|---|---|---|---|---|---|
| Qwen3.6, full | 15 | 8 | 217.3 / 229.9 | 241.4 / 253.3 | 153.9 / 156.3 | 113.3 / 120.3 |
| Qwen3.6, semantics | 18 | 5 | 127.6 / 24.6 | 91.0 / 21.2 | 66.4 / 38.0 | 51.3 / 17.3 |
| Qwen3.8, full | 10 | 3 | 139.3 / 139.3 | 152.3 / 152.3 | 104.4 / 103.5 | 95.8 / 95.8 |
| Qwen3.8, semantics | 11 | 4 | 74.6 / 54.5 | 43.9 / 31.1 | 24.9 / 8.3 | 28.2 / 8.4 |

Most Qwen3.8 runs were cut off by the time limit. The pipeline with the same models sits at
4.5–16.8 % in-sample (frozen v1). The decomposition, not the model alone, makes the task
tractable. We therefore returned to the pipeline architecture.

### 5.2 Section-swap ablation of frozen v1

**Setup.** In each of the 30 frozen runs, one spec section was replaced by the
deterministic-discovery version, recompiled and scored on all blocks (`results/section_ablation*`).

- **Full context:**
  - Swapping the whole spec ("all") lowers flow-time bias by about 11 / 11 / 9 points
    (in / cross / hold-out).
  - Most of that is the early-exit section: −10.3 / −15.5 / −4.9 points, and in-sample
    completed-case bias drops from 75.4 to 8.4 %.
  - The cause: 3 block-A runs set early exits to 0, following the context's "absence =
    truncation".
- **Semantics-only:**
  - LLM sections are about neutral, except the concurrency pairs.
  - Removing them gives 9.7 / 14.6 / 10.4 % flow time, against 4.5 / 13.1 / 17.7 % with them:
    better on hold-out, worse in-sample. The overlap KPI then becomes 100 % off.
- **Control policies and initial state:** no effect.
- **Hold-out under-completion:** every arm underpredicts hold-out completions. Mid-process stops
  are block-specific (A 10/18, B 24/38, C 24/37 cases, against H2 7/32 and G1 4/13). Part of
  them are rejections at human review, where `human_workstation_green_button_pressed = 0` means
  the case never completes. That happens in 14 of 30 reviews in B and 0–20 % elsewhere. The
  semantics context calls this column "not needed".

### 5.3 Decision gate: offline on frozen v1, then in-run (step 5)

**Offline on the 30 frozen runs** (`results/decision_gate/`, first gate version, 4 decisions).
Flow time in %, in / cross / hold-out pooled:

| Arm | Ungated | Gated |
|---|---|---|
| Full context | 16.8 / 28.4 / 21.9 | 10.5 / 17.9 / 16.3 |
| Semantics-only | 4.5 / 13.1 / 17.7 | 6.0 / 14.4 / 13.3 |

- Full context, completed cases in-sample: 75.4 → 7.4 %.
- Reverted: full context — concurrency pairs 11×, early exits 3×; semantics-only — concurrency
  pairs 15×.

**Step 5: 30 fresh runs with the gate in-run** (`results/gated_v2_final/`).
- **First pass** (6 at a time, 5 h limit): 20 of 30 completed.
- **Re-runs:** the 10 cut-off runs were re-run 4 at a time; 8 completed, and 2 block-C runs were
  cut off again and gated offline.
- **Cut-off pattern:** the cut-off runs had complete specs and were still in the
  evaluate-and-refine loop. Block C is the slowest block.
- **Gate decisions:**
  - Concurrency pairs were reverted in most block-A and block-B runs.
  - Block-C runs mostly matched the evidence defaults.
  - Block-A full-context runs again removed early exits (9 of 10 runs across both passes) and,
    in 2 runs, added a double-counted initial burst of 8 arrivals. The gate did not yet cover
    the burst.
- **Tie margin:** 0, 1 and 2 give near-identical flow time and completed cases. Margin 0 gives
  back a little overlap fidelity for full context (38.7 → 35.5 % in-sample). We kept 2.

### 5.4 Gate extensions and the block-A context revision

- **Initial burst.** A section swap of the two bad runs showed the arrivals section alone drives
  their bias (flow time in-sample 59.5 → 4.2 % and 63.7 → 22.3 %). The `initial_burst` decision
  reverts both, and the third run with a burst too.
- **Revised block-A context, 5 fresh full-context runs** (`results/ctxA_rev/`, job 517806):
  - All 5 completed in 1.7–4.6 h.
  - None added a burst, and none removed exits for every variant.
  - But 2 of 5 kept early exits only for the variants with human-review rejections. The spec's
    own justification cites the revised line's example as the only allowed cause.
  - Those 2 runs have 200–250 % in-sample completed-case bias. The all-or-nothing gate decision
    could not see this.
- **Per-variant early exits.** Re-gating offline (`results/gated_v4_offline/`):
  - Both runs reverted.
  - The 5 revised-context runs go from 20.7 / 43.6 / 17.0 to 10.6 / 20.8 / 10.2 % flow time
    (in / cross / hold-out pooled).
  - Completed cases in-sample go from 99.2 to 16.3 %; hold-out goes from 52.8 to 71.3 %, the
    general hold-out under-completion.
  - The 30 step-5 runs are unchanged.
- **Gate verdict stability.** Seeded validation is reproducible at 30 replications. One verdict
  (`emerald-skunk`: 35.0 vs 40.2) flips at 10 replications, so close verdicts are sensitive to
  the replication count.
- **Schema bug.** Two runs (`emerald-skunk`, `intrepid-casual-woodpecker`) stored a log schema
  with end column = start column. Every gate refit then failed, and validation returned no
  score. Fixed by the normalisation in section 2.2. The offline numbers use the standard schema;
  the in-run gate uses each run's own schema. For `emerald-skunk` the two schemas give a
  different evidence default for the concurrency pair.

### 5.5 Final results: step-5 runs (original context files), current gate

These are the 30 step-5 runs, re-gated offline with the current gate (`results/gated_v4_offline/`,
`REGATE=1`). Baselines are from `results/final_v1/`. Values are mean / median bias in %; n is
the number of model × target pairs per arm.

**Flow time of completed cases**

| Arm | In-sample (15) | Cross-block (30) | H1–H5 (75) | G1 (15) |
|---|---|---|---|---|
| Full context, frozen v1 | 16.8 / 8.0 | 28.4 / 15.6 | 22.9 / 19.3 | 16.5 / 13.7 |
| Full context, step 5 ungated | 21.5 / 4.6 | 38.6 / 12.6 | 26.3 / 19.6 | 18.0 / 13.7 |
| **Full context, step 5 gated** | **7.8 / 5.9** | **16.3 / 11.9** | 14.8 / 13.1 | 8.5 / 7.9 |
| Semantics-only, frozen v1 | 4.5 / 2.5 | 13.1 / 13.5 | 18.6 / 19.4 | 13.1 / 13.7 |
| Semantics-only, step 5 ungated | 4.6 / 1.8 | 13.3 / 11.0 | 16.9 / 15.8 | 11.3 / 11.0 |
| **Semantics-only, step 5 gated** | 7.1 / 4.0 | 17.1 / 16.4 | **14.0 / 12.9** | **7.5 / 4.8** |
| Deterministic discovery* | 5.8 / 3.6 | 17.5 / 17.1 | 14.2 / 14.3 | 7.9 / 5.1 |
| Deterministic naive* | 86.9 / 77.1 | 83.9 / 92.0 | 29.7 / 27.5 | 15.1 / 15.3 |
| Paper models* | 49.7 / 35.9 | 46.0 / 42.3 | 28.0 / 11.8 | 88.7 (n=1) |
| SIMOD one-shot* | 41.2 / 52.6 | 47.1 / 52.0 | 44.0 / 49.8 | 29.4 |
| SIMOD optimised* | 50.7 / 45.2 | 53.2 / 54.1 | 65.3 / 66.5 | 60.4 |

\* One model per block: n = 3 / 6 / 15 / 3 pairs.

**Completed cases**

| Arm | In-sample | Cross-block | H1–H5 | G1 |
|---|---|---|---|---|
| Full context, frozen v1 | 75.4 / 6.8 | 73.4 / 82.4 | 33.6 / 27.3 | 53.4 / 57.9 |
| Full context, step 5 ungated | 90.8 / 7.7 | 74.9 / 86.6 | 29.0 / 23.1 | 51.7 / 56.9 |
| Full context, step 5 gated | 7.9 / 3.0 | 65.8 / 64.9 | 35.6 / 27.0 | 67.7 / 58.9 |
| Semantics-only, frozen v1 | 8.2 / 10.4 | 69.9 / 53.5 | 30.6 / 22.7 | 64.3 / 58.4 |
| Semantics-only, step 5 gated | 4.4 / 3.3 | 64.9 / 55.3 | 33.2 / 22.7 | 66.2 / 58.9 |
| Deterministic discovery | 3.2 / 3.3 | 62.5 / 55.2 | 33.5 / 22.7 | 66.2 / 58.9 |

**Overlapping steps per case**

| Arm | In-sample | Cross-block | H1–H5 | G1 |
|---|---|---|---|---|
| Full context, frozen v1 | 18.5 / 11.5 | 22.2 / 20.0 | 23.9 / 19.1 | 22.7 / 22.3 |
| Full context, step 5 gated | 43.4 / 23.0 | 42.8 / 19.7 | 46.1 / 25.0 | 50.3 / 32.8 |
| Semantics-only, frozen v1 | 33.3 / 22.4 | 32.4 / 30.2 | 31.6 / 25.9 | 20.5 / 17.6 |
| Semantics-only, step 5 gated | 45.8 / 23.0 | 44.8 / 21.9 | 47.8 / 28.4 | 52.1 / 32.8 |
| Deterministic discovery | 42.2 / 23.0 | 41.6 / 19.7 | 45.6 / 22.7 | 51.9 / 32.8 |

**How the full-context arm improved, step by step** (flow time, mean %, in / cross / hold-out
pooled):

| Stage | Full context | Semantics-only |
|---|---|---|
| Frozen v1 | 16.8 / 28.4 / 21.9 | 4.5 / 13.1 / 17.7 |
| Frozen v1 + gate (offline, 4 decisions) | 10.5 / 17.9 / 16.3 | 6.0 / 14.4 / 13.3 |
| Step 5 ungated | 21.5 / 38.6 / 24.9 | 4.6 / 13.3 / 15.9 |
| Step 5, in-run gate (4 decisions) | 12.8 / 20.6 / 17.2 | 7.1 / 17.1 / 12.9 |
| Step 5, current gate (+ initial burst, per-variant exits; offline) | **7.8 / 16.3 / 13.7** | 7.1 / 17.1 / 12.9 |
| Deterministic discovery | 5.8 / 17.5 / 13.1 | |

### 5.6 Reading the results

1. **The gate makes the full-context arm usable.** It removes the context-driven overrides:
   in-sample completed cases go from 91 to 8 %, and flow-time bias falls by 44–64 % on every
   tier compared with the same runs ungated. It now matches the deterministic baseline on
   the hold-out tiers and beats it cross-block.
2. **For the semantics-only arm, the gate shifts accuracy from in-sample to hold-out.**
   Hold-out flow time improves (H1–H5 16.9 → 14.0 %, G1 11.3 → 7.5 %); in-sample (4.6 → 7.1 %)
   and cross-block (13.3 → 17.1 %) get worse. The change is almost entirely the concurrency
   reverts.
3. **Overlap fidelity is the price.** The gated arms reproduce the deterministic baseline's
   overlap error (about 42–52 %). `DECISION_GATE_KEYS` without `concurrent_pairs` would keep
   the LLM's overlap modelling, at the hold-out flow-time cost shown in section 5.2.
4. **Completed cases don't transfer.** Cross-block about 65 % and G1 about 66 % for every arm,
   including the deterministic one. This is the logs differing between blocks (window length,
   early-exit and rejection shares), not something the LLM decides.
5. **Once the gate corrects the decisions, both context variants converge.** The remaining
   difference between full and semantics-only context is within run-to-run spread.

## 6. Limitations

- One model family (Qwen3.6 and Qwen3.8), one factory, one tier-2 block (G1, 13 cases).
- The current-gate numbers in section 5.5 come from re-gating the step-5 runs offline. The
  initial-burst and per-variant exit checks have not yet run inside a fresh run with the
  original context files. The 5 revised-context runs had the initial-burst check in-run, but
  not the per-variant one.
- The gate's own validation is in-sample to the training block. Close verdicts depend on the
  number of replications (section 5.4).
- The block-A context was revised after seeing block-A results, so the revised-context runs
  are not an untouched comparison.
- Block C runs are long: 2 of 5 re-runs exceeded 5 h even at 4 runs at a time. The limit is now
  7 h.

## 7. Open decisions and recommended next steps

1. **Block-A context file.** Recommendation: revert to `user_context_orig.md`, so every
   full-context run uses the user's input as given and the gate does the correcting. Further
   rewording would mean tuning an evaluation input until the LLM behaves.
2. **Confirmation run (about 7 GPU hours on gpu01).** Run 5 block-A full-context runs with the
   original context and the current in-run gate. This checks the offline result on fresh runs.
3. **Concurrency in the gate.** Decide whether overlap fidelity or hold-out flow time matters
   more for the paper. The switch is `DECISION_GATE_KEYS`.
4. **Hold-out completions.** An explicit quality-reject mechanism at human review (green
   button), and revising the semantics context's "not needed" note on that column. Both are
   modelling changes, not gate changes.

## 8. Artefacts

| What | Path |
|---|---|
| Implementation log | `results/IMPLEMENTATION_NOTES.md` |
| Frozen v1 scores | `results/final_v1/` |
| Single-agent baseline | `results/score_single_agent/` |
| Section-swap ablation | `results/section_ablation/`, `results/section_ablation_conc_{end,next}/` |
| Gate on frozen v1 | `results/decision_gate/` |
| Step 5 (in-run gate) | `results/gated_v2/` (interim), `results/gated_v2_final/` |
| Re-gated with initial burst | `results/gated_v3_offline/` |
| Revised block-A context runs | `results/ctxA_rev/` |
| Re-gated with current gate (35 runs) | `results/gated_v4_offline/` |
| Gate code and tests | `src/genai4simpy_agent/decision_gate.py`, `tests/test_decision_gate.py` |
| Scoring and analysis | `analysis/score_gated_runs.py`, `analysis/section_ablation.py`, `analysis/decision_gate_offline.py` |
| Run scripts | `scripts/batch_replicate.sbatch` (`QUEUE_FILE`, `CONTEXTS`, `POOL_SIZE`, `RUN_TIMEOUT`), `scripts/cpu_score_gated.sbatch` |
