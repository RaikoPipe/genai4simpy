# Control Policies Spec

## Queue Discipline

- **hbw**: priority
- **vgr**: fifo

## Priority Order

- **hbw**: /hbw/store_empty_bucket > /hbw/unload

## Release Rule
- open (bursty releases)


## Intra-Case Concurrency
- /hbw/get_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket


## Evidence

- hbw_fifo_agreement: 0.508
- vgr_fifo_agreement: 1.0
- hbw_best_rule: case_age
- vgr_best_rule: FIFO
- overlapping_steps_per_completed_case: None