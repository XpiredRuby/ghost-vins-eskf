# GHOST-X

**Occlusion-tolerant target-state estimation for GPS-denied robotics, implemented on Raspberry Pi / ROS 2 and evaluated with hardware evidence plus deterministic software truth.**

[![CI](https://github.com/XpiredRuby/ghost-vins-eskf/actions/workflows/ci.yml/badge.svg)](https://github.com/XpiredRuby/ghost-vins-eskf/actions/workflows/ci.yml)
[![Closed-Loop GNC SIL](https://github.com/XpiredRuby/ghost-vins-eskf/actions/workflows/closed-loop-gnc-sil.yml/badge.svg)](https://github.com/XpiredRuby/ghost-vins-eskf/actions/workflows/closed-loop-gnc-sil.yml)
[![Regression](https://github.com/XpiredRuby/ghost-vins-eskf/actions/workflows/ghost-x-regression.yml/badge.svg)](https://github.com/XpiredRuby/ghost-vins-eskf/actions/workflows/ghost-x-regression.yml)
![ROS 2 Jazzy](https://img.shields.io/badge/ROS%202-Jazzy-22314E)
![C++17](https://img.shields.io/badge/C%2B%2B-17%20%2F%20Eigen-00599C)
![Platform](https://img.shields.io/badge/target-Raspberry%20Pi-C51A4A)

GHOST-X studies what happens when a visual target disappears: the estimator must propagate state and uncertainty through the blackout, expose when its output is prediction-only, and recover when measurements return. The current target-estimation path uses a **formal Interacting Multiple Model (IMM)** estimator alongside a bounded **GHOST-MH** comparison architecture. A separate portable C++ core also contains an attitude ESKF; it is not the headline target tracker.

**[Live results site](https://xpiredruby.github.io/ghost-vins-eskf/)** · **[Interactive hardware replay](https://xpiredruby.github.io/ghost-vins-eskf/demo.html)** · **[Engineering results](ghost_sim_ros2/docs/GHOST_PUBLIC_RESULTS_REPORT.md)** · **[Estimator architecture](docs/ESTIMATOR_ARCHITECTURE.md)**

![Hardware XY path](ghost_sim_ros2/docs/assets/ghost_live_plots/ghost_live_xy_path.png)

## Evidence at a glance

The evidence source matters as much as the number. Hardware behavior, controlled software truth, and closed-loop SIL are kept separate so software-truth accuracy is not presented as physical accuracy.

### HARDWARE — Raspberry Pi + USB UVC + AprilTag

Real camera measurements and simultaneous estimator output, preserved and replayable.

| Metric | Recorded value |
|---|---:|
| Run duration | 48.28 s |
| Vision measurements | 655 |
| Camera pose rate | 13.57 Hz |
| Estimator output rate | 30.01 Hz |
| Longest prediction-only stretch | 77 steps |
| Longest measurement gap survived | 2.849 s |

A separate guided campaign confirmed correct left/right and closer/farther response and reacquisition after a measured **2.451 s** occlusion. This is relative-response and dropout evidence, not metrology-grade position truth.

### CONTROLLED SOFTWARE TRUTH — estimator evaluation

A frozen deterministic campaign uses analytic truth so estimator error can be computed without implying physical accuracy. The public results package contains the retained 24-trial campaign, formal IMM results, GHOST-MH comparison, consistency analysis, fault injection, and C++/Python numerical-equivalence evidence.

See the [engineering results report](ghost_sim_ros2/docs/GHOST_PUBLIC_RESULTS_REPORT.md) for the published metrics and their limitations.

### SIL — closed-loop guidance and control

Three fixed-seed scenarios run the same estimator inside relative-standoff guidance, an acceleration-limited controller, actuator lag, follower dynamics, and a TRACKING / PREDICTION / SAFE_HOLD supervisor.

| Scenario | Final standoff error | RMS after 5 s | Peak estimator error | Safe-hold time |
|---|---:|---:|---:|---:|
| Nominal, target visible | 0.00114 m | 0.05319 m | 0.02673 m | 0.0 s |
| 1.5 s dropout | 0.000353 m | 0.05535 m | 0.16357 m | 0.0 s |
| 4.0 s dropout | 0.00986 m | 0.31648 m | 0.41683 m | 2.0 s |

These are deterministic **software-in-the-loop** results, not hardware accuracy claims.

### Mission demonstration

A simulated observer tracks a moving target through a GPS-denied local map, loses visual line of sight behind buildings twice, continues prediction, navigates to a collision-free vantage point, and reacquires.

`456` predicted outputs while hidden · `2` reacquisitions · `12.30 m` observer travel · `0` collisions or boundary violations · verdict **PASS**

## System architecture

```mermaid
flowchart TD
    T[AprilTag target] -->|optical| C[USB UVC camera]
    C -->|V4L2 / USB| PI[Raspberry Pi · ROS 2 Jazzy]
    PI --> V[AprilTag pose publisher]
    V --> M[/ghost/vision/target_pose]
    M --> IMM[Formal IMM target tracker]
    M --> MH[GHOST-MH comparison tracker]
    IMM --> TELE[Covariance · mode probabilities · measurement age · dropout state]
    MH --> TELE2[Candidate futures · relative weights · dropout context]
    IMM --> REC[Recorder · deterministic replay · analysis]
    MH --> REC
    IMM --> SIL[Closed-loop GNC SIL]
    SIL --> SUP[TRACKING / PREDICTION / SAFE_HOLD]
```

The portable C++ core also includes an attitude ESKF, CV/CTRV target-filter components, and guidance code. See [Estimator architecture](docs/ESTIMATOR_ARCHITECTURE.md) for the distinction between supporting filter components and the estimator used for the published target-tracking results.

## What makes the project auditable

- **Uncertainty is part of the output.** Covariance, mode probabilities, measurement age, prediction-only state, degradation, and reacquisition are exposed rather than hidden.
- **Negative results are retained.** The public report preserves rejected trials, missed runtime bounds, and the stationary-hold baseline that beat GHOST-MH in one guided dropout case.
- **Claims are scoped by evidence source.** Hardware behavior is not combined with analytic software truth into one accuracy claim.
- **Regression is machine-readable.** Requirements, tests, retained evidence, deterministic replay, and release manifests are versioned in the repository.
- **CI gates are expected to fail closed.** A green check should mean its validation actually ran; skipped inputs are treated as a defect in the verification pipeline, not as success.

## Run it

Full mission demo:

```bash
source /opt/ros/jazzy/setup.bash
cd ~/ghost_ws && source install/setup.bash
ros2 launch ghost_sim_ros2 ghost_drone_mission.launch.py
```

Dashboard at `http://<PI_IP>:8088`.

Closed-loop GNC SIL, no hardware needed:

```bash
PYTHONPATH=ghost_sim_ros2 python3 ghost_sim_ros2/analysis/closed_loop_gnc_sil.py --out ghost_gnc_sil/manual
```

Portable C++ core:

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release -DGHOST_BUILD_ROS2_NODES=OFF
cmake --build build --parallel
ctest --test-dir build --output-on-failure
```

Build the ROS 2 package:

```bash
colcon build --packages-select ghost_sim_ros2 --symlink-install
```

## Scope and claim boundary

**Demonstrated:** hardware AprilTag pipeline on Raspberry Pi over ROS 2 · live target estimation with covariance/status telemetry · prediction, degradation and reacquisition through real measurement loss · deterministic estimator evaluation on analytic truth · deterministic closed-loop GNC in software · fault injection, regression and requirements traceability · reproducible replay and SHA-256 evidence packaging.

**Not claimed:** metrology-grade absolute accuracy · statistically proven universal superiority of one tracker over another · general object tracking beyond AprilTags · VIO/SLAM · PX4 integration · hard-real-time certification · autonomous flight · flight qualification.

Physical accuracy numbers will be published only if the predeclared controlled physical campaign is completed with defensible ground truth. The protocol and analysis tooling are retained in the repository.

## Stack

`C++17` · `Eigen` · `Python` · `ROS 2 Jazzy` · `Raspberry Pi` · `AprilTag` · `V4L2 / UVC` · `CMake` · `GitHub Actions`

Interacting Multiple Model estimation · Kalman filtering · covariance propagation · sensor fusion · GPS-denied navigation · occlusion-tolerant tracking · guidance and control · software-in-the-loop simulation · fault injection · fixed-lag smoothing · requirements traceability · deterministic replay

## Repository map

```text
ghost-vins-eskf/
├── .github/workflows/     verification, regression, analysis and Pages automation
├── docs/                  current protocols and engineering documentation
├── ghost_sim_ros2/
│   ├── analysis/          IMM, GNC SIL, covariance, campaign and timing tools
│   ├── docs/              reports, runbooks, BOM and public site
│   ├── ghost_sim_ros2/    ROS 2 nodes
│   ├── launch/            launch files
│   ├── test/              unit and integration tests
│   └── tools/             collection, conductor and evidence tooling
├── src/                   portable C++ filtering/guidance components
├── test/                  portable C++ tests
└── tools/                 Raspberry Pi operator scripts
```

Older design documents are development history, not evidence that every historical concept is implemented today.

## Technical documentation

| Document | Purpose |
|---|---|
| [Estimator architecture](docs/ESTIMATOR_ARCHITECTURE.md) | Current estimator roles, interfaces, dropout behavior and limitations |
| [Public results report](ghost_sim_ros2/docs/GHOST_PUBLIC_RESULTS_REPORT.md) | Headline evidence with source boundaries |
| [Guided hardware validation](ghost_sim_ros2/docs/GHOST_GUIDED_HARDWARE_VALIDATION_20260716.md) | Directional response and reacquisition |
| [Closed-loop GNC SIL](ghost_sim_ros2/docs/GHOST_CLOSED_LOOP_GNC_SIL.md) | Guidance and control harness |
| [Mission architecture](ghost_sim_ros2/docs/GHOST_DRONE_MISSION_SOFTWARE.md) | Full demonstration design and run guide |
| [Requirements traceability](ghost_sim_ros2/docs/GHOST_X_FINAL_TRACEABILITY.csv) | Requirement-to-test/evidence mapping |
| [Approved and prohibited claims](ghost_sim_ros2/docs/GHOST_X_APPROVED_CLAIMS.md) | Explicit claim boundary |
| [Failure gallery](ghost_sim_ros2/docs/GHOST_X_FAILURE_GALLERY.md) | Retained failed assumptions and limitations |
| [Evidence integrity](ghost_sim_ros2/docs/GHOST_EVIDENCE_INTEGRITY.md) | Packaging and SHA-256 integrity model |

Release: [GHOST-X v1.0.0](https://github.com/XpiredRuby/ghost-vins-eskf/releases/tag/ghost-x-v1.0.0)

## License and author

MIT licensed; see [LICENSE](LICENSE).

**Vinayak Manoj Nair** · B.S. Aerospace Engineering, Texas A&M University

Technical review, reproducibility feedback, estimation discussion, and GNC critique are welcome through GitHub issues.
