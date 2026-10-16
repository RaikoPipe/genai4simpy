Here is the context on how to interpret the data in the manufacturing event log
(data semantics only — no modelling decisions; derive those from the data):

- Each activity execution appears as up to three rows linked by identifier:id: 'scheduled'
  (the request is queued at the resource), 'start' (service begins) and 'complete' (service ends;
  lifecycle:state on this row is 'success' or 'failure').
- Service time = operation_end_time − time:timestamp on the 'start' row.
  complete_service_time spans scheduled → complete and therefore includes queueing delay.
- planned_operation_time is the nominal (planned) duration of the operation, not the observed one.
- response_status_code gives failure detail: 418 = precondition not met, 401 = not authorised.
- A retry of a failed operation appears as a new activity instance of the same case.
- org:resource is the executing machine; the suffix _1 / _2 denotes the shop floor.
- process_model_id is the product variant (workflow model); case identifies one workpiece/order.
- human_workstation_green_button_pressed is sparse and not needed.
