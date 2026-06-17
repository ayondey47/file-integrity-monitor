"""File integrity monitoring core.

Builds a baseline of SHA-256 hashes for every file under a directory, then later
compares the live filesystem against that baseline to report what was **added**,
**removed**, or **modified**. This is the core idea behind host-based intrusion
detection tools like Tripwire or AIDE: you can't always stop a file from being
tampered with, but you can reliably detect that it happened.
"""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass, field


def hash_file(path: str, chunk_size: int = 65536) -> str:
    """Return the SHA-256 hex digest of a file, read in chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_baseline(root: str, ignore: set[str] | None = None) -> dict[str, str]:
    """Map every file under ``root`` to its SHA-256, keyed by relative path.

    Paths are normalized to forward slashes so a baseline is portable across
    Windows and POSIX. ``ignore`` is a set of relative paths to skip.
    """
    ignore = ignore or set()
    baseline: dict[str, str] = {}
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if rel in ignore:
                continue
            baseline[rel] = hash_file(full)
    return baseline


@dataclass
class ChangeReport:
    """Differences between a baseline and the current filesystem state."""

    added: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    modified: list[str] = field(default_factory=list)

    @property
    def clean(self) -> bool:
        return not (self.added or self.removed or self.modified)

    def summary(self) -> str:
        if self.clean:
            return "OK: no changes since baseline."
        lines = [
            f"CHANGES DETECTED: {len(self.added)} added, "
            f"{len(self.removed)} removed, {len(self.modified)} modified"
        ]
        for path in self.modified:
            lines.append(f"  ~ modified: {path}")
        for path in self.added:
            lines.append(f"  + added:    {path}")
        for path in self.removed:
            lines.append(f"  - removed:  {path}")
        return "\n".join(lines)


def compare(baseline: dict[str, str], current: dict[str, str]) -> ChangeReport:
    """Compare a baseline hash map against the current state."""
    base_keys = set(baseline)
    cur_keys = set(current)
    added = sorted(cur_keys - base_keys)
    removed = sorted(base_keys - cur_keys)
    modified = sorted(
        k for k in base_keys & cur_keys if baseline[k] != current[k]
    )
    return ChangeReport(added=added, removed=removed, modified=modified)
