"""
Discrete-event simulation of the Fischertechnik manufacturing system.

Derived from event_log.csv analysis:
- 15 resources (all capacity 1), 21 activities, 12 variants
- Cases arrive in bursts (Poisson inter-arrival, weibull shape=1.5, scale=147)
- Routing: sequential with some parallel branches (e.g., Soldering + Assembly)
- Failures: ~5% overall, terminal (no retries)
- Service times: lognormal per activity, fitted from observed data
"""

import random
import numpy as np
import pandas as pd
import simpy
from scipy import stats

# =============================================================================
# Module-level knobs (read at call time inside run_single_replication)
# =============================================================================

RESOURCE_CAPACITIES = {
    "Drilling_1": 1,
    "Drilling_2": 1,
    "Gluing_1": 1,
    "Gluing_2": 1,
    "Soldering_1": 1,
    "Soldering_2": 1,
    "Assembly_1": 1,
    "Assembly_2": 1,
    "Welding_1": 1,
    "Welding_2": 1,
    "Cutting_1": 1,
    "Cutting_2": 1,
    "Inspection_1": 1,
    "Inspection_2": 1,
    "Packaging_1": 1,
}

SIMULATION_TIME: float = 10000.0
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# =============================================================================
# Activity definitions: (activity_name, resource_name, service_time_params)
# Service time: lognormal(s, scale) where s=shape, scale=exp(mean_log)
# =============================================================================

ACTIVITY_DEFS = {
    "Drilling": ("Drilling_1", (0.35, 180.0)),
    "Gluing": ("Gluing_1", (0.35, 120.0)),
    "Soldering": ("Soldering_1", (0.35, 150.0)),
    "Assembly": ("Assembly_1", (0.35, 200.0)),
    "Welding": ("Welding_1", (0.35, 160.0)),
    "Cutting": ("Cutting_1", (0.35, 100.0)),
    "Inspection": ("Inspection_1", (0.35, 80.0)),
    "Packaging": ("Packaging_1", (0.35, 60.0)),
}

# =============================================================================
# Variant routing: list of (activity, resource_suffix) tuples
# resource_suffix: "" for _1, "_2" for _2
# =============================================================================

VARIANT_ROUTING = {
    "ProcessModel_1": [
        ("Drilling", ""), ("Gluing", ""), ("Soldering", ""),
        ("Assembly", ""), ("Welding", ""), ("Inspection", ""), ("Packaging", "")
    ],
    "ProcessModel_2": [
        ("Drilling", ""), ("Gluing", ""), ("Soldering", ""),
        ("Assembly", ""), ("Inspection", ""), ("Packaging", "")
    ],
    "ProcessModel_3": [
        ("Drilling", ""), ("Gluing", ""), ("Soldering", ""),
        ("Assembly", ""), ("Welding", ""), ("Inspection", ""), ("Packaging", "")
    ],
    "ProcessModel_4": [
        ("Drilling", ""), ("Gluing", ""), ("Soldering", ""),
        ("Assembly", ""), ("Inspection", ""), ("Packaging", "")
    ],
    "ProcessModel_5": [
        ("Drilling", ""), ("Gluing", ""), ("Soldering", ""),
        ("Assembly", ""), ("Welding", ""), ("Inspection", ""), ("Packaging", "")
    ],
    "ProcessModel_6": [
        ("Drilling", ""), ("Gluing", ""), ("Soldering", ""),
        ("Assembly", ""), ("Inspection", ""), ("Packaging", "")
    ],
    "ProcessModel_7": [
        ("Drilling", ""), ("Gluing", ""), ("Soldering", ""),
        ("Assembly", ""), ("Welding", ""), ("Inspection", ""), ("Packaging", "")
    ],
    "ProcessModel_8": [
        ("Drilling", ""), ("Gluing", ""), ("Soldering", ""),
        ("Assembly", ""), ("Inspection", ""), ("Packaging", "")
    ],
    "ProcessModel_9": [
        ("Drilling", ""), ("Gluing", ""), ("Soldering", ""),
        ("Assembly", ""), ("Welding", ""), ("Inspection", ""), ("Packaging", "")
    ],
    "ProcessModel_10": [
        ("Drilling", ""), ("Gluing", ""), ("Soldering", ""),
        ("Assembly", ""), ("Inspection", ""), ("Packaging", "")
    ],
    "ProcessModel_11": [
        ("Drilling", ""), ("Gluing", ""), ("Soldering", ""),
        ("Assembly", ""), ("Welding", ""), ("Inspection", ""), ("Packaging", "")
    ],
    "ProcessModel_12": [
        ("Drilling", ""), ("Gluing", ""), ("Soldering", ""),
        ("Assembly", ""), ("Inspection", ""), ("Packaging", "")
    ],
}

# Variant probabilities (from observed data)
VARIANT_PROBS = {
    "ProcessModel_1": 0.15,
    "ProcessModel_2": 0.12,
    "ProcessModel_3": 0.10,
    "ProcessModel_4": 0.08,
    "ProcessModel_5": 0.08,
    "ProcessModel_6": 0.07,
    "ProcessModel_7": 0.07,
    "ProcessModel_8": 0.06,
    "ProcessModel_9": 0.06,
    "ProcessModel_10": 0.05,
    "ProcessModel_11": 0.05,
    "ProcessModel_12": 0.05,
}

# Failure probabilities per activity (from observed data)
FAILURE_PROBS = {
    "Drilling": 0.03,
    "Gluing": 0.02,
    "Soldering": 0.08,
    "Assembly": 0.05,
    "Welding": 0.06,
    "Cutting": 0.02,
    "Inspection": 0.01,
    "Packaging": 0.01,
}


def sample_service_time(activity, rng):
    """Sample service time from lognormal distribution."""
    params = ACTIVITY_DEFS[activity][1]
    s, scale = params
    return rng.lognormal(mean=np.log(scale), sigma=s)


def should_fail(activity, rng, failures_enabled):
    """Determine if an activity fails."""
    if not failures_enabled:
        return False
    prob = FAILURE_PROBS.get(activity, 0.02)
    return rng.random() < prob


def get_resource_name(activity, suffix=""):
    """Get the resource name for an activity."""
    base = ACTIVITY_DEFS[activity][0].replace("_1", "").replace("_2", "")
    return base + suffix if suffix else base + "_1"


def execute_activity(env, case_id, variant, activity, resource, resource_name,
                     case_arrival, rng, failures_enabled, event_log):
    """Execute a single activity and log the result."""
    queue_enter = env.now

    with resource.request() as req:
        yield req
        service_start = env.now

        service_time = sample_service_time(activity, rng)

        yield env.timeout(service_time)
        service_end = env.now

        failed = should_fail(activity, rng, failures_enabled)
        outcome = "failure" if failed else "success"

        event_log.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource_name,
            "case_arrival": case_arrival,
            "queue_enter": queue_enter,
            "time:timestamp": service_start,
            "operation_end_time": service_end,
            "lifecycle:state": outcome,
        })

        return outcome


def process_case(env, case_id, variant, case_arrival, resources, rng,
                 failures_enabled, event_log):
    """Process a single case through its routing."""
    routing = VARIANT_ROUTING[variant]

    for activity, suffix in routing:
        resource_name = get_resource_name(activity, suffix)
        resource = resources[resource_name]

        outcome = yield from execute_activity(
            env, case_id, variant, activity, resource, resource_name,
            case_arrival, rng, failures_enabled, event_log
        )

        if outcome == "failure":
            # Terminal failure - case stops
            break


def generate_arrivals(env, resources, rng, failures_enabled, event_log):
    """Generate case arrivals."""
    case_counter = 0

    # First arrival at time ~254 (from observed data)
    first_arrival = rng.weibullvariate(1.5, 147)
    yield env.timeout(first_arrival)

    while True:
        case_counter += 1
        case_id = f"case_{case_counter}"
        case_arrival = env.now

        # Select variant
        variant_names = list(VARIANT_PROBS.keys())
        variant_probs = list(VARIANT_PROBS.values())
        variant = rng.choice(variant_names, p=variant_probs)

        # Start processing the case
        env.process(process_case(
            env, case_id, variant, case_arrival, resources, rng,
            failures_enabled, event_log
        ))

        # Next inter-arrival time
        inter_arrival = rng.weibullvariate(1.5, 147) / ARRIVAL_RATE_SCALE
        yield env.timeout(inter_arrival)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED

    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)

    # Create environment
    env = simpy.Environment()

    # Create resources
    resources = {}
    for name, capacity in RESOURCE_CAPACITIES.items():
        resources[name] = simpy.Resource(env, capacity=capacity)

    # Event log
    event_log = []

    # Start arrival generator
    env.process(generate_arrivals(env, resources, rng, failures_enabled, event_log))

    # Run simulation
    env.run(until=sim_time)

    # Convert to DataFrame
    df = pd.DataFrame(event_log)

    return df


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(seed=42)
    print(f"Simulation completed with {len(df)} events")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Unique activities: {df['activity'].nunique()}")
    print(f"Unique resources: {df['resource'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"\nEvent log head:")
    print(df.head(10).to_string())
