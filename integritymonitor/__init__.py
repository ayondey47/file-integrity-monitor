"""File integrity monitoring via cryptographic hashing."""

from .monitor import (
    hash_file,
    build_baseline,
    compare,
    ChangeReport,
)

__all__ = ["hash_file", "build_baseline", "compare", "ChangeReport"]
__version__ = "1.0.0"
