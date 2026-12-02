"""Structured runtime errors without exception text, commands or credentials."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from oriana_codegen.domain.models import FindingCategory, Severity, ValidationResult, ValidationStatus
from oriana_codegen.validators.stage4_runtime_acceptance.connection import _ProbeFailure, _RemoteCommandTimeout
from oriana_codegen.validators.stage4_runtime_acceptance.preflight import _finding


Phase = Literal["deploy", "restore", "runtime"]


class DeploymentDiagnostic(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    phase: Phase = "deploy"
    operation: str = Field(default="deploy", pattern=r"^[a-z_]+$", max_length=128)
    path: str | None = Field(default=None, max_length=4096)
    sql_index: int | None = Field(default=None, ge=0)
    sql_artifact: str | None = Field(default=None, max_length=256)
    attempt: int = Field(default=1, ge=1)
    exception_type: str = Field(pattern=r"^[A-Za-z_][A-Za-z0-9_]*$", max_length=128)
    message: str = Field(max_length=1024)
    suggested_fix: str = Field(max_length=1024)
    errno: int | None = None
    winerror: int | None = None
    rule_id: str | None = Field(default=None, max_length=128)
    remote_exit_code: int | None = None
    sql_errors: list[dict[str, int]] = Field(default_factory=list, max_length=256)
    remote_phase: Literal["command_start", "sql_connect", "sql_execute", "sql_readback", "sql_close"] | None = None
    stdout_bytes: int | None = Field(default=None, ge=0)
    stderr_bytes: int | None = Field(default=None, ge=0)

    @classmethod
    def from_error(
        cls, error: Exception, *, phase: Phase = "runtime", operation: str,
        path: str | None = None, sql_index: int | None = None,
        sql_artifact: str | None = None, attempt: int = 1,
    ) -> DeploymentDiagnostic:
        message = "Operation failed; arbitrary exception text is omitted to protect credentials."
        fix = "Inspect the identified operation and resource; reconcile the deployment journal before retrying."
        if isinstance(error, PermissionError):
            message = "Permission denied."
            fix = "Check permissions for the identified resource and whether another process holds a file lock."
        elif isinstance(error, FileExistsError):
            message = "Resource already exists."
            fix = "Check for an active or unfinished deployment; do not remove another run's lock."
        elif isinstance(error, FileNotFoundError):
            message = "Required file or directory was not found."
            fix = "Check the identified local or remote path and the deployment configuration."
        elif isinstance(error, TimeoutError):
            message = "Operation timed out; its remote outcome may be uncertain."
            if isinstance(error, _RemoteCommandTimeout):
                fix = (
                    "Correlate the last confirmed remote phase with server-side logs; it does not prove the cause. "
                    "Reconcile the deployment journal before retrying."
                )
        elif isinstance(error, OSError):
            message = "I/O or connection operation failed."
        elif isinstance(error, _ProbeFailure):
            message = str(error)
            sql_messages = {
                102: "SQL syntax error.", 207: "SQL column does not exist.",
                208: "SQL object does not exist.", 229: "SQL permission denied.",
                547: "SQL constraint conflict.", 2714: "SQL object already exists.",
                2627: "SQL unique constraint violation.",
            }
            if error.sql_errors:
                message = " ".join(dict.fromkeys(
                    sql_messages.get(number, f"SQL Server error {number}.") for number, _ in error.sql_errors
                ))
                fix = "Review the SQL artifact and reported SQL Server error numbers and lines; reconcile the journal before retrying."
        return cls(
            phase=phase, operation=operation, path=path, sql_index=sql_index,
            sql_artifact=sql_artifact, attempt=attempt, exception_type=type(error).__name__, message=message,
            suggested_fix=fix,
            errno=error.errno if isinstance(error, OSError) else None,
            winerror=getattr(error, "winerror", None) if isinstance(error, OSError) else None,
            rule_id=error.rule_id if isinstance(error, _ProbeFailure) else None,
            remote_exit_code=error.remote_exit_code if isinstance(error, _ProbeFailure) else None,
            sql_errors=[{"number": number, "line": line} for number, line in error.sql_errors]
            if isinstance(error, _ProbeFailure) else [],
            remote_phase=error.remote_phase if isinstance(error, _RemoteCommandTimeout) else None,
            stdout_bytes=error.stdout_bytes if isinstance(error, _RemoteCommandTimeout) else None,
            stderr_bytes=error.stderr_bytes if isinstance(error, _RemoteCommandTimeout) else None,
        )

    def summary(self) -> str:
        details = [f"{self.phase}: {self.operation}", self.exception_type]
        for name in (
            "path", "sql_index", "sql_artifact", "errno", "winerror", "rule_id", "remote_exit_code",
            "remote_phase", "stdout_bytes", "stderr_bytes",
        ):
            value = getattr(self, name)
            if value is not None:
                details.append(f"{name}={value}")
        for error in self.sql_errors:
            details.append(f"SQL error={error['number']}, line={error['line']}")
        return "; ".join(details) + ". " + self.message


def load_deployment_diagnostics(directory: Path, reported: object = None) -> list[DeploymentDiagnostic]:
    if reported is None:
        try:
            with (directory / "deployment-diagnostics.json").open("rb") as handle:
                content = handle.read(1024 * 1024 + 1)
        except FileNotFoundError:
            return []
        if len(content) > 1024 * 1024:
            raise ValueError("Deployment diagnostics exceed the size limit.")
        reported = json.loads(content)
    if not isinstance(reported, list) or len(reported) > 256:
        raise ValueError("Invalid deployment diagnostics.")
    result = [DeploymentDiagnostic.model_validate(item) for item in reported]
    if any(set(error) != {"number", "line"} for item in result for error in item.sql_errors):
        raise ValueError("Invalid SQL error location.")
    return result


def add_deployment_diagnostics(
    result: ValidationResult, diagnostics: list[DeploymentDiagnostic], *, restore_verified: bool,
) -> None:
    if diagnostics:
        result.metadata["diagnostics"] = [item.model_dump(exclude_none=True) for item in diagnostics]
    for diagnostic in diagnostics:
        rule = {
            "deploy": "RUNTIME_DEPLOY_OPERATION", "restore": "RUNTIME_RESTORE_OPERATION",
            "runtime": "RUNTIME_EXECUTION_OPERATION",
        }[diagnostic.phase]
        finding = _finding(rule, diagnostic.summary(), FindingCategory.EXECUTION)
        finding.location = diagnostic.path
        finding.suggested_fix = diagnostic.suggested_fix
        if diagnostic.phase == "restore" and restore_verified:
            finding.severity = Severity.WARNING
        else:
            result.status = ValidationStatus.ERROR
        result.findings.append(finding)
