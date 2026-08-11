# Estimator Architecture

This document is the short, current map of the estimation software in GHOST-X. It exists to keep the portfolio story aligned with the code: the repository contains several filtering components, but they do not all play the same role in the published results.

## 1. Problem being solved

GHOST-X estimates the relative state of a visual target when AprilTag measurements are intermittent. During a visibility loss, the estimator must propagate a state and uncertainty without pretending a measurement occurred, expose the age/status of the estimate, and recover when measurements return.

The project evaluates this behavior in three evidence regimes:

1. **Hardware behavior** — Raspberry Pi + USB UVC camera + AprilTag measurements.
2. **Controlled software truth** — deterministic analytic trajectories used to compute estimator error and compare architectures.
3. **Closed-loop SIL** — the estimator drives a deterministic guidance/control simulation with actuator/follower dynamics and dropout supervision.

These regimes intentionally remain separate because software-truth accuracy is not evidence of physical positioning accuracy.

## 2. Current target-estimation path

The published target-tracking results center on two architectures in `ghost_sim_ros2`.

### Formal IMM

The formal Interacting Multiple Model estimator maintains multiple motion-conditioned Kalman models and a probability for each model. Its cycle follows the standard IMM structure implemented in the repository:

1. predict destination-mode probabilities,
2. compute destination-conditioned mixing probabilities,
3. mix state/covariance into each destination model,
4. run model-matched predict/update,
5. update model probabilities from measurement likelihood,
6. moment-match the model states/covariances into a combined estimate.

The important engineering behavior during a dropout is not merely that a position is emitted: covariance continues to propagate and telemetry marks the estimate as prediction-only/degraded according to the configured horizon.

### GHOST-MH comparison tracker

GHOST-MH is a different hypothesis-management architecture. It maintains a bounded set of labeled candidate futures with relative weights and dropout context. It is retained as a comparison architecture, not advertised as universally superior.

The public hardware evidence explicitly retains a case where a stationary last-seen hold beat GHOST-MH during a short stationary-target dropout. That result is part of the claim boundary rather than something hidden from the report.

## 3. Measurement and telemetry boundary

The current visual target path begins with an AprilTag pose measurement published through ROS 2. Estimator outputs include more than a point estimate; the surrounding evidence infrastructure records or exposes fields such as:

- measurement/source timing and age,
- state and covariance,
- IMM mode probabilities,
- GHOST-MH relative hypothesis weights,
- visible/prediction/degraded/reacquisition status,
- retained inputs/outputs for replay and analysis.

Exact field contracts and schemas live in the GHOST-X data-contract and configuration files; this document intentionally does not duplicate those machine-readable definitions.

## 4. Dropout and reacquisition behavior

A visibility loss changes the evidence source available to the tracker:

```mermaid
stateDiagram-v2
    [*] --> TRACKING
    TRACKING --> PREDICTION: visual measurement becomes stale/missing
    PREDICTION --> TRACKING: valid measurement reacquired
    PREDICTION --> SAFE_HOLD: configured prediction horizon exceeded in GNC SIL
    SAFE_HOLD --> TRACKING: valid measurement reacquired
```

`SAFE_HOLD` is a closed-loop GNC supervisory behavior in the SIL harness. It should not be read as a flight-safety certification or hardware flight-control capability.

## 5. Portable C++ filtering core

The top-level `src/` tree contains portable C++ components that are useful engineering work but should not be conflated with the current target-estimation headline.

### 9-state attitude ESKF

`src/attitude_filter/` contains an error-state attitude filter with an error state organized as:

- small attitude error,
- accelerometer bias error,
- gyroscope bias error.

Its gravity update uses accelerometer/gravity consistency and estimates accelerometer bias; ZARU-related code supports gyro-bias updates. This is an attitude-estimation component, not the formal IMM target tracker described above.

### CV / CTRV target-filter components

`src/target_tracker/` contains constant-velocity and constant-turn-rate/velocity components used as portable filtering building blocks and baselines. Their presence does not mean the public target tracker is best described as “CV/CTRV UKF.”

### Guidance components

`src/guidance/` contains portable guidance code. Separately, the deterministic GNC SIL in `ghost_sim_ros2/analysis/` connects the formal IMM output to relative-standoff guidance, bounded acceleration commands, actuator lag, follower dynamics, and the dropout supervisor.

## 6. Why more than one estimator exists

The repository is intended to answer engineering questions, not to accumulate algorithms. Each retained estimator has a distinct role:

| Component | Role |
|---|---|
| Formal IMM | Primary formal target-estimation architecture used in controlled-truth and GNC SIL results |
| GHOST-MH | Alternative bounded hypothesis-management architecture and comparison |
| Constant velocity | Simple baseline / motion-model component |
| CTRV | Turning-motion component / baseline building block |
| Attitude ESKF | Separate attitude and IMU-bias estimation component in the portable C++ core |
| Fixed-lag smoother | Delayed/offline accuracy-latency study; not a causal live replacement |

If a component cannot be tied to a current role, test, or retained experiment, it should not be promoted in the top-level project description merely because its source code exists.

## 7. Verification vs validation

GHOST-X deliberately separates two questions:

**Verification — did the implementation behave according to its declared design?**

Examples include unit/property tests, deterministic replay, C++/Python numerical equivalence, covariance/consistency checks, fault injection, schema checks, and evidence-integrity checks.

**Validation — does the system exhibit the intended behavior in representative operation?**

The retained Raspberry Pi/USB-camera experiments provide evidence for relative response, measurement loss, prediction-only operation, and bounded short-dropout reacquisition. They do not provide metrology-grade absolute truth.

## 8. Known boundaries

The current repository does **not** establish:

- metrology-grade absolute target position or velocity accuracy,
- universal superiority of GHOST-MH or IMM in all conditions,
- general object tracking beyond the AprilTag pipeline,
- VIO/SLAM or independent observer self-localization,
- PX4 integration,
- hard-real-time operating-system guarantees,
- autonomous flight or flight qualification.

Those boundaries are intentional. A new claim should be added only after the corresponding requirement, acceptance criterion, evidence source, and executable or inspectable verification path exist.
