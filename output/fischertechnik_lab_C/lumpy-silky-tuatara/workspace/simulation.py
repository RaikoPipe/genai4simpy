import random
import numpy as np
import pandas as pd
import simpy

RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "ov_1": 1, "ov_2": 1,
    "mm_1": 1, "mm_2": 1,
    "wt_1": 1, "wt_2": 1,
    "sm_1": 1, "sm_2": 1,
    "hw_1": 1,
    "pm_1": 1,
    "dm_2": 1,
    "vgr_1": 1, "vgr_2": 1,
}

SIMULATION_TIME = 5461.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

SERVICE_PARAMS = {
    "/dm/cylindrical_drill":      (116.34, 0.38),
    "/dm/drill":                  (8.97, 3.11),
    "/dm/lower":                  (5311.04, 0.0028),
    "/hbw/get_empty_bucket":      (85.12, 0.47),
    "/hbw/store":                 (118.86, 0.32),
    "/hbw/store_empty_bucket":    (111.95, 0.34),
    "/hbw/unload":                (61.66, 0.64),
    "/hw/human_review":           (0.59, 71.68),
    "/mm/deburr":                 (5.93, 3.05),
    "/mm/drill":                  (3.20, 4.65),
    "/mm/mill":                   (5.15, 1.91),
    "/mm/transport_from_to":      (90.49, 0.16),
    "/ov/burn":                   (26.31, 1.20),
    "/ov/temper":                 (488.15, 0.11),
    "/pm/punch_gill":             (390.33, 0.07),
    "/pm/punch_recesses":         (82502.21, 0.0003),
    "/pm/punch_ribbing":          (12499.11, 0.0020),
    "/sm/sort":                   (20.16, 0.66),
    "/sm/transport":              (8.47, 2.40),
    "/vgr/pick_up_and_transport": (6.96, 5.56),
    "/wt/pick_up_and_transport":  (183.99, 0.17),
}

VARIANT_WEIGHTS = {
    "WF_101": 4, "WF_102": 5, "WF_103": 5, "WF_104": 3,
    "WF_105": 4, "WF_108": 3, "WF_109": 3, "WF_1106": 6, "WF_1107": 4,
}
VARIANT_NAMES = list(VARIANT_WEIGHTS.keys())
VARIANT_PROBS = [VARIANT_WEIGHTS[v] / sum(VARIANT_WEIGHTS.values()) for v in VARIANT_NAMES]

INTER_ARRIVAL_MEAN = 145.1

FAILURE_PROBS = {
    "/hbw/unload": 0.057,
    "/vgr/pick_up_and_transport": 0.030,
}

def sample_service_time(activity):
    if activity in SERVICE_PARAMS:
        shape, scale = SERVICE_PARAMS[activity]
        return max(0.1, np.random.gamma(shape, scale))
    return 1.0

def should_fail(activity, failures_enabled):
    if not failures_enabled:
        return False
    if activity in FAILURE_PROBS:
        return random.random() < FAILURE_PROBS[activity]
    return False

def run_activity(env, case_id, variant, activity, resource, events_log, failures_enabled):
    resource_obj = env.resources[resource]
    queue_enter = env.now
    with resource_obj.request() as req:
        yield req
        service_start = env.now
        duration = sample_service_time(activity)
        yield env.timeout(duration)
        service_end = env.now
        failed = should_fail(activity, failures_enabled)
        state = "failure" if failed else "success"
        events_log.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource,
            "case_arrival": case_id.arrival_time,
            "queue_enter": queue_enter,
            "time:timestamp": service_start,
            "operation_end_time": service_end,
            "lifecycle:state": state,
        })
    return not failed

def run_case(env, case_id, variant, events_log, failures_enabled):
    case_id.arrival_time = env.now
    success = yield run_activity(env, case_id, variant, "/hbw/unload", "hbw_2", events_log, failures_enabled)
    if not success:
        return
    if random.random() < 0.7:
        success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_2", events_log, failures_enabled)
        if not success:
            return
    success = yield run_activity(env, case_id, variant, "/hbw/store_empty_bucket", "hbw_2", events_log, failures_enabled)
    if not success:
        return
    if variant in ["WF_101", "WF_103", "WF_105", "WF_109", "WF_1107"]:
        if random.random() < 0.7:
            success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
            if not success:
                return
        success = yield run_activity(env, case_id, variant, "/ov/burn", "ov_1", events_log, failures_enabled)
        if not success:
            return
        if variant in ["WF_101", "WF_103", "WF_109"]:
            success = yield run_activity(env, case_id, variant, "/ov/temper", "ov_1", events_log, failures_enabled)
            if not success:
                return
        if random.random() < 0.8:
            success = yield run_activity(env, case_id, variant, "/wt/pick_up_and_transport", "wt_1", events_log, failures_enabled)
            if not success:
                return
        if variant in ["WF_101", "WF_103", "WF_109"]:
            success = yield run_activity(env, case_id, variant, "/mm/mill", "mm_1", events_log, failures_enabled)
            if not success:
                return
        success = yield run_activity(env, case_id, variant, "/mm/deburr", "mm_1", events_log, failures_enabled)
        if not success:
            return
        if variant in ["WF_101", "WF_105"]:
            success = yield run_activity(env, case_id, variant, "/sm/sort", "sm_1", events_log, failures_enabled)
        elif variant in ["WF_103", "WF_109", "WF_1107"]:
            success = yield run_activity(env, case_id, variant, "/sm/transport", "sm_1", events_log, failures_enabled)
        if not success:
            return
        if variant == "WF_103":
            success = yield run_activity(env, case_id, variant, "/pm/punch_recesses", "pm_1", events_log, failures_enabled)
        elif variant == "WF_109":
            success = yield run_activity(env, case_id, variant, "/pm/punch_ribbing", "pm_1", events_log, failures_enabled)
        elif variant == "WF_1107":
            success = yield run_activity(env, case_id, variant, "/pm/punch_gill", "pm_1", events_log, failures_enabled)
        if not success:
            return
        success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
        if not success:
            return
        success = yield run_activity(env, case_id, variant, "/hw/human_review", "hw_1", events_log, failures_enabled)
        if not success:
            return
        success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
        if not success:
            return
        success = yield run_activity(env, case_id, variant, "/hbw/get_empty_bucket", "hbw_1", events_log, failures_enabled)
        if not success:
            return
        success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
        if not success:
            return
        if variant in ["WF_101", "WF_103", "WF_109"]:
            success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/hbw/store", "hbw_1", events_log, failures_enabled)
    elif variant in ["WF_102", "WF_104", "WF_108", "WF_1106"]:
        success = yield run_activity(env, case_id, variant, "/ov/burn", "ov_2", events_log, failures_enabled)
        if not success:
            return
        if random.random() < 0.8:
            success = yield run_activity(env, case_id, variant, "/wt/pick_up_and_transport", "wt_2", events_log, failures_enabled)
            if not success:
                return
        if variant == "WF_102":
            success = yield run_activity(env, case_id, variant, "/mm/drill", "mm_2", events_log, failures_enabled)
        elif variant == "WF_104":
            success = yield run_activity(env, case_id, variant, "/mm/mill", "mm_2", events_log, failures_enabled)
        elif variant == "WF_108":
            success = yield run_activity(env, case_id, variant, "/mm/drill", "mm_2", events_log, failures_enabled)
        elif variant == "WF_1106":
            if random.random() < 0.5:
                success = yield run_activity(env, case_id, variant, "/mm/transport_from_to", "mm_2", events_log, failures_enabled)
            else:
                success = yield run_activity(env, case_id, variant, "/mm/deburr", "mm_2", events_log, failures_enabled)
        if not success:
            return
        if variant == "WF_108":
            success = yield run_activity(env, case_id, variant, "/mm/deburr", "mm_2", events_log, failures_enabled)
            if not success:
                return
        if variant in ["WF_104", "WF_108"]:
            success = yield run_activity(env, case_id, variant, "/sm/sort", "sm_2", events_log, failures_enabled)
        elif variant in ["WF_102", "WF_1106"]:
            success = yield run_activity(env, case_id, variant, "/sm/transport", "sm_2", events_log, failures_enabled)
        if not success:
            return
        if variant == "WF_102":
            success = yield run_activity(env, case_id, variant, "/dm/lower", "dm_2", events_log, failures_enabled)
        elif variant == "WF_1106":
            if random.random() < 0.5:
                success = yield run_activity(env, case_id, variant, "/dm/cylindrical_drill", "dm_2", events_log, failures_enabled)
            else:
                success = yield run_activity(env, case_id, variant, "/dm/drill", "dm_2", events_log, failures_enabled)
        if not success:
            return
        if variant in ["WF_102", "WF_1106"]:
            success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/hw/human_review", "hw_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/hbw/get_empty_bucket", "hbw_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
            if not success:
                return
            if variant == "WF_1106":
                success = yield run_activity(env, case_id, variant, "/hbw/store", "hbw_1", events_log, failures_enabled)
        elif variant == "WF_104":
            success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/wt/pick_up_and_transport", "wt_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/mm/deburr", "mm_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/sm/transport", "sm_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/pm/punch_gill", "pm_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/hw/human_review", "hw_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/hbw/get_empty_bucket", "hbw_1", events_log, failures_enabled)
            if not success:
                return
            success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
            if not success:
                return
            if random.random() < 0.33:
                success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_2", events_log, failures_enabled)
                if not success:
                    return
                success = yield run_activity(env, case_id, variant, "/hbw/store_empty_bucket", "hbw_2", events_log, failures_enabled)
                if not success:
                    return
                success = yield run_activity(env, case_id, variant, "/ov/burn", "ov_2", events_log, failures_enabled)
                if not success:
                    return
                success = yield run_activity(env, case_id, variant, "/wt/pick_up_and_transport", "wt_2", events_log, failures_enabled)
                if not success:
                    return
                success = yield run_activity(env, case_id, variant, "/mm/mill", "mm_2", events_log, failures_enabled)
                if not success:
                    return
                success = yield run_activity(env, case_id, variant, "/sm/sort", "sm_2", events_log, failures_enabled)
                if not success:
                    return
                success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_2", events_log, failures_enabled)
                if not success:
                    return
                success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
                if not success:
                    return
                success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_1", events_log, failures_enabled)
        elif variant == "WF_108":
            if random.random() < 0.5:
                success = yield run_activity(env, case_id, variant, "/vgr/pick_up_and_transport", "vgr_2", events_log, failures_enabled)

class CaseID:
    def __init__(self, name, arrival_time=0):
        self.name = name
        self.arrival_time = arrival_time

def generate_arrivals(env, events_log, arrival_scale, failures_enabled):
    case_num = 0
    while True:
        inter_arrival = np.random.exponential(INTER_ARRIVAL_MEAN / arrival_scale)
        yield env.timeout(inter_arrival)
        if env.now >= SIMULATION_TIME:
            break
        case_num += 1
        variant = np.random.choice(VARIANT_NAMES, p=VARIANT_PROBS)
        case_id = CaseID(f"case_{case_num}", env.now)
        env.process(run_case(env, case_id, variant, events_log, failures_enabled))

def run_single_replication(seed):
    random.seed(seed)
    np.random.seed(seed)
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures = FAILURES_ENABLED
    env = simpy.Environment()
    env.resources = {}
    for name, capacity in RESOURCE_CAPACITIES.items():
        env.resources[name] = simpy.Resource(env, capacity=capacity)
    events_log = []
    env.process(generate_arrivals(env, events_log, arrival_scale, failures))
    env.run(until=sim_time)
    df = pd.DataFrame(events_log)
    cols = ["case_id", "variant", "activity", "resource", "case_arrival",
            "queue_enter", "time:timestamp", "operation_end_time", "lifecycle:state"]
    df = df[cols]
    return df

if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"Time range: {df['time:timestamp'].min():.1f} - {df['operation_end_time'].max():.1f}")
    print(f"Event counts by activity:")
    print(df['activity'].value_counts().to_string())
    print(f"Event counts by variant:")
    print(df['variant'].value_counts().to_string())
