# Assumptions

The following modelling assumptions were made during Phase 2 — Topology & Control-Logic Discovery:

1. **Small sample size:** Only 3 of 18 cases are complete; routing for incomplete variants is based on longest observed partial sequences and may be incomplete.

2. **Early exits vs truncation:** 12 cases end inside the window without reaching `/hbw/store`; these are modelled as early exits (scrap/abandonment) rather than window truncation.

3. **WF_104 mid-process entry:** WF_104 cases lack the initial `/hbw/unload` step, suggesting they entered the system already in progress; the first observed step is `/vgr/pick_up_and_transport`.

4. **Unit capacity:** Resource capacity is 1 for all 15 machines; no shared resource pools beyond the hbw priority queue.

5. **hbw priority queue:** The hbw resource class uses activity-based priority queue discipline (store > store_empty_bucket > get_empty_bucket > unload) based on 97.1% agreement vs 55.9% for FIFO.

6. **FIFO for other resources:** All other resource classes (vgr, mm, ov, sm, wt, dm, pm, hw) use FIFO queue discipline.

7. **Bursty arrivals:** Release pattern is open with bursty arrivals: 7 bursts of mean size 2.57, with burst IAT ~1.6s and gap IAT ~377.5s.

8. **Intra-case concurrency:** Three concurrent step pairs exist: `/hbw/store_empty_bucket` || `/ov/burn`, `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`, `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`.

9. **Extraneous waiting dominates:** 64.4% of overall waiting time is extraneous (resource idle while case waits), indicating hand-off/transport delays dominate queueing.

10. **Retry on failure:** Failed operations (8 of 192 instances) are retried as new activity instances of the same case; failures are not modelled as early exits.

11. **Uniform variant mix:** The variant mix is uniform (1/9 each) based on 18 released cases; this may not reflect the true long-run mix due to the small sample.

12. **Right-censored exclusion:** Right-censored cases (WF_104_21, WF_108_18, WF_109_16) are excluded from routing estimation but included in service time estimation.
