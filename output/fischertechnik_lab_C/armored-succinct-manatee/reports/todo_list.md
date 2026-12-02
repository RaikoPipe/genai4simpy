# Simulation Pipeline Todo List

- [x] **Phase 0** — Resume check (completed)
- [x] **Phase 1** — Data Analysis (column mapping, log schema)
- [x] **Phase 2** — Topology & Control-Logic Discovery
- [x] **Phase 3** — Extraction Planning
- [x] **Phase 4** — Parameter Extraction
  - [x] durations-processing-times-agent
  - [x] inter-arrival-times-agent
  - [x] quantities-quality-agent (skipped per plan)
  - [x] distribution-fitting-agent
- [x] **Phase 5** — SimPy Code Generation, Verification & Evaluation (PARTIAL - compiler bugs identified)

## Final Status: PARTIAL

### Test Results
| Test | Result |
|------|--------|
| Contract Test | ✅ PASS (26/26) |
| Behavioural Check | ✅ PASS (all KPI biases ≤ 20%) |
| Metamorphic Tests | ❌ FAIL (MR1 fails) |

### Spec vs Evidence
- No deviations found between spec and deterministic evidence

### Known Issues (Compiler Bugs)
1. **CONCURRENCY_JOIN = "end"** should be `"next"` — background processes only joined at last step instead of next step
2. **yield simpy.AllOf(env, background)** missing `*` unpacking — should be `yield simpy.AllOf(env, *background)`

### Impact
- MR1 fails: adding +1 capacity at bottleneck hbw_2 increases flow time from 317.7s to 432.3s (logic error)
- Behavioural KPIs are within acceptable ranges despite bugs
- Contract tests pass

### Fix Required
The compiler template at `src/genai4simpy_agent/compiler.py` needs the two fixes above. The simulation spec is correct.