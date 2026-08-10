# GHOST

**Occlusion-tolerant target state estimation for GPS-denied robotics.** Runs on a Raspberry Pi over ROS 2, keeps tracking a target through multi-second losses of visual line of sight, and reacquires it.

[![CI](https://github.com/XpiredRuby/ghost-vins-eskf/actions/workflows/ci.yml/badge.svg)](https://github.com/XpiredRuby/ghost-vins-eskf/actions/workflows/ci.yml)
[![Closed-Loop GNC SIL](https://github.com/XpiredRuby/ghost-vins-eskf/actions/workflows/closed-loop-gnc-sil.yml/badge.svg)](https://github.com/XpiredRuby/ghost-vins-eskf/actions/workflows/closed-loop-gnc-sil.yml)
[![Regression](https://github.com/XpiredRuby/ghost-vins-eskf/actions/workflows/ghost-x-regression.yml/badge.svg)](https://github.com/XpiredRuby/ghost-vins-eskf/actions/workflows/ghost-x-regression.yml)
![ROS 2 Jazzy](https://img.shields.io/badge/ROS%202-Jazzy-22314E)
![C++17](https://img.shields.io/badge/C%2B%2B-17%20%2F%20Eigen-00599C)
![Platform](https://img.shields.io/badge/target-Raspberry%20Pi-C51A4A)

When a camera loses sight of what it is tracking, a naive tracker either freezes or diverges. GHOST runs an **Interacting Multiple Model (IMM)** estimator that keeps several motion hypotheses alive, propagates state and covariance through the blackout, labels its own output as prediction-only, and recovers when measurements return. Everything it believes about itself is published as telemetry: measurement age, mode probabilities, covariance, dropout state.

**[Live results site](https://xpiredruby.github.io/ghost-vins-eskf/)** · **[Interactive hardware replay](https://xpiredruby.github.io/ghost-vins-eskf/demo.html)** · **[Results report](ghost_sim_ros2/docs/GHOST_PUBLIC_RESULTS_REPORT.md)**

![Hardware XY path](ghost_sim_ros2/docs/assets/ghost_live_plots/ghost_live_xy_path.png)

---

## What it does

- **Estimates target state through occlusion.** IMM filter bank with model-conditioned Kalman updates, state and covariance mixing, and probability updates driven by measurement likelihood.
- **Tells you when to distrust it.** Prediction-only, degraded and reacquisition states are first-class telemetry rather than silent failure modes.
- **Closes the loop.** A deterministic software-in-the-loop harness drives relative-standoff guidance, an acceleration-limited controller, actuator lag and follower dynamics from the same estimator, with a safe-hold supervisor for long dropouts.
- **Proves it every commit.** Five CI workflows run the estimator, the closed-loop GNC harness, fault injection, regression and release-claim gating.

## Results

### Raspberry Pi hardware run

Real USB webcam AprilTag measurements with simultaneous estimator output, preserved and replayable.

| Metric | Value |
|---|---:|
| Run duration | 48.28 s |
| Vision measurements | 655 |
| Camera pose rate | 13.57 Hz |
| Estimator output rate | 30.01 Hz |
| Longest prediction-only stretch | 77 steps |
| Longest measurement gap survived | 2.849 s |

A separate guided campaign confirmed correct left/right and closer/farther response and reacquisition after a measured **2.451 s** occlusion.

### Closed-loop guidance and control, software in the loop

Three fixed-seed scenarios through the same estimator. Command acceleration stayed inside 2.5 m/s² in all cases.

| Scenario | Final standoff error | RMS after 5 s | Peak estimator error | Safe-hold time |
|---|---:|---:|---:|---:|
| Nominal, target visible | 0.00114 m | 0.05319 m | 0.02673 m | 0.0 s |
| 1.5 s dropout | 0.000353 m | 0.05535 m | 0.16357 m | 0.0 s |
| 4.0 s dropout | 0.00986 m | 0.31648 m | 0.41683 m | 2.0 s |

The long-dropout case entered safe hold after its 2.0 s prediction horizon and recovered once measurements returned.

### Full mission demonstration

An observer tracks a moving target through a GPS-denied map, loses line of sight behind buildings twice, keeps predicting, navigates to a collision-free vantage point and reacquires.

`456` predicted outputs while hidden · `2` reacquisitions · `12.30 m` observer travel · `0` collisions or boundary violations · verdict **PASS**

## How it works

```text
AprilTag target
      │  optical
USB UVC webcam
      │  V4L2 over USB
Raspberry Pi · ROS 2 Jazzy
      │
AprilTag pose publisher ──► /ghost/vision/target_pose
      │
      ├──────────────────────────────┐
      ▼                              ▼
IMM tracker                    GHOST-MH tracker
motion-model bank              bounded candidate futures
mode probabilities             relative hypothesis weights
covariance propagation         dropout context
      │                              │
      ▼                              ▼
/ghost/tracker_imm/*          /ghost/tracker_mh/*
      └──────► recorder · analysis · deterministic replay
```

The GNC harness feeds the same IMM into guidance, an acceleration-limited controller, actuator lag and follower dynamics, supervised by a TRACKING / PREDICTION / SAFE_HOLD state machine.

## Run it

Full mission demo:

```bash
source /opt/ros/jazzy/setup.bash
cd ~/ghost_ws && source install/setup.bash
ros2 launch ghost_sim_ros2 ghost_drone_mission.launch.py
```

Dashboard at `http://<PI_IP>:8088`.

Closed-loop GNC, no hardware needed:

```bash
PYTHONPATH=ghost_sim_ros2 python3 ghost_sim_ros2/analysis/closed_loop_gnc_sil.py --out ghost_gnc_sil/manual
```

Build the ROS 2 package:

```bash
colcon build --packages-select ghost_sim_ros2 --symlink-install
```

## Scope

Engineering claims here are bounded on purpose, and the boundary is enforced by a machine-readable claims gate in CI.

**Demonstrated:** hardware AprilTag pipeline on Raspberry Pi over ROS 2 · live IMM estimation with full covariance plumbing · prediction, degradation and reacquisition through real measurement loss · deterministic closed-loop GNC in software · fault injection, regression and requirement traceability · reproducible replay and SHA-256 evidence packaging.

**Not claimed:** metrology-grade absolute accuracy · statistically proven superiority of one tracker over another · general object tracking beyond AprilTags · PX4 or hardware-in-the-loop integration · autonomous vehicle command or flight readiness.

Physical accuracy numbers will be published when the predeclared 55-trial campaign has been run, and not before. The protocol, parameter lock and analysis pipeline are already in the repository.

## Stack

`C++17` `Eigen` `Python` `ROS 2 Jazzy` `Raspberry Pi` `AprilTag` `V4L2 / UVC` `CMake` `GitHub Actions`

Interacting Multiple Model estimation · Kalman filtering · covariance propagation · sensor fusion · GPS-denied navigation · occlusion-tolerant tracking · guidance and control · software-in-the-loop simulation · fault injection · fixed-lag smoothing · requirements traceability · deterministic replay

## Repository map

```text
ghost-vins-eskf/
├── .github/workflows/     estimator, GNC, regression, analysis and Pages CI
├── docs/                  predeclared protocols
├── ghost_sim_ros2/
│   ├── analysis/          IMM, GNC SIL, covariance, campaign and timing tools
│   ├── docs/              reports, runbooks, BOM, public site
│   ├── ghost_sim_ros2/    ROS 2 nodes
│   ├── launch/            launch files
│   ├── test/              unit and integration tests
│   └── tools/             collection, conductor, evidence tooling
├── src/                   portable C++ components
└── tools/                 Raspberry Pi operator scripts
```

Older design documents are kept as development history. They are not evidence that every historical concept in them is implemented today.

## Documentation

| | |
|---|---|
| [Public results report](ghost_sim_ros2/docs/GHOST_PUBLIC_RESULTS_REPORT.md) | Headline evidence, consolidated |
| [Guided hardware validation](ghost_sim_ros2/docs/GHOST_GUIDED_HARDWARE_VALIDATION_20260716.md) | Directional response and reacquisition |
| [Closed-loop GNC SIL](ghost_sim_ros2/docs/GHOST_CLOSED_LOOP_GNC_SIL.md) | Guidance and control harness |
| [Mission architecture](ghost_sim_ros2/docs/GHOST_DRONE_MISSION_SOFTWARE.md) | Full demo design and run guide |
| [Requirements traceability](ghost_sim_ros2/docs/GHOST_X_FINAL_TRACEABILITY.csv) | 34 rows, requirement to evidence |
| [Approved and prohibited claims](ghost_sim_ros2/docs/GHOST_X_APPROVED_CLAIMS.md) | What the project may and may not state |
| [Hardware BOM](ghost_sim_ros2/docs/GHOST_HARDWARE_BOM.md) | Parts and interface control |
| [Evidence integrity](ghost_sim_ros2/docs/GHOST_EVIDENCE_INTEGRITY.md) | Packaging and SHA-256 verification |

Release: [GHOST-X v1.0.0](https://github.com/XpiredRuby/ghost-vins-eskf/releases/tag/ghost-x-v1.0.0)

## Author

**Vinayak Manoj Nair** · B.S. Aerospace Engineering, Texas A&M University

Technical review, reproducibility feedback and estimation or GNC discussion are welcome through GitHub issues.
