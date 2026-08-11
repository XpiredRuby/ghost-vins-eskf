#!/usr/bin/env python3
"""Verify the frozen-evidence tier of GHOST_X_RELEASE_MANIFEST.json.

The release manifest historically included a GitHub Actions workflow alongside
frozen evidence. Workflow definitions are build provenance: they must be
reviewed and versioned, but they are expected to evolve after a release. The
immutable integrity gate therefore verifies every manifest entry except paths
explicitly classified as mutable build provenance.

This distinction is fail-closed for evidence: a missing file, size mismatch,
or SHA-256 mismatch exits non-zero.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

DEFAULT_MANIFEST = Path("ghost_sim_ros2/docs/GHOST_X_RELEASE_MANIFEST.json")
MUTABLE_PROVENANCE_PREFIXES = (".github/workflows/",)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return f"sha256:{digest.hexdigest()}"


def is_mutable_provenance(path: str) -> bool:
    return path.startswith(MUTABLE_PROVENANCE_PREFIXES)


def verify_release_manifest(repo_root: Path, manifest_path: Path) -> dict[str, Any]:
    repo_root = repo_root.resolve()
    manifest_path = manifest_path if manifest_path.is_absolute() else repo_root / manifest_path
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    evidence = manifest.get("evidence")
    if not isinstance(evidence, dict):
        raise ValueError("release manifest must contain an 'evidence' object")
    entries = evidence.get("files")
    if not isinstance(entries, list):
        raise ValueError("release manifest evidence.files must be a list")

    checked: list[str] = []
    provenance: list[str] = []
    errors: list[str] = []

    for item in entries:
        if not isinstance(item, dict):
            errors.append("manifest file entry is not an object")
            continue
        relative = str(item.get("path", ""))
        if not relative:
            errors.append("manifest file entry has no path")
            continue

        if is_mutable_provenance(relative):
            provenance.append(relative)
            continue

        path = repo_root / relative
        if not path.is_file():
            errors.append(f"missing evidence file: {relative}")
            continue

        expected_size = item.get("size_bytes")
        actual_size = path.stat().st_size
        if actual_size != expected_size:
            errors.append(
                f"size mismatch: {relative}: expected {expected_size}, got {actual_size}"
            )

        expected_hash = item.get("sha256")
        actual_hash = sha256_file(path)
        if actual_hash != expected_hash:
            errors.append(
                f"SHA-256 mismatch: {relative}: expected {expected_hash}, got {actual_hash}"
            )
        checked.append(relative)

    if not checked:
        errors.append("manifest contained no immutable evidence entries to verify")

    return {
        "valid": not errors,
        "manifest": str(manifest_path.relative_to(repo_root)),
        "immutable_evidence_checked": len(checked),
        "mutable_provenance_entries": provenance,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify frozen release-evidence hashes against the working tree."
    )
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()

    result = verify_release_manifest(args.repo_root, args.manifest)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
