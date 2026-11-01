"""Seed and run-metadata helpers. Every run records its config, seed, code version and metrics."""

from __future__ import annotations

import json
import platform
import random
import subprocess
import sys
from importlib import metadata
from pathlib import Path

import numpy as np


def set_seed(seed: int) -> None:
    """Set the Python and NumPy seeds. Packages with torch set the torch seed themselves."""
    random.seed(seed)
    np.random.seed(seed)


def git_revision(cwd: Path | None = None) -> str:
    """Return the current commit hash with a `-dirty` suffix, or `unknown`. Read-only git."""
    try:
        rev = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=cwd, capture_output=True, text=True, check=True
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain"], cwd=cwd, capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return f"{rev}-dirty" if dirty else rev


def environment_text() -> str:
    """Return Python, platform and installed package versions as text."""
    lines = [f"python {sys.version.split()[0]}", f"platform {platform.platform()}"]
    dists = sorted(metadata.distributions(), key=lambda d: (d.metadata["Name"] or "").lower())
    lines += [f"{d.metadata['Name']}=={d.version}" for d in dists]
    return "\n".join(lines) + "\n"


def write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
