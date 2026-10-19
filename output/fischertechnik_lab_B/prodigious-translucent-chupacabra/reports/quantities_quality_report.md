# Quantities & Quality Report — Fischertechnik Lab B

## Scope

This report summarises quantity and quality statistics extracted from the cleaned event log
(1 383 lifecycle rows, 461 completed activity instances, 38 cases across 9 variants).

## Quantity Statistics

### Batch Size

**No batch/quantity columns are present in the event log.** Each case corresponds to a single
workpiece/order processed through the system. There is no evidence of batch processing; all
activities operate on individual workpieces.

- **Batch size:** 1 (unit processing)
- **Cases:** 38 unique workpieces
- **Activity instances per case:** mean = 12.1, median = 13, range = [1, 21]

### Cases per Variant

| Variant | Cases | Instances |
|---------|-------|-----------|
| WF_101  | 6     | 83        |
| WF_102  | 5     | 48        |
| WF_103  | 5     | 57        |
| WF_104  | 5     | 59        |
| WF_105  | 4     | 44        |
| WF_108  | 3     | 40        |
| WF_109  | 4     | 53        |
| WF_1106 | 4     | 46        |
| WF_1107 | 2     | 31        |

## Quality Statistics

### Overall Success Rate

| Outcome | Count | Rate   |
|---------|-------|--------|
| Success | 452   | 98.0%  |
| Failure | 9     | 2.0%   |

### Failure Rate by Resource

| Resource | Instances | Failures | Failure Rate |
|----------|-----------|----------|--------------|
| wt_1     | 27        | 4        | 14.8%        |
| hbw_2    | 74        | 4        | 5.4%         |
| vgr_1    | 85        | 1        | 1.2%         |
| All others | 275     | 0        | 0.0%         |

Failures are concentrated on three resources:
- **wt_1** (waterjet): 4 failures across 3 cases (WF_104_8 × 2, WF_109_6, WF_1107_7)
- **hbw_2** (band saw): 4 failures across 4 cases (WF_102_15, WF_102_17, WF_104_8, WF_104_9)
- **vgr_1** (conveyor): 1 failure (WF_102_16)

### Failure Rate by Activity

| Activity | Instances | Failures | Failure Rate |
|----------|-----------|----------|--------------|
| /wt/pick_up_and_transport | 41 | 4 | 9.8% |
| /hbw/store_empty_bucket | 37 | 2 | 5.4% |
| /hbw/unload | 38 | 2 | 5.3% |
| /vgr/pick_up_and_transport | 127 | 1 | 0.8% |
| All others | 243 | 0 | 0.0% |

### Failure Rate by Variant

| Variant | Instances | Failures | Failure Rate |
|---------|-----------|----------|--------------|
| WF_104  | 59        | 4        | 6.8%         |
| WF_102  | 48        | 3        | 6.2%         |
| WF_1107 | 31        | 1        | 3.2%         |
| WF_109  | 53        | 1        | 1.9%         |
| WF_101  | 83        | 0        | 0.0%         |
| WF_103  | 57        | 0        | 0.0%         |
| WF_105  | 44        | 0        | 0.0%         |
| WF_108  | 40        | 0        | 0.0%         |
| WF_1106 | 46        | 0        | 0.0%         |

### Failure Detail (9 instances)

| # | Case | Activity | Resource | Variant |
|---|------|----------|----------|---------|
| 1 | WF_102_15 | /hbw/store_empty_bucket | hbw_2 | WF_102 |
| 2 | WF_104_8 | /hbw/store_empty_bucket | hbw_2 | WF_104 |
| 3 | WF_104_8 | /wt/pick_up_and_transport | wt_1 | WF_104 |
| 4 | WF_104_8 | /wt/pick_up_and_transport | wt_1 | WF_104 |
| 5 | WF_104_9 | /hbw/unload | hbw_2 | WF_104 |
| 6 | WF_102_16 | /vgr/pick_up_and_transport | vgr_1 | WF_102 |
| 7 | WF_102_17 | /hbw/unload | hbw_2 | WF_102 |
| 8 | WF_109_6 | /wt/pick_up_and_transport | wt_1 | WF_109 |
| 9 | WF_1107_7 | /wt/pick_up_and_transport | wt_1 | WF_1107 |

### Retry Behaviour

Failed operations are retried as new activity instances of the same case:
- **WF_104_8**: Two consecutive `/wt/pick_up_and_transport` failures on `wt_1`, followed by a successful retry on the same resource.
- **WF_109_6**: One `/wt/pick_up_and_transport` failure on `wt_1`, followed by a successful retry.
- **WF_1107_7**: One `/wt/pick_up_and_transport` failure on `wt_1`, followed by a successful retry.

Cases with failures still progressed through the remainder of their routing (no case was abandoned).

## Yield

No explicit yield/scrap columns exist in the event log. The 98.0% success rate on activity
instances serves as a proxy for process yield. No cases were scrapped or abandoned after
failure; all failed operations were either retried or the case continued to subsequent steps.

## Modelling Implications

1. **Unit processing only** — no batch size parameter needed.
2. **Overall failure probability ≈ 2%** — can be modelled as a small per-activity failure rate.
3. **Resource-specific failures** — `wt_1` (14.8%) and `hbw_2` (5.4%) have elevated failure rates;
   consider resource-specific failure probabilities in the simulation.
4. **Retries are immediate** — failed operations are retried on the same resource within the
   same case lifecycle.
5. **No scrap** — failed operations do not terminate the case; the workpiece continues processing.
