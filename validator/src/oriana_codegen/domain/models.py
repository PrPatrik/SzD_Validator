"""Pydantic models for validation layers, findings, results, and run context.

These models define the common contract between the CLI, individual validators, and
the orchestration chain. They make failures serializable and preserve artifact,
location, severity, timing, and configuration information in the final report.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, computed_field


class Severity(StrEnum):
    ERROR = "error"
    WARNING = "warning"


class ValidationStatus(StrEnum):
    PASS = "PASS"
    FAIL = "FAIL"
    BLOCKED = "BLOCKED"
    ERROR = "ERROR"
    SKIPPED = "SKIPPED"


class SchemaConformanceMode(StrEnum):
    PLATFORM_COMPATIBLE = "platform_compatible"
    STRICT = "strict"


class FindingCategory(StrEnum):
    INPUT = "input"
    ARTIFACT = "artifact"
    CONFIGURATION = "configuration"
    ENVIRONMENT = "environment"
    EXECUTION = "execution"


class ValidationLayer(StrEnum):
    STATIC_INTEGRITY = "static_integrity"
    SCHEMA_CONFORMANCE = "schema_conformance"
    CORPORATE_VALIDATOR = "corporate_validator"
    RUNTIME_ACCEPTANCE = "runtime_acceptance"


class ValidationFinding(BaseModel):
    model_config = ConfigDict(extra="forbid")

    layer: ValidationLayer
    rule_id: str
    severity: Severity
    category: FindingCategory = FindingCategory.ARTIFACT
    artifact: str | None = None
    artifact_path: str | None = None
    location: str | None = None
    element_path: str | None = None
    error_type: str | None = None
    line: int | None = None
    column: int | None = None
    rule_id_inferred: bool = False
    repairable: bool = False
    message: str
    suggested_fix: str | None = None


class ValidationRunContext(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(default_factory=lambda: uuid4().hex)
    started_at_utc: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    validation_profile: str
    package_hash: str
    platform_version: str | None = None
    ruleset_version: str | None = None
    schema_bundle_hash: str | None = None
    validator_version: str | None = None
    effective_config: dict[str, Any] = Field(default_factory=dict)


class ValidationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    layer: ValidationLayer
    status: ValidationStatus
    findings: list[ValidationFinding] = Field(default_factory=list)
    duration_ms: float = 0
    metadata: dict[str, Any] = Field(default_factory=dict)
    run_context: ValidationRunContext | None = None

    @computed_field
    @property
    def passed(self) -> bool:
        return self.status == ValidationStatus.PASS
