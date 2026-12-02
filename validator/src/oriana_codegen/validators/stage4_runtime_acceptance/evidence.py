"""Durable local JSON evidence and bounded atomic replacement."""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from pathlib import Path


def replace_file(source: Path, destination: Path) -> None:
    for attempt in range(3):
        try:
            source.replace(destination)
            return
        except PermissionError as error:
            if attempt == 2 or getattr(error, "winerror", None) not in (5, 32, 33):
                raise


def write_json(
    path: Path, payload: object, *, temporary: Path | None = None,
    default: Callable[[object], object] | None = None,
) -> None:
    temporary = path.with_suffix(".tmp") if temporary is None else temporary
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, default=default)
        handle.flush()
        os.fsync(handle.fileno())
    replace_file(temporary, path)