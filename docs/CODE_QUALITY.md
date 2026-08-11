# Code Quality Policy

GHOST-X treats code-quality automation the same way it treats engineering evidence: a green gate should have a clear meaning and should not be introduced merely for appearance.

## Enforced now

Ruff is configured for a deliberately small set of high-confidence Python correctness checks:

- syntax errors (`E9`),
- invalid comparison/exception constructs (`F63`),
- invalid control-flow/definition constructs (`F7`),
- undefined names (`F82`).

Run locally with:

```bash
python3 -m pip install -r requirements-dev.txt
ruff check .
```

The same check is suitable for pre-commit through `.pre-commit-config.yaml`.

## Not enforced as a gate yet

Broad stylistic Ruff rules, Black formatting, and repository-wide C++ formatting are intentionally not made blocking in the initial hardening pass. Enabling a formatter over a mature mixed research repository without reviewing the baseline would create a large cosmetic diff and obscure engineering changes.

The next expansion should be evidence-driven:

1. measure current violations,
2. separate correctness defects from style debt,
3. fix or explicitly exclude generated/frozen/historical material,
4. only then make the broader rule set required.

Frozen result/evidence artifacts are never reformatted merely to satisfy a style tool.
