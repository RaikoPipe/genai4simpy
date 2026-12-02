# Proposal implementation — test results (Qwen3.8-27B AWQ-INT4, vLLM + MTP, 1×A40)

Scores: evaluate_v2, M=300, bias vs ground truth of the same block (in-sample).
Full table: `results/compare_runs_all.txt`; deterministic references incl. cross-block: `results/deterministic/`.

| Block | Arm | Completed | Flow time | Time in system | Overlap/case |
|---|---|---|---|---|---|
| A | paper model | +500% | +84% | +83% | 0 |
| A | new, round 1 (LLM code) | +479% | +51% | +32% | 0.92 |
| A | new, round 2 (compiler) | +407% | +106% | +78% | 0.88 |
| A | deterministic discovery (no LLM) | −2% | +10% | −18% | 0 |
| B | paper model | −8% | +37% | +29% | 0 |
| B | new, LLM code | +10% | +10% | +9% | 0.93 |
| B | new, same spec compiled | +8% | +6% | +5% | 1.78 |
| B | deterministic discovery | +1% | +1% | −3% | 1.24 |
| C | paper model | −22% | +31% | +27% | 0 |
| C | new, round 1 (LLM code) | −8% | +36% | +28% | 0.88 |
| C | new, round 1 spec compiled | +0.4% | −7% | −17% | 2.44 |
| C | new, round 2 (compiler, stopped mid-revision) | +83% | +33% | +43% | 1.42 |
| C | deterministic discovery | −4% | −0.3% | −15% | 1.52 |

GT overlap per completed case: A 1.67, B 1.57, C 1.46.

Findings
1. Control-logic discovery (priority at hbw, intra-case concurrency, early exits, burst arrivals) removes the
   flow-time bias when applied as the evidence says (deterministic arm: |bias| ≤ 10 % in-sample on all blocks).
2. LLM-written code loses spec fidelity (C: +36 % LLM code vs −7 % compiled, same spec) → compiler is now default.
3. Remaining LLM error is spec decisions following the context files over the tool evidence
   ("absence = truncation" in A/C context → early exits removed; A two-phase arrivals → +41 % implied releases).
   `check_spec_against_evidence` flags these; the agents keep them because the context is declared authoritative.
4. LLM evaluator leniency: round-1 C evaluator relaxed a metamorphic oracle to declare PASS → verdicts are now deterministic.

---

# Follow-up after the impact assessment (2026-10-16 … 2026-10-19)

Changes: leakage removed (regression test over all prompts/tool schemas), binding tool evidence
(justified + logged overrides), semantics-only context files, run_info on interrupt, code frozen
(`holdout-freeze-v1`) and scored once on 5 untouched blocks (data/holdout, two unused days),
SIMOD one-shot baseline, compiler v2 (post-hoc, see below).

New LLM runs: **Qwen3.6-27B BF16 (the paper's model), T=0.2**, compiler mode, binding evidence;
3 runs with the full context files, 3 with semantics-only contexts (5 complete, 1 interrupted
in a Phase-5 loop with its model compiled). Scores: `results/score_all/` (frozen compiler v1),
`results/score_simod/`, post-hoc v2: `results/score_all_v2/`.

Flow time of completed cases, |bias| % mean / median (n = block pairs):

| Arm | In-sample | Cross-block (A/B/C) | Hold-out (A/B/C → H1–H5) |
|---|---|---|---|
| Paper models (Qwen3.6, old pipeline) | 50.1 / 36.3 | 45.7 / 41.6 | 27.4 / 11.7 |
| New pipeline, Qwen3.6, full context | 11.7 / 8.1 | 13.9 / 10.7 | 22.3 / 19.8 |
| New pipeline, Qwen3.6, semantics-only context | 8.6 / 9.4 | 11.4 / 10.2 | 17.4 / 17.0 |
| Deterministic discovery (no LLM) | 13.0 / 12.4 | 16.5 / 15.8 | 14.7 / 13.6 |
| Deterministic naive | 45.7 / 34.4 | 85.5 / 91.1 | 31.9 / 27.6 |
| SIMOD one-shot (default settings) | 40.9 / 46.6 | 47.5 / 52.5 | 45.1 / 50.3 |

Completed cases in-sample: paper 177 % mean / 21 % median → new pipeline (Qwen3.6) 0.8 / 0.5 %.

Findings
1. Model isolation: with the paper's own model the new pipeline cuts in-sample flow-time bias
   from 50 % to 9–12 %; the earlier Qwen3.8 runs were confounded (leakage, LLM-written code).
2. The LLM arm now matches deterministic discovery in-sample and cross-block (the assessment's
   negative gap is closed); on hold-out transfer discovery is still best (14.7 vs 17.4 %).
3. Context ablation (n = 3 per arm): semantics-only contexts are slightly better than the full
   context files at every level, consistent with the context files driving errors.
4. Untouched hold-out, models built on each hold-out block itself: discovery is not clearly better
   than naive on flow time (18 vs 20 % mean) but better on completed cases (16 vs 27 %); it
   underestimates flow time on 4/5 blocks.
5. Post-hoc compiler v2 (background steps joined before the next sequential step; found by the
   evaluator agent): modest gains (hold-out discovery 14.7 → 13.6 %, semantics LLM arm
   17.4 → 15.7 %), but overlap is now too low and the hold-out flow underestimation remains, so
   overlap explains only part of it. v2 numbers are not an untouched-data result.
6. SIMOD with default one-shot settings is a weak baseline on these short logs (no variant label
   or failure outcome; calendars from ≤ 1.5 h windows); an optimised SIMOD run is still open.

Still open: k ≥ 5 runs per condition (now n = 3), an optimised SIMOD baseline, a further untouched
data set to test compiler v2 and the remaining hold-out flow underestimation.

---

# k = 5 replication, tier-2 hold-out, optimised SIMOD (2026-10-20 … 21)

30 runs with Qwen3.6-27B BF16 (T=0.2, compiler mode, in-run compiler v1): 5 per block × context
(full / semantics-only); 26 completed, 4 stopped by the 5 h wall-clock cap (models compiled, scored).
Tier-2 hold-out (rules fixed and code tagged `holdout2-freeze` before extraction) yielded one block, G1
(2021-06-23, 13 cases). Scores: `results/final_v1/` (frozen), `results/final_v2/` (post-hoc compiler v2).

Flow time of completed cases, |bias| % mean / median (n = model × block pairs):

| Arm | In-sample (15) | Cross-block (30) | Hold-out H1–H5 (75) | Hold-out G1 (15) |
|---|---|---|---|---|
| Paper models (n = 3/6/15/1) | 49.7 / 35.9 | 46.0 / 42.3 | 28.0 / 11.8 | 88.7 |
| New pipeline, full context | 16.8 / 8.0 | 28.4 / 15.6 | 22.9 / 19.3 | 16.5 / 13.7 |
| New pipeline, semantics-only context | **4.5 / 2.5** | **13.1 / 13.5** | 18.6 / 19.4 | 13.1 / 13.7 |
| Deterministic discovery (n = 3/6/15/3) | 5.8 / 3.6 | 17.5 / 17.1 | **14.2 / 14.3** | **7.9 / 5.1** |
| Deterministic naive | 86.9 / 77.1 | 83.9 / 92.0 | 29.7 / 27.5 | 15.1 / 15.3 |
| SIMOD one-shot | 41.2 / 52.6 | 47.1 / 52.0 | 44.0 / 49.8 | 29.4 |
| SIMOD optimised | 50.7 / 45.2 | 53.2 / 54.1 | 65.3 / 66.5 | 60.4 |

Findings
1. Context: semantics-only context is significantly better in-sample (flow median 2.5 vs 8.0 %,
   Mann-Whitney p = 0.025) and cuts run-to-run spread on every block (flow SD A 39.6→9.5,
   B 8.9→3.3, C 6.0→3.2). The effect comes from block A, whose full context overrides the
   evidence on early exits (completed cases +203 % vs +7 %). Transfer differences are not
   significant (p = 0.08–0.28).
2. The LLM pipeline with semantics-only context is the most accurate arm in-sample and cross-block;
   deterministic discovery remains best on the untouched hold-out tiers (14.2 vs 18.6 %; G1 7.9 vs 13.1 %).
3. Completed cases do not transfer for any arm (hold-out |bias| ≈ 30 %, G1 ≈ 50–65 %): window
   length and early-exit shares differ between blocks.
4. SIMOD (one-shot or optimised) is not competitive on these logs; the optimised variant is worse
   than one-shot, consistent with over-fitting very short (≤ 1.5 h) logs with internal validation splits.
5. Compiler v2 (post-hoc) changes little at k = 5 (e.g. semantics hold-out 18.6 → 17.5 %).

Remaining limitations: one model family; one factory; tier-2 has a single block; hold-out flow time is
still underestimated by the discovery arm (cause only partly the concurrency join, see above).

## Single-agent baseline and decision gate (2026-11)

Single agent (one LLM + persistent Python sandbox, results/score_single_agent): Qwen3.6
in-sample flow-time |bias| 78-234 % (pipeline 4.5-16.8 %), ~1/3 of deliverables crash in scoring;
Qwen3.8 runs mostly cut by the time limit. The task decomposition is what makes Qwen usable.

Section-swap ablation (analysis/section_ablation.py, results/section_ablation*): replace one
spec section of each frozen v1 run by the deterministic-discovery version.
- full context: the LLM's early-exit override (exits = 0, following the context file's
  "absence = truncation") is the main harm (in-sample completed cases 75 % -> 8 %).
- semantics: LLM decisions ~neutral except intra-case concurrency pairs (no concurrency:
  hold-out flow 17.7 -> 10.4 %, but in-sample 4.5 -> 9.7 % and overlap KPI 100 % off).
- all arms underpredict H completions: interior case stops are block specific
  (A 10/18, B 24/38, C 24/37 vs H2 7/32, G1 4/13). Part are rejections at human review
  (human_workstation_green_button_pressed = 0 -> case never completes; B 14/30 reviews,
  other blocks 0-20 %); the semantics context calls this column "not needed".

Decision gate (src/genai4simpy_agent/decision_gate.py, results/decision_gate): decisions
(concurrent pairs, priority classes, early exits, arrival model) that deviate from the evidence
default are refit on the first 50/60/70 % of the training window and scored on the rest; a
deviation is kept only if reverting it costs > 2 points. Offline on the 30 frozen runs:
full ctx flow |bias| in/cross/hold-out 16.8/28.4/21.9 -> 10.5/17.9/16.3; semantics
4.5/13.1/17.7 -> 6.0/14.4/13.3 (overlap fidelity 33 -> 42 % off). Runs in experiment.py as a
deterministic end-of-run stage (DECISION_GATE=off, DECISION_GATE_KEYS to restrict).

## Step-5 replication, initial-burst gate, block-A context revision (2026-11)

- Step 5 (Qwen3.6 BF16, k=5 per block x context, in-run gate, 10 cut-off runs re-run at pool 4;
  2 block-C re-runs cut off again and were gated offline): results/gated_v2_final/.
  Flow |bias| % in/cross/hold-out, gated: full 12.8/20.6/17.2 (frozen v1 16.8/28.4/21.9),
  semantics 7.1/17.1/12.9 (v1 4.5/13.1/17.7); det-discovery 5.8/17.5/13.1. Tie margins 0/1 vs 2:
  no material difference (kept 2).
- Block-A full context caused two systematic overrides: early exits set to 0 ("absence =
  truncation", 9/10 runs) and an extra initial burst of 8 arrivals on top of burst sizes that
  already contain it (user_context.md line 24; flow bias ~60 % in 2 runs).
- Gate: new decision `initial_burst`, checked on the full training block (window-start decision;
  temporal-split candidates use the default for it). Offline re-gate of the 30 runs
  (results/gated_v3_offline/): full 7.8/16.3/13.7, semantics unchanged.
- data/fischertechnik_lab_A/user_context.md revised (truncation only for cases in progress at
  window end; initial burst is part of the observed burst sizes). Original kept as
  user_context_orig.md (= commit 3c13aba). Full-context block-A runs from here on use the revision.
- batch_replicate: RUN_TIMEOUT default 7h, POOL_SIZE default 4.

## Per-variant early-exit gate; revised block-A context check (2026-12)

- Revised block-A context (5 runs, job 517806): no initial burst, no all-variant exit removal, but
  2/5 runs kept exits only for human-review rejection variants (the revised line's example read
  as exhaustive) -> in-sample completed-case bias 200-250 %. results/ctxA_rev/.
- Gate decision `include_early_exits` (all-or-nothing) replaced by `exit_variants` (variants that
  keep their evidence exits; removals only; legacy key still revertible). Offline re-gate
  (results/gated_v4_offline/): both runs reverted; 5 block-A runs flow |bias| in/cross/hold
  20.7/43.6/17.0 -> 10.6/20.8/10.2, completed in-sample 99.2 -> 16.3 (hold-out 52.8 -> 71.3,
  the general hold-out under-completion). The 30 step-5 runs are unchanged (identical to v3).
- Bug fix: a spec log_schema with end_col == start_col (lifecycle layout) made every gate refit
  uncompilable (no durations) -> losses None and, before, blind reverts. normalize_schema clears
  end_col; if spec and default both fail validation the gate now reverts nothing and sets
  validation_failed.
