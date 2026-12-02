# Initial State

## WIP at Window Start

- **WIP at start:** 0 cases in progress
- **Left-censored cases:** None

## Excluded Cases

The following 3 right-censored cases are excluded from routing estimation (cut by observation window end):

| Case ID | Variant | Status |
|---------|---------|--------|
| `WF_104_21` | WF_104 | Right-censored |
| `WF_108_18` | WF_108 | Right-censored |
| `WF_109_16` | WF_109 | Right-censored |

## Notes

- The simulation starts with an empty system (no initial WIP).
- Right-censored cases are excluded from routing and variant-mix estimation but may be used for service time estimation.
- 12 incomplete interior cases are modelled as early exits (scrap/abandonment), not as initial WIP.
