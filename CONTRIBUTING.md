# Contributing to GHOST-X

GHOST-X is an aerospace/GNC portfolio and research repository built around claim discipline. Contributions are welcome, but a change must not make an engineering claim stronger than the evidence that supports it.

## Before opening a pull request

1. Describe the engineering problem and why the change is needed.
2. Keep numerical results and retained evidence unchanged unless the purpose of the PR is explicitly to regenerate a declared experiment or release artifact.
3. Add or update tests for behavioral changes. A regression test should demonstrate a failure mode, not merely exercise a line of code.
4. Preserve evidence boundaries: hardware, controlled software truth, SIL, replay/derived output, and unvalidated proposals must not be presented as equivalent evidence.
5. State any assumptions or limitations introduced by the change.

## Development checks

For the portable C++ core:

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release -DGHOST_BUILD_ROS2_NODES=OFF
cmake --build build --parallel
ctest --test-dir build --output-on-failure
```

For the Python analysis environment:

```bash
python3 -m pip install -r requirements.txt
cd ghost_sim_ros2
PYTHONPATH="$PWD" python3 -m pytest
```

The deterministic GHOST-X regression workflow and release-evidence integrity workflow provide additional repository-level gates.

## Pull request description

Please include:

- **Problem / root cause**
- **Change**
- **Evidence or tests**
- **Claim impact** — explicitly say `none` when the change does not alter an approved claim
- **Known limitations / follow-up**

## Evidence changes

Do not edit frozen evidence simply to make a check pass. If an evidence-integrity gate detects drift, determine whether the file changed improperly or whether a new declared evidence baseline/release is required.
