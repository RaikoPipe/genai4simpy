"""Discrete-event simulation of the two-floor manufacturing system."""
import random
import numpy as np
import pandas as pd
import simpy

# Module-level knobs (read at call time)
RESOURCE_CAPACITIES = {'hbw_1': 1, 'hbw_2': 1, 'vgr_1': 1, 'vgr_2': 1, 'wt_1': 1, 'wt_2': 1, 'ov_1': 1, 'ov_2': 1, 'mm_1': 1, 'mm_2': 1, 'sm_1': 1, 'sm_2': 1, 'pm_1': 1, 'dm_2': 1, 'hw_1': 1}
SIMULATION_TIME = 5940.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# Routing per variant: list of (activity, resource, route)
ROUTING = {
    'WF_101': [
        ('unload', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_2', 'hbw_2_pos->dm_2_sink_pos'),
        ('store_empty_bucket', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_1', 'dm_2_sink_pos->ov_1_pos'),
        ('burn', 'ov_1', None),
        ('temper', 'ov_1', None),
        ('pick_up_and_transport', 'wt_1', 'ov_1_pos->mm_1_initial_pos'),
        ('mill', 'mm_1', None),
        ('deburr', 'mm_1', None),
        ('sort', 'sm_1', None),
        ('pick_up_and_transport', 'vgr_1', 'sm_1_sink_2_pos->hw_1_pos'),
        ('human_review', 'hw_1', None),
        ('get_empty_bucket', 'hbw_1', None),
        ('pick_up_and_transport', 'vgr_1', 'hw_1_pos->hbw_1_waiting_platform_pos'),
        ('pick_up_and_transport', 'vgr_1', 'hbw_1_waiting_platform_pos->hbw_1_pos'),
        ('store', 'hbw_1', None),
    ],
    'WF_102': [
        ('unload', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_2', 'hbw_2_pos->ov_2_pos'),
        ('store_empty_bucket', 'hbw_2', None),
        ('burn', 'ov_2', None),
        ('pick_up_and_transport', 'wt_2', 'ov_2_pos->mm_2_initial_pos'),
        ('drill', 'mm_2', None),
        ('transport', 'sm_2', None),
        ('lower', 'dm_2', None),
        ('pick_up_and_transport', 'vgr_1', 'dm_2_sink_pos->hw_1_pos'),
        ('human_review', 'hw_1', None),
        ('pick_up_and_transport', 'vgr_1', 'hw_1_pos->hbw_1_waiting_platform_pos'),
        ('get_empty_bucket', 'hbw_1', None),
        ('pick_up_and_transport', 'vgr_1', 'hbw_1_waiting_platform_pos->hbw_1_pos'),
        ('store', 'hbw_1', None),
    ],
    'WF_103': [
        ('unload', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_2', 'hbw_2_pos->dm_2_sink_pos'),
        ('store_empty_bucket', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_1', 'dm_2_sink_pos->ov_1_pos'),
        ('burn', 'ov_1', None),
        ('temper', 'ov_1', None),
        ('pick_up_and_transport', 'wt_1', 'ov_1_pos->mm_1_initial_pos'),
        ('mill', 'mm_1', None),
        ('deburr', 'mm_1', None),
        ('transport', 'sm_1', None),
        ('punch_recesses', 'pm_1', None),
        ('pick_up_and_transport', 'vgr_1', 'pm_1_sink_pos->hw_1_pos'),
        ('human_review', 'hw_1', None),
    ],
    'WF_104': [
        ('unload', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_2', 'hbw_2_pos->ov_2_pos'),
        ('store_empty_bucket', 'hbw_2', None),
        ('burn', 'ov_2', None),
        ('pick_up_and_transport', 'wt_2', 'ov_2_pos->mm_2_initial_pos'),
        ('mill', 'mm_2', None),
        ('sort', 'sm_2', None),
        ('pick_up_and_transport', 'vgr_2', 'sm_2_sink_2_pos->dm_2_sink_pos'),
        ('pick_up_and_transport', 'vgr_1', 'dm_2_sink_pos->ov_1_pos'),
        ('pick_up_and_transport', 'wt_1', 'ov_1_pos->mm_1_initial_pos'),
        ('deburr', 'mm_1', None),
        ('transport', 'sm_1', None),
        ('punch_gill', 'pm_1', None),
        ('pick_up_and_transport', 'vgr_1', 'pm_1_sink_pos->hw_1_pos'),
        ('human_review', 'hw_1', None),
        ('pick_up_and_transport', 'vgr_1', 'hw_1_pos->hbw_1_waiting_platform_pos'),
        ('get_empty_bucket', 'hbw_1', None),
        ('pick_up_and_transport', 'vgr_1', 'hbw_1_waiting_platform_pos->hbw_1_pos'),
        ('store', 'hbw_1', None),
    ],
    'WF_105': [
        ('unload', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_2', 'hbw_2_pos->dm_2_sink_pos'),
        ('store_empty_bucket', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_1', 'dm_2_sink_pos->ov_1_pos'),
        ('burn', 'ov_1', None),
        ('pick_up_and_transport', 'wt_1', 'ov_1_pos->mm_1_initial_pos'),
        ('deburr', 'mm_1', None),
        ('sort', 'sm_1', None),
        ('pick_up_and_transport', 'vgr_1', 'sm_1_sink_3_pos->hw_1_pos'),
        ('human_review', 'hw_1', None),
        ('pick_up_and_transport', 'vgr_1', 'hw_1_pos->hbw_1_waiting_platform_pos'),
        ('get_empty_bucket', 'hbw_1', None),
        ('pick_up_and_transport', 'vgr_1', 'hbw_1_waiting_platform_pos->hbw_1_pos'),
        ('store', 'hbw_1', None),
    ],
    'WF_108': [
        ('unload', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_2', 'hbw_2_pos->ov_2_pos'),
        ('store_empty_bucket', 'hbw_2', None),
        ('burn', 'ov_2', None),
        ('pick_up_and_transport', 'wt_2', 'ov_2_pos->mm_2_initial_pos'),
        ('drill', 'mm_2', None),
        ('deburr', 'mm_2', None),
        ('sort', 'sm_2', None),
        ('pick_up_and_transport', 'vgr_2', 'sm_2_sink_3_pos->dm_2_sink_pos'),
        ('pick_up_and_transport', 'vgr_1', 'dm_2_sink_pos->hw_1_pos'),
        ('human_review', 'hw_1', None),
        ('get_empty_bucket', 'hbw_1', None),
        ('pick_up_and_transport', 'vgr_1', 'hw_1_pos->hbw_1_waiting_platform_pos'),
        ('pick_up_and_transport', 'vgr_1', 'hbw_1_waiting_platform_pos->hbw_1_pos'),
        ('store', 'hbw_1', None),
    ],
    'WF_109': [
        ('unload', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_2', 'hbw_2_pos->dm_2_sink_pos'),
        ('store_empty_bucket', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_1', 'dm_2_sink_pos->ov_1_pos'),
        ('burn', 'ov_1', None),
        ('temper', 'ov_1', None),
        ('pick_up_and_transport', 'wt_1', 'ov_1_pos->mm_1_initial_pos'),
        ('mill', 'mm_1', None),
        ('deburr', 'mm_1', None),
        ('transport', 'sm_1', None),
        ('punch_ribbing', 'pm_1', None),
        ('pick_up_and_transport', 'vgr_1', 'pm_1_sink_pos->hw_1_pos'),
        ('human_review', 'hw_1', None),
    ],
    'WF_1106': [
        ('unload', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_2', 'hbw_2_pos->ov_2_pos'),
        ('store_empty_bucket', 'hbw_2', None),
        ('burn', 'ov_2', None),
        ('pick_up_and_transport', 'wt_2', 'ov_2_pos->mm_2_initial_pos'),
        ('mill', 'mm_2', None),
        ('transport', 'sm_2', None),
        ('cylindrical_drill', 'dm_2', None),
        ('pick_up_and_transport', 'vgr_1', 'dm_2_sink_pos->hw_1_pos'),
        ('human_review', 'hw_1', None),
        ('get_empty_bucket', 'hbw_1', None),
        ('pick_up_and_transport', 'vgr_1', 'hw_1_pos->hbw_1_waiting_platform_pos'),
        ('pick_up_and_transport', 'vgr_1', 'hbw_1_waiting_platform_pos->hbw_1_pos'),
        ('store', 'hbw_1', None),
    ],
    'WF_1107': [
        ('unload', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_2', 'hbw_2_pos->dm_2_sink_pos'),
        ('store_empty_bucket', 'hbw_2', None),
        ('pick_up_and_transport', 'vgr_1', 'dm_2_sink_pos->ov_1_pos'),
        ('burn', 'ov_1', None),
        ('pick_up_and_transport', 'wt_1', 'ov_1_pos->mm_1_initial_pos'),
        ('mill', 'mm_1', None),
        ('transport', 'sm_1', None),
        ('punch_recesses', 'pm_1', None),
        ('pick_up_and_transport', 'vgr_1', 'pm_1_sink_pos->hw_1_pos'),
        ('human_review', 'hw_1', None),
        ('get_empty_bucket', 'hbw_1', None),
        ('pick_up_and_transport', 'vgr_1', 'hw_1_pos->hbw_1_waiting_platform_pos'),
        ('pick_up_and_transport', 'vgr_1', 'hbw_1_waiting_platform_pos->hbw_1_pos'),
        ('store', 'hbw_1', None),
    ],
}

# Service time samples per (resource, route) for VGR
VGR_SAMPLES = {
    ('vgr_1', 'dm_2_sink_pos->hw_1_pos'): [45.859, 46.220, 46.468, 46.077, 46.452, 46.422, 44.719, 37.657, 43.281, 46.445],
    ('vgr_1', 'dm_2_sink_pos->ov_1_pos'): [41.949, 41.593, 41.563, 41.452, 41.938, 51.827, 41.969, 50.140, 48.206, 51.702, 48.545, 51.563, 49.969, 49.640, 50.641, 52.265, 48.044, 41.580, 50.232, 55.312, 51.735, 50.015, 48.062, 48.266],
    ('vgr_1', 'hbw_1_waiting_platform_pos->hbw_1_pos'): [11.218, 11.030, 11.212, 11.172, 19.452, 19.373, 21.391, 13.188, 19.499, 19.167, 19.406, 19.375, 19.578, 19.515, 11.391],
    ('vgr_1', 'hw_1_pos->hbw_1_waiting_platform_pos'): [25.936, 20.704, 25.937, 26.016, 19.421, 19.563, 20.860, 26.094, 20.654, 19.499, 19.711, 20.750, 20.876, 19.375, 20.828],
    ('vgr_1', 'pm_1_sink_pos->hw_1_pos'): [48.539, 48.577, 48.064, 49.440, 48.297, 51.592, 48.327, 50.343, 48.312, 48.298, 42.875, 50.141, 47.627],
    ('vgr_1', 'sm_1_sink_2_pos->hw_1_pos'): [38.468, 38.138, 37.719, 38.139, 40.750, 37.812],
    ('vgr_1', 'sm_1_sink_3_pos->hw_1_pos'): [40.784, 40.485],
    ('vgr_2', 'hbw_2_pos->dm_2_sink_pos'): [44.485, 43.297, 43.234, 44.578, 44.139, 43.733, 43.687, 44.328, 43.518, 37.404, 44.188, 43.202, 43.562, 43.690, 43.672, 43.797, 43.220, 44.832, 43.969, 43.703, 43.324],
    ('vgr_2', 'hbw_2_pos->ov_2_pos'): [36.781, 35.720, 36.189, 36.709, 36.936, 31.332, 36.751, 37.094, 37.096, 31.389, 35.845, 36.265, 35.699, 34.030, 36.765],
    ('vgr_2', 'sm_2_sink_2_pos->dm_2_sink_pos'): [43.079, 43.606, 44.516],
    ('vgr_2', 'sm_2_sink_3_pos->dm_2_sink_pos'): [44.483, 44.734, 46.188],
    ('wt_1', 'ov_1_pos->mm_1_initial_pos'): [26.251, 26.141, 26.141, 26.249, 26.148, 26.029, 25.917, 26.034, 26.141, 26.134, 26.032, 26.037, 26.142, 26.154, 26.031, 26.030, 26.141, 25.967, 26.029, 25.921, 28.887, 26.361, 26.031, 26.030, 26.030, 26.032, 26.032],
    ('wt_2', 'ov_2_pos->mm_2_initial_pos'): [29.852, 29.616, 29.532, 29.532, 29.446, 29.531, 29.433, 29.531, 29.380, 29.422, 29.529, 29.422, 29.329, 29.423],
}

# Service time samples per (resource, route) for WT
WT_SAMPLES = {
    ('wt_1', 'ov_1_pos->mm_1_initial_pos'): [26.251, 26.141, 26.141, 26.249, 26.148, 26.029, 25.917, 26.034, 26.141, 26.134, 26.032, 26.037, 26.142, 26.154, 26.031, 26.030, 26.141, 25.967, 26.029, 25.921, 28.887, 26.361, 26.031, 26.030, 26.030, 26.032, 26.032],
    ('wt_2', 'ov_2_pos->mm_2_initial_pos'): [29.852, 29.616, 29.532, 29.532, 29.446, 29.531, 29.433, 29.531, 29.380, 29.422, 29.529, 29.422, 29.329, 29.423],
}

# Service time samples per (activity, resource) for non-VGR/WT
NON_VGR_SAMPLES = {
    ('burn', 'ov_1'): [21.312, 29.234, 20.988, 32.922, 28.939, 20.861, 35.891, 20.980, 32.029, 28.377, 24.110, 24.094, 30.765, 23.516, 37.502, 26.126, 21.204, 32.505, 24.360, 20.781, 26.096],
    ('burn', 'ov_2'): [9.250, 26.781, 38.078, 37.732, 41.484, 26.515, 31.936, 28.263, 37.194, 36.878, 218.688, 31.578],
    ('cylindrical_drill', 'dm_2'): [31.830, 32.814, 26.907, 31.718],
    ('deburr', 'mm_1'): [14.126, 14.453, 14.218, 16.061, 14.218, 14.232, 14.251, 14.438, 14.218, 14.079, 14.031, 16.450, 14.062, 14.234, 14.233, 13.843, 14.030, 14.047, 13.860, 15.032, 14.439],
    ('deburr', 'mm_2'): [14.500, 14.266, 14.281, 14.233],
    ('drill', 'mm_2'): [15.657, 15.453, 5.281, 15.483, 5.282, 15.433, 5.296],
    ('get_empty_bucket', 'hbw_1'): [48.639, 51.719, 36.843, 40.327, 37.328, 37.250, 40.230, 37.032, 33.812, 44.014, 36.611, 33.594, 37.032, 39.687, 36.921],
    ('human_review', 'hw_1'): [98.143, 13.453, 11.375, 2.185, 32.374, 2.738, 1.204, 8.313, 1.533, 83.579, 0.109, 1.971, 1.203, 48.140, 2.954, 16.294, 2.407, 1.422, 13.228, 38.026, 0.986, 88.591, 0.550, 31.284],
    ('lower', 'dm_2'): [13.814, 13.875, 14.017, 14.029],
    ('mill', 'mm_1'): [5.282, 5.080, 5.077, 6.094, 5.344, 5.282, 5.092, 5.091, 4.906, 5.283, 14.048, 5.125, 5.094, 5.125, 5.079],
    ('mill', 'mm_2'): [14.484, 14.249, 14.656, 14.219],
    ('punch_gill', 'pm_1'): [27.453, 28.284, 27.514],
    ('punch_recesses', 'pm_1'): [23.406, 23.375, 23.157, 23.188, 23.609],
    ('punch_ribbing', 'pm_1'): [23.390, 31.360, 23.186, 22.968, 22.828],
    ('sort', 'sm_1'): [10.775, 10.797, 14.860, 47.391, 12.204, 11.938, 19.141, 18.735, 10.797, 12.592],
    ('sort', 'sm_2'): [8.735, 10.063, 8.728, 9.968, 8.732, 10.375],
    ('store', 'hbw_1'): [39.077, 37.344, 42.229, 39.266, 34.374, 42.015, 37.064, 34.251, 38.312, 37.046, 33.768, 35.235, 41.170, 37.063],
    ('store_empty_bucket', 'hbw_1'): [37.295],
    ('store_empty_bucket', 'hbw_2'): [40.702, 36.812, 32.812, 9.298, 40.796, 36.242, 32.438, 42.351, 38.104, 34.390, 40.502, 36.768, 44.344, 36.015, 40.109, 32.125, 42.188, 38.268, 34.078, 40.506, 36.608, 39.921, 32.454, 36.058, 36.266, 44.331, 34.360, 37.874, 39.922, 41.953, 40.405, 32.124, 36.483, 39.750, 38.281, 34.234],
    ('temper', 'ov_1'): [51.967, 51.937, 53.969, 50.921, 51.122, 52.298, 54.139, 54.123, 52.515, 53.984, 51.779, 53.499, 54.359, 51.000],
    ('transport', 'sm_1'): [20.813, 23.259, 25.957, 19.406, 18.906, 18.078, 19.156, 20.656, 21.000, 44.468, 31.812, 19.735, 18.327],
    ('transport', 'sm_2'): [14.453, 14.656, 14.687, 14.437, 14.829, 14.250, 14.093, 14.254],
    ('transport_from_to', 'mm_1'): [23.046],
    ('transport_from_to', 'mm_2'): [11.751, 12.218],
    ('unload', 'hbw_2'): [52.357, 38.734, 35.219, 46.001, 52.156, 38.687, 34.892, 45.594, 36.235, 33.218, 38.468, 33.070, 43.968, 43.742, 42.029, 0.016, 38.236, 45.483, 35.889, 32.641, 38.077, 32.550, 0.016, 50.874, 38.296, 38.296, 36.406, 43.998, 38.845, 36.401, 44.641, 37.219, 37.624, 39.719, 32.905, 50.940, 39.500, 32.531],
}

# Failure rates per activity
FAIL_RATES = {'pick_up_and_transport': 0.03, 'store_empty_bucket': 0.054, 'unload': 0.053}

# Arrival process parameters
BATCH_SIZES = [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]
INTER_BATCH_GAPS = [862.5, 1349.7, 483.8, 83.7, 193.4, 239.2, 189.6, 524.7, 43.5, 294.2, 199.4, 423.2, 302.5]
WITHIN_BATCH_GAPS = [1.44, 2.44, 0.56, 9.87, 1.44, 2.44, 0.56, 9.87, 1.44, 2.44, 0.56, 9.87, 1.44, 2.44, 0.56, 9.87, 1.44, 2.44, 0.56, 9.87, 1.44, 2.44, 0.56, 9.87]
VARIANT_MIX = ['WF_101', 'WF_102', 'WF_103', 'WF_104', 'WF_105', 'WF_1106', 'WF_109', 'WF_108', 'WF_1107']
VARIANT_PROBS = [0.15789473684210525, 0.13157894736842105, 0.13157894736842105, 0.13157894736842105, 0.10526315789473684, 0.10526315789473684, 0.10526315789473684, 0.07894736842105263, 0.05263157894736842]

def _sample_service_time(rng, act, res, route):
    """Sample a service time for the given activity/resource/route."""
    if act == 'pick_up_and_transport' and res in ('vgr_1', 'vgr_2'):
        samples = VGR_SAMPLES.get((res, route))
        if samples is None:
            # Fallback: use all VGR samples for this resource
            all_samples = [s for (r, rt), s in VGR_SAMPLES.items() if r == res]
            samples = [x for s in all_samples for x in s] if all_samples else [40.0]
        return float(rng.choice(samples))
    elif act == 'pick_up_and_transport' and res in ('wt_1', 'wt_2'):
        samples = WT_SAMPLES.get((res, route))
        if samples is None:
            samples = [28.0]
        return float(rng.choice(samples))
    else:
        samples = NON_VGR_SAMPLES.get((act, res))
        if samples is None:
            # Fallback: use a default based on activity
            defaults = {
                'unload': 38.0, 'store_empty_bucket': 37.0, 'store': 37.0,
                'get_empty_bucket': 39.0, 'burn': 30.0, 'temper': 52.0,
                'mill': 10.0, 'deburr': 14.0, 'drill': 14.0, 'lower': 14.0,
                'cylindrical_drill': 31.0, 'sort': 13.0, 'transport': 18.0,
                'punch_recesses': 23.0, 'punch_gill': 28.0, 'punch_ribbing': 25.0,
                'human_review': 15.0, 'transport_from_to': 17.0,
            }
            samples = [defaults.get(act, 20.0)]
        return float(rng.choice(samples))


def _case_process(env, case_id, variant, arrival_time, resources, events, rng):
    """Process a single case through its routing."""
    steps = ROUTING[variant]
    for act, res, route in steps:
        resource = resources[res]
        # Request resource
        queue_enter = env.now
        req = resource.request()
        yield req
        time_start = env.now
        # Sample service time
        dur = _sample_service_time(rng, act, res, route)
        # Determine success/failure
        fail_rate = FAIL_RATES.get(act, 0.0) if FAILURES_ENABLED else 0.0
        success = (rng.random() >= fail_rate)
        # Perform service
        yield env.timeout(dur)
        time_end = env.now
        resource.release(req)
        # Record event
        events.append({
            'case_id': case_id,
            'variant': variant,
            'activity': act,
            'resource': res,
            'case_arrival': arrival_time,
            'queue_enter': queue_enter,
            'time:timestamp': time_start,
            'operation_end_time': time_end,
            'lifecycle:state': 'success' if success else 'failure',
        })
        # If failed, retry the same step
        if not success:
            # Retry: loop back to request the resource again
            # We use a while loop for retries
            while True:
                queue_enter = env.now
                req = resource.request()
                yield req
                time_start = env.now
                dur = _sample_service_time(rng, act, res, route)
                success = (rng.random() >= fail_rate)
                yield env.timeout(dur)
                time_end = env.now
                resource.release(req)
                events.append({
                    'case_id': case_id,
                    'variant': variant,
                    'activity': act,
                    'resource': res,
                    'case_arrival': arrival_time,
                    'queue_enter': queue_enter,
                    'time:timestamp': time_start,
                    'operation_end_time': time_end,
                    'lifecycle:state': 'success' if success else 'failure',
                })
                if success:
                    break


def _arrival_process(env, resources, events, rng):
    """Generate case arrivals in batches."""
    case_counter = 0
    first_batch = True
    while True:
        # Sample inter-batch gap (skip for first batch)
        if not first_batch:
            gap = float(rng.choice(INTER_BATCH_GAPS)) / ARRIVAL_RATE_SCALE
            yield env.timeout(gap)
        first_batch = False
        if env.now >= SIMULATION_TIME:
            break
        # Sample batch size
        batch_size = int(rng.choice(BATCH_SIZES))
        # Generate cases in the batch
        for i in range(batch_size):
            if env.now >= SIMULATION_TIME:
                break
            # Sample variant
            variant = str(rng.choice(VARIANT_MIX, p=VARIANT_PROBS))
            case_id = f"case_{case_counter}"
            case_counter += 1
            # Start case process at current time
            env.process(_case_process(env, case_id, variant, env.now, resources, events, rng))
            # Sample within-batch gap (skip for last case in batch)
            if i < batch_size - 1:
                wgap = float(rng.choice(WITHIN_BATCH_GAPS)) / ARRIVAL_RATE_SCALE
                yield env.timeout(wgap)


def run_single_replication(seed):
    """Run a single replication of the simulation. Returns an event log DataFrame."""
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    env = simpy.Environment()
    
    # Create resources
    resources = {name: simpy.Resource(env, capacity=cap) for name, cap in RESOURCE_CAPACITIES.items()}
    
    events = []
    
    # Start arrival process
    env.process(_arrival_process(env, resources, events, rng))
    
    # Run simulation
    env.run(until=SIMULATION_TIME)
    
    # Build DataFrame
    df = pd.DataFrame(events)
    if len(df) > 0:
        df = df.sort_values(['case_arrival', 'queue_enter', 'time:timestamp']).reset_index(drop=True)
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Events: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Time range: {df['time:timestamp'].min():.1f} to {df['operation_end_time'].max():.1f}")
    print(df.head(10).to_string())
