# Dossier: GenAI4SimPy pipeline v1 → v2

## 0. Versions and naming

| Name | What it is | Code |
|---|---|---|
| **v1** | The pipeline used in the WSC 2026 paper | `main` (`4d5ab4a`) |
| **v2** | The current pipeline | `feature/proposal-implementation` (latest code change `cc99650`, 2026-12-02) |
| v2 pre-gate | v2 as frozen on 2026-10-21, before the decision gate existed | commit `5e53fb4` |

v2 was built in stages, and the pre-gate stage is reported separately because it has its own
k = 5 replication. Three names in the repository predate this naming and do **not** refer to
pipeline v1:

- `results/final_v1/` and `results/final_v2/` hold the v2 pre-gate scores, compiled with
  compiler variant "join = end" and "join = next" respectively.
- "Compiler v1 / v2" means the compiler's concurrency-join variant: `end` joins background steps
  only before a case's last step; `next` joins them before the next sequential step. All v2 runs
  in this dossier use `end`, as frozen.
- The tag `holdout-freeze-v1` marks the v2 code that was frozen before the first hold-out
  scoring.

"Paper models" are the three v1 models from the paper, one per training block. All arms, v1
included, are scored with the same window-consistent harness, `evaluate_v2.py` from `main`.

## 1. Summary

- **v2 replaces free-form LLM modelling with a typed, evidence-bound specification.**
  - Agents fill a typed simulation spec through drafting tools grounded in process-discovery
    evidence.
  - A deterministic compiler turns the spec into SimPy code; in v1 the LLM wrote the code.
  - Deviations from the tool evidence must be justified and are logged.
  - An evaluator with deterministic checks and an out-of-sample decision gate checks the result.
- **Accuracy, Qwen3.6-27B (the paper's model).** Flow time of completed cases, mean bias in %:

  | | In-sample | Cross-block | Hold-out H1–H5 | Hold-out G1 |
  |---|---|---|---|---|
  | v1 (paper models) | 49.7 | 46.0 | 28.0 | 88.7 |
  | v2, full context | 7.8 | 16.3 | 14.8 | 8.5 |
  | v2, semantics-only context | 7.1 | 17.1 | 14.0 | 7.5 |
  | Deterministic discovery (no LLM) | 5.8 | 17.5 | 14.2 | 7.9 |

  - In-sample completed cases: 177 % (v1) → 4–8 % (v2).
  - v2 matches the deterministic baseline on the untouched hold-out blocks and beats it
    cross-block with full context.
- **Task decomposition matters.** A single-agent control (one LLM with a Python sandbox) reaches
  128–217 % in-sample flow-time bias with the same model, and about 40 % of its deliverables
  crash in scoring.
- **Most remaining LLM error comes from context-file directives overriding the data.** The
  decision gate catches these: it reverts modelling decisions that deviate from the evidence
  unless they hold up on later data.
- **What it costs and what's left:**
  - The gate roughly doubles the overlap-KPI error (intra-case concurrency is reverted).
  - Completed cases don't carry over between blocks for any arm.
  - Whether block A keeps its revised context file is still open (section 9).

## 2. v1: the paper pipeline (main)

- **Framework:** DeepAgents orchestrator with sub-agents and role-based report access, served
  through Ollama.
- **Agents, in order:** data analysis, topology analysis, extraction planning, durations and
  processing times, inter-arrival times, quantities and quality, distribution fitting, a SimPy
  coding agent, and an evaluator agent.
- **Handoff:** Markdown reports between phases.
- **Distribution fitting:** 7 scipy distributions, chosen by KS test, with a constant for
  N < 30.
- **Code:** the coding agent writes `simulation.py` itself, with `str_replace` edits, and
  executes it until it runs.
- **Evaluation:** the LLM evaluator reads the reports and the code and writes an evaluation
  report. It can have the coding agent execute the model, but it has no tool to score the model
  against the observed log, so its verdict is the LLM's own judgement.
- **Context:** per block, the context files from the paper's human-in-the-loop sessions, given
  to the orchestrator as authoritative background.

## 3. v2: what changed relative to v1

### 3.1 Typed specification and deterministic compiler
- **Typed simulation spec** (`src/genai4simpy_agent/spec.py`). The sections are log schema,
  window, resources, activities, variants, arrivals, control policies, initial state and
  assumptions. Each section belongs to one agent, which alone may write it.
- **Drafting tools** (`spec_drafting.py`). Agents draft sections from tool evidence and pass only
  a few decisions: concurrency pairs, priority classes, early exits and arrival model. The
  evidence fills in the rest.
- **Deterministic compiler** (`compiler.py`, `CODEGEN_MODE=compiler`, the default). The spec is
  compiled to SimPy code. In v1, LLM-written code lost fidelity to its own spec: on block C,
  the same spec gave +36 % flow-time bias as LLM code and −7 % compiled.
- **Output contract v2:** the generated model must read its run-time knobs (capacities, arrival
  scale, failures, horizon) at run time, must not replay traces or do file I/O, and must emit
  the spec's activities.

### 3.2 Data extraction and process discovery
- **Event-log layer** (`eventlog.py`): activity instances from lifecycle or start/end layouts.
- **Statistics:**
  - No default outlier trimming.
  - Bursts and gaps in the arrival stream are fitted as separate distributions.
  - Parametric bootstrap KS test.
  - The N < 30 → constant override is removed.
- **Discovery tools** (`discovery.py`, `routing.py`): dispatching rules (FIFO tests, learned
  priorities), causes of waiting, release control, intra-case concurrency, censoring at the
  window edges, routing variants with early exits, and two-regime inter-arrival detection.

### 3.3 Evidence binding and leakage
- **Leakage removed.** v1 prompts and tool descriptions contained vocabulary of the target
  system; v2 uses neutral toy examples. A regression test checks every prompt and tool schema
  against the blocks' vocabulary.
- **Binding evidence:**
  - A spec write that deviates from the discovery evidence needs a justification and is logged
    (`check_spec_against_evidence`).
  - `EVIDENCE_POLICY=advisory` turns this off, for ablation.
  - The run preamble treats modelling statements in the context as hypotheses, not as
    authoritative.
- **Semantics-only context files** (`user_context_semantics.md`): the column meanings from the
  context files without modelling directives. They exist for the context ablation.

### 3.4 Updated evaluator
- **v1:** the evaluator could only read reports and code.
- **v2 evaluator tools:** deterministic verification (`verification.py`), each run by the
  evaluator agent as a tool:
  - **Contract test:** static scan (syntax, no trace replay, no file I/O, knobs read at run time)
    and dynamic execution (runs, emits the spec's activities, sane outputs).
  - **Behavioural check:** simulates the model (30 replications) and scores it against the
    observed training log with the `evaluate_v2` KPI definitions. The verdict is computed, not
    judged: PASS if every headline-KPI bias is ≤ 20 %, FAIL if any is > 50 %, PARTIAL
    otherwise.
  - **Metamorphic tests** with common random numbers:
    - MR1: +1 capacity at the bottleneck must not increase waiting or flow time.
    - MR2: arrival rate × 1.5 must not decrease cases entered or mean WIP.
    - MR3: failures off gives a failure rate of 0 and does not increase flow time.
    - MR4: horizon × 2 roughly doubles the cases entered.
  - **Spec-vs-evidence deviation check.**
- **Spec corrections:** in compiler mode the evaluator may correct the variants, arrivals,
  control policies and activities sections, under the same evidence binding. The coding agent,
  nested in the evaluator, compiles instead of writing code.
- **Why verdicts are deterministic:** in an early v2 test run, the LLM evaluator relaxed a
  metamorphic oracle to declare PASS.
- **Decision gate** (`decision_gate.py`): a deterministic stage after the evaluator; see 3.5.

### 3.5 Decision gate (out-of-sample)
**Decisions it checks.** These are the decisions the drafting tools take. Each has an evidence
default:

| Decision | Evidence default |
|---|---|
| `concurrent_pairs` | detected intra-case concurrency |
| `priority_classes` | resource classes where FIFO is rejected and an activity priority is learned |
| `exit_variants` (variants that keep their early exits) | every variant with observed mid-process stops |
| `arrival_model` (`two_regime_bursts` / `renewal`) | regime test on inter-arrival times |
| `initial_burst` (extra arrivals at window start) | none |

**Validation procedure.**
- **Splits:** the training log is cut at 50, 60 and 70 % of the window by activity-instance start
  time; an instance never straddles a cut.
- **Refit:** for each candidate decision set, a spec is drafted from the first part. Candidates
  are the run's own decisions, the evidence default, and the run's decisions with one deviation
  reverted.
- **Start state:** cases in progress at the cut become the start state (variant and current
  activity, no case IDs).
- **Scoring:** each candidate is compiled and simulated with 30 seeded replications against the
  rest of the log. The loss is the mean bias of completed cases, flow time and time in system,
  averaged over the three cuts.
- **Rule:** a deviation is kept only if reverting it raises the loss by more than 2 points. Ties
  revert. Margins 0 and 1 were tested and change nothing material.
- **Window-start decisions (`initial_burst`):** these are scored on the full block. The split
  candidates use the default for them, so no burst is injected at a cut.
- **Per-variant exits:** removing evidence exits from any variant is a deviation. A revert
  restores exactly those variants.
- **Robustness:** a log schema whose end-time column equals its start-time column is normalised.
  If the spec candidate and the default both fail validation, nothing is reverted and the run is
  flagged `validation_failed`.

**What it writes.** The gate runs at the end of every successful compiler-mode run
(`experiment.py`). It writes `experiment_results/decision_gate.json`, replaces the spec and
`simulation.py` with the gated versions, and keeps the originals as `*_ungated.*`. Switches:
`DECISION_GATE=off` and `DECISION_GATE_KEYS`. Cost: a few minutes of CPU per run, no LLM calls.

**Versions.** First version 2026-11-06, with 4 decisions and an all-or-nothing early-exit
decision. `initial_burst` was added 2026-11-30, per-variant exits 2026-12-02.

### 3.6 Robustness, telemetry, infrastructure
- **Prompts:** rendered from the tool factories, with start-up tool checks.
- **Sandbox and budgets:** sandboxed `run_python` with a call budget.
- **Context handling:**
  - Context clearing of old tool calls.
  - An escalating context-overflow guard on every agent (2026-11).
  - Stream timeout, thinking budget and truncation retry.
  - Non-fatal tool errors and spec locking.
- **Records:**
  - Telemetry for tool I/O, latency, retries and guards.
  - A human-in-the-loop decision log.
  - `run_info.json` written on every exit, interrupts included.
  - `--resume-run`.
- **Serving:** vLLM with endpoint and model pinning instead of Ollama.
- **Batch jobs:** replication with tests run first, a rolling pool, a per-run wall-clock limit
  (now 7 h), 4 runs at a time, explicit run queues, and the GPU released when LLM work ends.

### 3.7 Context files
- **Blocks B and C:** the full context files are unchanged from v1.
- **Block A:** the full context file was revised on 2026-11-30. Two lines (truncation; initial
  burst) caused systematic overrides. The original is kept as `user_context_orig.md`,
  identical to `main`.
- **All blocks:** semantics-only files were added (3.3).

## 4. Experiment setup

| Item | v1 (paper) | v2 |
|---|---|---|
| LLM | Qwen 3.6 27B via Ollama | Qwen3.6-27B BF16 via vLLM on 1× A100 80 GB; also Qwen3.8-27B (INT4 test runs, single-agent control) |
| vLLM | – | max length 131,072; 16 sequences; prefix caching; MTP speculative decoding (3 tokens) |
| Temperature | see paper | 0.2 |
| Code generation | LLM-written | compiler (join = end) |
| Context | full context files | full and semantics-only (ablation) |
| Runs | 1 per block | k = 5 per block × context (30 per replication) |
| Training blocks | A, B, C | A, B, C |

**Scoring** (`evaluate_v2.py` from `main`, via `analysis/score_all.py` and
`analysis/score_gated_runs.py`). Every model is simulated with 100 replications on every target
block; the bias is the KPI's relative error against that block's ground truth, in %. KPIs:
completed cases, flow time of completed cases, overlapping steps per case, time in system.
Model × target pairs are grouped as:

- **In-sample:** the model's own block.
- **Cross-block:** the other two training blocks.
- **Hold-out H1–H5:** five untouched blocks from two unused days. The code was frozen (tag
  `holdout-freeze-v1`) and the extraction rules fixed before scoring.
- **Hold-out G1:** tier-2 block from 2021-06-23 with 13 cases. Selection rules were frozen before
  extraction (tag `holdout2-freeze`).

"Hold-out (pooled)" combines H1–H5 and G1.

**Comparison arms.**
- v1 paper models.
- Deterministic discovery: v2's drafting tools with all evidence defaults, no LLM.
- Deterministic naive.
- SIMOD one-shot and optimised.
- Single-agent control (5.4).

## 5. Experiments (chronological)

### 5.1 First v2 test runs (Qwen3.8-27B AWQ-INT4, 2026-10-16)
In-sample comparison per block against the paper models (`results/compare_runs_all.txt`).
- **Spec fidelity:** LLM-written code lost fidelity to its own spec (block C: +36 % as LLM code
  vs −7 % compiled), so the compiler became the default.
- **Discovery:** the deterministic discovery arm had ≤ 10 % flow-time bias in-sample on every
  block.
- **Context overrides:** the remaining LLM errors were spec decisions following the context file
  over the tool evidence, for example removing early exits under "absence = truncation".
- These runs were later found to be confounded by prompt leakage (3.3).

### 5.2 Model isolation with the paper's model (Qwen3.6-27B BF16, n = 3 per context, 2026-10-19)
After leakage removal and evidence binding. Flow time, mean %, in-sample / cross-block / hold-out
H1–H5:

| Arm | Flow time |
|---|---|
| v1 paper models | 50.1 / 45.7 / 27.4 |
| v2, full context | 11.7 / 13.9 / 22.3 |
| v2, semantics-only | 8.6 / 11.4 / 17.4 |
| Deterministic discovery | 13.0 / 16.5 / 14.7 |

With the same model, the v2 pipeline cuts in-sample flow-time bias from 50 % to 9–12 %.

### 5.3 v2 pre-gate: k = 5 replication, tier-2 hold-out, optimised SIMOD (2026-10-21)
- **Runs:** 30 runs (5 per block × context), 26 completed. 4 were stopped by the 5 h limit;
  their models were compiled and scored.
- **Scores:** `results/final_v1/` (the directory name predates the version naming).
- **Context:** semantics-only is better in-sample (flow-time median 2.5 vs 8.0 %, Mann-Whitney
  p = 0.025) and reduces run-to-run spread. The difference comes from block A's full context,
  which removes early exits (in-sample completed cases +203 % vs +7 %).
- **Hold-out:** deterministic discovery stays best (H1–H5 14.2 vs 18.6 %; G1 7.9 vs 13.1 %).
- **SIMOD** is not competitive on these short logs.
- **Compiler join = next** (post-hoc) changes little.

### 5.4 Single-agent control (2026-10-23 … 26)
**Setup.** One LLM agent with a persistent Python sandbox, a condensed task prompt with a generic
DES checklist and the same output contract; no pipeline tools, no spec. Same data and contexts,
8 h limit (`single_agent_experiment.py`, `results/score_single_agent/`).

Flow time, mean / median %:

| Model, context | Runs | Crash in scoring | In-sample | Cross-block | H1–H5 | G1 |
|---|---|---|---|---|---|---|
| Qwen3.6, full | 15 | 8 | 217.3 / 229.9 | 241.4 / 253.3 | 153.9 / 156.3 | 113.3 / 120.3 |
| Qwen3.6, semantics | 18 | 5 | 127.6 / 24.6 | 91.0 / 21.2 | 66.4 / 38.0 | 51.3 / 17.3 |
| Qwen3.8, full | 10 | 3 | 139.3 / 139.3 | 152.3 / 152.3 | 104.4 / 103.5 | 95.8 / 95.8 |
| Qwen3.8, semantics | 11 | 4 | 74.6 / 54.5 | 43.9 / 31.1 | 24.9 / 8.3 | 28.2 / 8.4 |

Most Qwen3.8 runs hit the limit. The task decomposition, not the model alone, makes the task
tractable, so work continued on the v2 multi-agent pipeline.

### 5.5 Section-swap ablation of the v2 pre-gate runs (2026-11-06)
**Setup.** In each of the 30 runs, one spec section was replaced by the deterministic-discovery
version, recompiled and scored (`results/section_ablation*`).

- **Full context:**
  - The early-exit section causes most of the harm: flow time −10.3 / −15.5 / −4.9 points
    (in / cross / hold-out) when swapped.
  - In-sample completed-case bias drops from 75.4 to 8.4 %.
  - The cause: 3 block-A runs set exits to 0 following "absence = truncation".
- **Semantics-only:**
  - LLM sections are about neutral, except the concurrency pairs.
  - Removing them gives 9.7 / 14.6 / 10.4 % flow time against 4.5 / 13.1 / 17.7 %: better on
    hold-out, worse in-sample. The overlap KPI then becomes 100 % off.
- **Control policies and initial state:** no effect.
- **Hold-out under-completion:** every arm underpredicts hold-out completions. Mid-process stops
  are block-specific (A 10/18, B 24/38, C 24/37 vs H2 7/32, G1 4/13). Part are rejections at
  human review: `human_workstation_green_button_pressed = 0` means the case never completes,
  which happens in 14 of 30 reviews in B and 0–20 % elsewhere. The semantics context calls this
  column "not needed".

### 5.6 Decision gate, offline on the v2 pre-gate runs (2026-11-06)
First gate version (4 decisions, `results/decision_gate/`). Flow time, mean %, in / cross /
hold-out pooled:

| Arm | Ungated | Gated |
|---|---|---|
| Full context | 16.8 / 28.4 / 21.9 | 10.5 / 17.9 / 16.3 |
| Semantics-only | 4.5 / 13.1 / 17.7 | 6.0 / 14.4 / 13.3 |

- Full context, in-sample completed cases: 75.4 → 7.4 %.
- Reverted: full context — concurrency pairs 11×, early exits 3×; semantics-only — concurrency
  pairs 15×.

### 5.7 v2 with the in-run gate: new k = 5 replication ("step 5", 2026-11-06 … 12)
- **First pass:** 30 fresh runs, 6 at a time with a 5 h limit; 20 completed.
- **Re-runs:** the 10 cut-off runs were re-run 4 at a time; 8 completed. The 2 block-C runs cut
  off again were gated offline. The cut-off runs had complete specs and were still in the
  evaluate-and-refine loop; block C is the slowest block.
- **Gate decisions:**
  - Concurrency pairs were reverted in most block-A and block-B runs.
  - Block-C runs mostly matched the defaults.
  - Block-A full-context runs again removed early exits (9 of 10 runs), and 2 added a
    double-counted burst of 8 arrivals at window start. Context line: "initial near-simultaneous
    burst (first 8 cases)"; the fitted burst sizes already contain it.
- **Results:** `results/gated_v2_final/`. Tie margins 0 / 1 / 2 give near-identical flow time and
  completed cases, so 2 was kept.

### 5.8 Gate extensions and the block-A context revision (2026-11-30 … 12-02)
- **Initial burst.** A section swap of the two burst runs showed the arrivals section alone
  drives their bias (in-sample flow time 59.5 → 4.2 % and 63.7 → 22.3 %). The new
  `initial_burst` decision reverts both (`results/gated_v3_offline/`).
- **Revised block-A context, 5 fresh full-context runs** (`results/ctxA_rev/`):
  - All completed in 1.7–4.6 h. None added a burst, and none removed exits for every variant.
  - But 2 of 5 kept exits only for variants with human-review rejections. They read the revised
    line's example ("e.g. rejected at the human workstation") as the only allowed cause.
  - Those 2 runs have 200–250 % in-sample completed-case bias, invisible to the all-or-nothing
    exit decision.
- **Per-variant exits** (`results/gated_v4_offline/`):
  - Both runs reverted.
  - The 5 runs go from 20.7 / 43.6 / 17.0 to 10.6 / 20.8 / 10.2 % flow time (in / cross /
    hold-out pooled).
  - In-sample completed cases go from 99.2 to 16.3 %; hold-out from 52.8 to 71.3 %, the general
    hold-out under-completion.
  - The 30 step-5 runs are unchanged.
- **Verdict stability.** Seeded validation is reproducible at 30 replications. One close verdict
  (35.0 vs 40.2) flips at 10 replications.
- **Schema bug.** Two runs stored a log schema with end column = start column. Every gate refit
  then failed (no durations), and validation returned no score. Fixed by the normalisation in
  3.5.

## 6. Results: v1 vs v2

Step-5 runs with the original context files, re-gated offline with the current gate
(`results/gated_v4_offline/`, `REGATE=1`). Baselines are from `results/final_v1/`. Values are
mean / median bias in %. Pairs per LLM arm: 15 / 30 / 75 / 15. One model per block for the
paper, deterministic and SIMOD arms: 3 / 6 / 15 / 3.

**Flow time of completed cases**

| Arm | In-sample | Cross-block | H1–H5 | G1 |
|---|---|---|---|---|
| **v1 paper models** | 49.7 / 35.9 | 46.0 / 42.3 | 28.0 / 11.8 | 88.7 (n = 1) |
| v2 pre-gate, full | 16.8 / 8.0 | 28.4 / 15.6 | 22.9 / 19.3 | 16.5 / 13.7 |
| v2 step 5 ungated, full | 21.5 / 4.6 | 38.6 / 12.6 | 26.3 / 19.6 | 18.0 / 13.7 |
| **v2, full** | **7.8 / 5.9** | **16.3 / 11.9** | 14.8 / 13.1 | 8.5 / 7.9 |
| v2 pre-gate, semantics | 4.5 / 2.5 | 13.1 / 13.5 | 18.6 / 19.4 | 13.1 / 13.7 |
| v2 step 5 ungated, semantics | 4.6 / 1.8 | 13.3 / 11.0 | 16.9 / 15.8 | 11.3 / 11.0 |
| **v2, semantics** | 7.1 / 4.0 | 17.1 / 16.4 | **14.0 / 12.9** | **7.5 / 4.8** |
| Deterministic discovery | 5.8 / 3.6 | 17.5 / 17.1 | 14.2 / 14.3 | 7.9 / 5.1 |
| Deterministic naive | 86.9 / 77.1 | 83.9 / 92.0 | 29.7 / 27.5 | 15.1 / 15.3 |
| SIMOD one-shot | 41.2 / 52.6 | 47.1 / 52.0 | 44.0 / 49.8 | 29.4 |
| SIMOD optimised | 50.7 / 45.2 | 53.2 / 54.1 | 65.3 / 66.5 | 60.4 |

**Completed cases**

| Arm | In-sample | Cross-block | H1–H5 | G1 |
|---|---|---|---|---|
| **v1 paper models** | 177.2 / 23.2 | 42.4 / 33.5 | 51.6 / 42.8 | 7.6 (n = 1) |
| v2 pre-gate, full | 75.4 / 6.8 | 73.4 / 82.4 | 33.6 / 27.3 | 53.4 / 57.9 |
| **v2, full** | 7.9 / 3.0 | 65.8 / 64.9 | 35.6 / 27.0 | 67.7 / 58.9 |
| v2 pre-gate, semantics | 8.2 / 10.4 | 69.9 / 53.5 | 30.6 / 22.7 | 64.3 / 58.4 |
| **v2, semantics** | 4.4 / 3.3 | 64.9 / 55.3 | 33.2 / 22.7 | 66.2 / 58.9 |
| Deterministic discovery | 3.2 / 3.3 | 62.5 / 55.2 | 33.5 / 22.7 | 66.2 / 58.9 |

**Overlapping steps per case** (v1 models have no intra-case overlap: 100 % everywhere)

| Arm | In-sample | Cross-block | H1–H5 | G1 |
|---|---|---|---|---|
| v2 pre-gate, full | 18.5 / 11.5 | 22.2 / 20.0 | 23.9 / 19.1 | 22.7 / 22.3 |
| **v2, full** | 43.4 / 23.0 | 42.8 / 19.7 | 46.1 / 25.0 | 50.3 / 32.8 |
| v2 pre-gate, semantics | 33.3 / 22.4 | 32.4 / 30.2 | 31.6 / 25.9 | 20.5 / 17.6 |
| **v2, semantics** | 45.8 / 23.0 | 44.8 / 21.9 | 47.8 / 28.4 | 52.1 / 32.8 |
| Deterministic discovery | 42.2 / 23.0 | 41.6 / 19.7 | 45.6 / 22.7 | 51.9 / 32.8 |

**v2 stage by stage** (flow time, mean %, in / cross / hold-out pooled):

| Stage | Full context | Semantics-only |
|---|---|---|
| v1 paper models (full context) | 49.7 / 46.0 / 31.8 | – |
| v2 pre-gate | 16.8 / 28.4 / 21.9 | 4.5 / 13.1 / 17.7 |
| v2 pre-gate + gate (offline, 4 decisions) | 10.5 / 17.9 / 16.3 | 6.0 / 14.4 / 13.3 |
| Step 5 ungated | 21.5 / 38.6 / 24.9 | 4.6 / 13.3 / 15.9 |
| Step 5, in-run gate (4 decisions) | 12.8 / 20.6 / 17.2 | 7.1 / 17.1 / 12.9 |
| **v2: step 5, current gate** (+ initial burst, per-variant exits; offline) | **7.8 / 16.3 / 13.7** | 7.1 / 17.1 / 12.9 |
| Deterministic discovery | 5.8 / 17.5 / 13.1 | |

The v1 pooled hold-out value weights H1–H5 (15 pairs) and G1 (1 pair).

## 7. Reading the results

1. **v1 → v2.**
   - In-sample flow-time bias falls from about 50 % to 7–8 %, and in-sample completed cases from
     177 % to 4–8 %.
   - Mean flow-time bias on H1–H5 halves (28.0 → 14–15 %). The median does not improve
     (v1 11.8 vs v2 12.9–13.1 %): v1 is either close or far off, while v2 is consistently
     moderate.
   - G1 improves from 88.7 % to 7.5–8.5 %, though the v1 figure is a single pair.
   - The v1 models had no intra-case overlap. v2 models it, but the gate gives back part of
     that gain (below).
2. **Within v2, the gate makes the full-context arm usable.** It removes the context-driven
   overrides: in-sample completed cases go from 91 to 8 % against the same runs ungated, and
   flow-time bias falls by 44–64 % on every tier.
3. **For the semantics-only arm, the gate shifts accuracy from in-sample to hold-out.** Hold-out
   flow time improves (H1–H5 16.9 → 14.0 %, G1 11.3 → 7.5 %); in-sample (4.6 → 7.1 %) and
   cross-block (13.3 → 17.1 %) get worse. Nearly all of this is the concurrency reverts.
4. **v2 now matches deterministic discovery on hold-out but does not beat it.** Without the gate,
   the LLM's deviations from the evidence cost accuracy on untouched data. With it, the LLM arms
   reach the deterministic level, and the full-context arm beats it cross-block.
5. **Overlap fidelity is the gate's price.** The gated arms reproduce the deterministic
   baseline's overlap error (42–52 %). Excluding `concurrent_pairs` via `DECISION_GATE_KEYS`
   keeps the LLM's overlap modelling, at the hold-out flow-time cost seen in 5.5.
6. **Completed cases don't transfer for any arm.** Cross-block is about 65 % and G1 about 66 %
   for v2 and the deterministic baseline. v1 is lower cross-block (42 %) and on G1 (7.6 %, one
   pair), but at 177 % in-sample. Its cross-block figure reflects errors that happen to cancel
   rather than a fitted model. The transfer gap comes from the logs differing between blocks
   (window length, early-exit and rejection shares), not from a decision the LLM makes.

## 8. Limitations
- One model family (Qwen3.6 and Qwen3.8), one factory, one tier-2 block (G1, 13 cases). The v1
  G1 value rests on a single model × block pair.
- The model is Qwen3.6-27B in both versions, but v1 ran on Ollama and v2 on vLLM with the BF16
  checkpoint, so checkpoint precision and serving stack may differ.
- The current-gate numbers in section 6 come from re-gating the step-5 runs offline. The
  initial-burst and per-variant exit checks have not yet run inside a fresh run with the
  original context files.
- The gate's validation is in-sample to the training block, and close verdicts depend on the
  number of replications.
- The block-A context was revised after seeing block-A results; runs with the revised file are
  not an untouched comparison.
- Block C runs are long (2 of 5 re-runs exceeded 5 h at 4 runs at a time); the limit is now 7 h.

## 9. Open decisions and next steps
1. **Block-A context file.** Recommendation: revert to `user_context_orig.md`, the file on
   `main` and in the paper. Every full-context run then uses the user's input as given, and the
   gate does the correcting. Further rewording would mean tuning an evaluation input until the
   LLM behaves.
2. **Confirmation run (about 7 GPU hours).** 5 block-A full-context runs with the original
   context and the current in-run gate.
3. **Concurrency in the gate.** Decide whether overlap fidelity or hold-out flow time matters
   more (`DECISION_GATE_KEYS`).
4. **Hold-out completions.** An explicit quality-reject mechanism at human review (green button),
   and revising the semantics context's "not needed" note on that column.

## 10. Artefacts

| What | Path |
|---|---|
| Implementation log (chronological) | `results/IMPLEMENTATION_NOTES.md` |
| First v2 test runs | `results/compare_runs_all.txt`, `results/deterministic/` |
| Model isolation (n = 3) | `results/score_all/`, `results/score_simod/`, `results/score_all_v2/` |
| Hold-out blocks and rules | `data/holdout/`, `data/holdout2/`, `results/holdout*/` |
| v2 pre-gate k = 5 | `results/final_v1/` (join = end), `results/final_v2/` (join = next) |
| Single-agent control | `results/score_single_agent/` |
| Section-swap ablation | `results/section_ablation/`, `results/section_ablation_conc_{end,next}/` |
| Gate on v2 pre-gate runs | `results/decision_gate/` |
| Step 5 (in-run gate) | `results/gated_v2/` (interim), `results/gated_v2_final/` |
| Re-gated with initial burst | `results/gated_v3_offline/` |
| Revised block-A context runs | `results/ctxA_rev/` |
| Re-gated with current gate (35 runs) | `results/gated_v4_offline/` |
| Spec, compiler, discovery, verification, gate | `src/genai4simpy_agent/{spec,spec_drafting,compiler,verification,decision_gate}.py`, `src/data_extraction_tools/{eventlog,discovery,routing}.py` |
| Single agent | `src/single_agent/`, `single_agent_experiment.py` |
| Scoring and analysis | `analysis/score_all.py`, `analysis/score_gated_runs.py`, `analysis/section_ablation.py`, `analysis/decision_gate_offline.py` |
| Run scripts | `scripts/batch_replicate.sbatch`, `scripts/batch_resume.sbatch`, `scripts/batch_single_agent.sbatch`, `scripts/cpu_score_gated.sbatch` |
