"""Stage 4: define the adapter protocol for deployment and Playwright acceptance checks.

The protocol is the boundary between deterministic orchestration and a concrete Oriana
platform adapter. SpecificationRuntimeRunner implements bounded, specification-linked
smoke/form acceptance with optional reversible deployment into an isolated environment.
"""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from oriana_codegen.domain.models import ValidationResult


class RuntimeAcceptanceRunner(Protocol):
    """Platform adapter contract for deployment and Playwright acceptance checks."""

    def __call__(self, package_dir: Path) -> ValidationResult:
        ...