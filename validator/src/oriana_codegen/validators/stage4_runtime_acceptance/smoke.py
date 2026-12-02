"""One explicit read-only screen/record check; never a full acceptance verdict."""

from __future__ import annotations

import hashlib
import re
import time
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from oriana_codegen.config import PROJECT_ROOT
from oriana_codegen.domain.models import FindingCategory, ValidationFinding
from oriana_codegen.validators.stage4_runtime_acceptance.connection import (
    ReadOnlyRuntimeAdapter,
    RuntimeConnectionResult,
    _complete_connection_result,
    _execute_probes,
    _ProbeFailure,
    prepare_readonly_connection,
)
from oriana_codegen.validators.stage4_runtime_acceptance.preflight import (
    SpecificationReference,
    _check_file_hash,
    _finding,
    _local_path,
    _read_model,
)


Identifier = Annotated[str, Field(pattern=r"^[A-Za-z_][A-Za-z0-9_]{0,127}$")]
NonBlank = Annotated[str, Field(min_length=1, max_length=256, pattern=r"\S")]
ValueType = Literal["string", "integer", "decimal", "boolean", "date", "datetime", "null"]


def _typed_value(kind: ValueType, value: str | None) -> object:
    if kind == "null":
        if value is not None:
            raise ValueError("Expected SQL NULL.")
        return None
    if value is None:
        raise ValueError("Unexpected SQL NULL.")
    if kind == "string":
        return value
    if kind == "integer" and re.fullmatch(r"[+-]?\d+", value):
        return int(value)
    if kind == "decimal" and re.fullmatch(r"[+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", value):
        return Decimal(value)
    if kind == "boolean" and value.casefold() in {"true", "false", "0", "1"}:
        return value.casefold() in {"true", "1"}
    if kind == "date" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return date.fromisoformat(value)
    if kind == "datetime":
        match = re.fullmatch(
            r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}"
            r"(?:\.(\d{1,7}))?(?:Z|[+-]\d{2}:\d{2})?", value,
        )
        if match:
            # datetime alone truncates SQL datetime2's seventh fractional digit.
            return (
                datetime.fromisoformat(value.replace("Z", "+00:00")).replace(microsecond=0),
                Decimal("0." + (match.group(1) or "0")),
            )
    raise ValueError("Value does not match its declared type.")


class _PlanModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class ExpectedField(_PlanModel):
    type: ValueType
    value: Annotated[str, Field(max_length=4000)] | None

    @model_validator(mode="after")
    def valid_typed_value(self) -> ExpectedField:
        try:
            _typed_value(self.type, self.value)
        except InvalidOperation:
            raise ValueError("Invalid decimal expectation.") from None
        return self


class ScreenBinding(_PlanModel):
    path: Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]+/Screen[A-Za-z0-9_-]+$")]
    ready_selector: NonBlank


class RecordBinding(_PlanModel):
    schema_name: Identifier = "dbo"
    table: Identifier
    key_column: Identifier
    record_id: Annotated[int, Field(ge=-(2**63), lt=2**63)] | Annotated[str, Field(min_length=1, max_length=4000)]
    expected: dict[Identifier, ExpectedField] = Field(min_length=1, max_length=32)

    @model_validator(mode="after")
    def unique_columns(self) -> RecordBinding:
        if len({name.casefold() for name in self.expected}) != len(self.expected):
            raise ValueError("Column bindings must be case-insensitively unique.")
        return self


class ReadOnlySmokePlan(_PlanModel):
    format_version: Literal["1"]
    id: NonBlank
    criterion_id: NonBlank
    target_id: NonBlank
    specification: SpecificationReference
    screen: ScreenBinding
    record: RecordBinding


class FieldComparison(BaseModel):
    column: str
    type: ValueType
    expected: str | None
    actual: str | None
    matched: bool


class SmokeCheck(BaseModel):
    name: Literal["screen", "record"]
    status: Literal["PASS", "FAIL", "ERROR", "SKIPPED"] = "SKIPPED"
    duration_ms: float = 0


class RuntimeSmokeResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scope: Literal["readonly_runtime_smoke"] = "readonly_runtime_smoke"
    status: Literal["SMOKE_PASS", "FAIL", "BLOCKED", "ERROR"] = "BLOCKED"
    full_acceptance: Literal[False] = False
    deployment_performed: Literal[False] = False
    id: str | None = None
    criterion_id: str | None = None
    target_id: str | None = None
    specification_hash: str | None = None
    plan_hash: str | None = None
    record_id: int | str | None = None
    connection: RuntimeConnectionResult | None = None
    checks: list[SmokeCheck] = Field(default_factory=lambda: [
        SmokeCheck(name="screen"), SmokeCheck(name="record"),
    ])
    comparisons: list[FieldComparison] = Field(default_factory=list)
    findings: list[ValidationFinding] = Field(default_factory=list)
    duration_ms: float = 0


def _perform_smoke(
    adapter: ReadOnlyRuntimeAdapter, plan: ReadOnlySmokePlan, result: RuntimeSmokeResult,
) -> None:
    from paramiko import SSHException
    from playwright.sync_api import Error as PlaywrightError

    for check in result.checks:
        started = time.perf_counter()
        try:
            if check.name == "screen":
                adapter.open_screen(plan.screen.path, plan.screen.ready_selector)
                check.status = "PASS"
            else:
                binding = plan.record
                rows = adapter.read_record(
                    binding.schema_name, binding.table, binding.key_column,
                    binding.record_id, list(binding.expected),
                )
                result.record_id = binding.record_id
                if len(rows) > 1:
                    raise _ProbeFailure(
                        "RUNTIME_RECORD_AMBIGUOUS", "More than one record matches the configured exact key.",
                    )
                if not rows:
                    check.status = "FAIL"
                    result.findings.append(_finding(
                        "RUNTIME_RECORD_MISSING", "The expected exact-key record was not found.",
                        FindingCategory.ARTIFACT,
                    ))
                else:
                    for column, expected in binding.expected.items():
                        actual = rows[0][column]
                        try:
                            matched = _typed_value(expected.type, actual) == _typed_value(
                                expected.type, expected.value,
                            )
                        except (ValueError, InvalidOperation):
                            matched = False
                        result.comparisons.append(FieldComparison(
                            column=column, type=expected.type,
                            expected=expected.value, actual=actual, matched=matched,
                        ))
                    check.status = "PASS" if all(item.matched for item in result.comparisons) else "FAIL"
                    if check.status == "FAIL":
                        result.findings.append(_finding(
                            "RUNTIME_RECORD_MISMATCH", "Record values differ from the explicit smoke expectations.",
                            FindingCategory.ARTIFACT,
                        ))
        except _ProbeFailure as exc:
            check.status = "ERROR"
            result.findings.append(_finding(exc.rule_id, str(exc), FindingCategory.EXECUTION))
        except (SSHException, PlaywrightError, OSError, EOFError, UnicodeError):
            check.status = "ERROR"
            result.findings.append(_finding(
                f"RUNTIME_SMOKE_{check.name.upper()}",
                f"The {check.name} check could not be completed; raw exception details are withheld.",
                FindingCategory.EXECUTION,
            ))
        finally:
            check.duration_ms = (time.perf_counter() - started) * 1000
        if check.status == "ERROR":
            break
    if any(check.status == "ERROR" for check in result.checks):
        result.status = "ERROR"
    elif any(check.status == "FAIL" for check in result.checks):
        result.status = "FAIL"
    elif all(check.status == "PASS" for check in result.checks):
        result.status = "SMOKE_PASS"


def run_readonly_smoke(
    config_file: str | Path, plan_file: str | Path, *, allow_readonly_connect: bool = False,
) -> RuntimeSmokeResult:
    started = time.perf_counter()
    result = RuntimeSmokeResult()
    if not allow_readonly_connect:
        result.findings.append(_finding(
            "RUNTIME_CONNECTION_APPROVAL", "Read-only smoke checks require --allow-readonly-connect.",
        ))
    else:
        _prepare_and_run(config_file, plan_file, result)
    result.duration_ms = (time.perf_counter() - started) * 1000
    return result


def _prepare_and_run(config_file: str | Path, plan_file: str | Path, result: RuntimeSmokeResult) -> None:
    try:
        plan_path = _local_path(plan_file, PROJECT_ROOT)
    except (OSError, ValueError):
        result.findings.append(_finding(
            "RUNTIME_SMOKE_PLAN", "Smoke plan path must be local and usable.", FindingCategory.INPUT,
        ))
        return
    plan, raw = _read_model(plan_path, ReadOnlySmokePlan, "RUNTIME_SMOKE_PLAN", result.findings)
    if plan is None or raw is None:
        return
    result.plan_hash = hashlib.sha256(raw).hexdigest()
    result.id, result.criterion_id, result.target_id = plan.id, plan.criterion_id, plan.target_id
    result.specification_hash = _check_file_hash(
        plan.specification.file, plan.specification.sha256, plan_path.parent,
        "RUNTIME_SPECIFICATION_VERSION", result.findings,
    )
    environment, known_hosts, findings = prepare_readonly_connection(config_file)
    result.findings.extend(findings)
    if environment is not None and environment.config.target.target_id != plan.target_id:
        result.findings.append(_finding(
            "RUNTIME_SMOKE_TARGET", "Smoke plan belongs to a different target configuration.",
        ))
    if result.findings or environment is None or known_hosts is None:
        return
    connection_started = time.perf_counter()
    result.connection = RuntimeConnectionResult(target_id=plan.target_id)
    _execute_probes(
        environment, known_hosts, result.connection,
        after_login=lambda adapter: _perform_smoke(adapter, plan, result),
    )
    _complete_connection_result(result.connection, connection_started)
    if not result.connection.connected:
        result.status = "ERROR" if result.connection.status == "ERROR" else "BLOCKED"
