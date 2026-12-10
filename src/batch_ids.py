"""Deterministic content-based batch identifiers."""

import hashlib
from pathlib import Path
from collections.abc import Iterable


def generate_batch_id(input_dir: str | Path, filenames: Iterable[str]) -> str:
    """Hash named input files in the supplied order; missing files raise clearly."""
    directory = Path(input_dir)
    digest = hashlib.sha256()
    for filename in filenames:
        path = directory / filename
        if not path.is_file():
            raise FileNotFoundError(f"Batch input file not found: {path}")
        digest.update(filename.encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()[:32]
