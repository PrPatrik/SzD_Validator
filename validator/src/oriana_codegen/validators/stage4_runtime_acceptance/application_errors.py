"""Bounded native API diagnostics and exact-reference, read-only SQL cause resolution."""

from __future__ import annotations

import hashlib
import json
import math
import re
import time
from collections.abc import Callable
from contextvars import ContextVar, Token
from pathlib import Path
from typing import TYPE_CHECKING, Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field

from oriana_codegen.domain.models import FindingCategory, Severity, ValidationFinding, ValidationResult, ValidationStatus
from oriana_codegen.validators.stage4_runtime_acceptance.connection import _origin, _query_sql_json
from oriana_codegen.validators.stage4_runtime_acceptance.preflight import _finding

if TYPE_CHECKING:
    from playwright.sync_api import Response
    from oriana_codegen.validators.stage4_runtime_acceptance.connection import ReadOnlyRuntimeAdapter

_REFERENCE = r"(?:[0-9]{12}\.[0-9]{4}|[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12})"
_IDENTIFIER = r"[A-Za-z_][A-Za-z0-9_]{0,127}"
_QUALIFIED = _IDENTIFIER + r"(?:\." + _IDENTIFIER + r"){0,2}"
_active: ContextVar[ApplicationErrorCollector | None] = ContextVar("application_error_reporting", default=None)


class SqlCause(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    exception_type: Literal["SqlException"] = "SqlException"
    kind: Literal["check_constraint", "foreign_key", "unique_constraint", "null_column", "sql_error"] = "sql_error"
    number: int | None = Field(default=None, ge=1, le=99999)
    table: str | None = Field(default=None, pattern="^" + _QUALIFIED + "$")
    column: str | None = Field(default=None, pattern="^" + _IDENTIFIER + "$")
    constraint: str | None = Field(default=None, pattern="^" + _IDENTIFIER + "$")


class ApplicationDiagnostic(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    operation: str = Field(pattern=r"^[A-Za-z_][A-Za-z0-9_]{0,127}$")
    http_status: int = Field(ge=100, le=599)
    kind: Literal["http", "application", "collection"] = "http"
    reference_code: str | None = Field(default=None, pattern="^" + _REFERENCE + "$")
    collection_error: Literal["body_unavailable", "invalid_json", "body_too_large", "persistence_failed"] | None = None
    lookup_status: Literal["pending", "missing_reference", "resolved", "not_found", "ambiguous", "unavailable", "unrecognized"]
    lookup_error: Literal["read_failed", "invalid_result", "scope_unavailable"] | None = None
    sql: SqlCause | None = None
    authentication_probe: Literal["pending", "resolved"] | None = None

    @property
    def resolved_login_probe(self) -> bool:
        return (
            self.authentication_probe == "resolved" and self.operation.casefold() == "login"
            and self.http_status == 422 and self.kind == "http"
            and self.collection_error is None and self.sql is None
        )

    def summary(self) -> str:
        parts = [self.operation, f"HTTP {self.http_status}"]
        if self.reference_code:
            parts.append("reference=" + self.reference_code)
        if self.collection_error:
            parts.append("collection=" + self.collection_error)
        if self.sql is not None:
            parts.extend(["SqlException", self.sql.kind])
            for key in ("number", "table", "column", "constraint"):
                value = getattr(self.sql, key)
                if value is not None:
                    parts.append(f"{key}={value}")
        return "; ".join(parts)


def extract_sql_cause(message: str, stack: str) -> SqlCause | None:
    text = message + "\n" + stack
    if not re.search(r"(?:System|Microsoft)\.Data\.SqlClient\.SqlException\b", text):
        return None
    cause = SqlCause()
    lowered = text.lower()
    for marker, kind in (
        ("check constraint", "check_constraint"), ("foreign key", "foreign_key"),
        ("reference constraint", "foreign_key"), ("unique", "unique_constraint"),
        ("cannot insert the value null", "null_column"),
    ):
        if marker in lowered:
            cause.kind = kind
            break
    for field, pattern in (
        ("table", r"""\b(?:table|object)\s+["'](""" + _QUALIFIED + r""")["']"""),
        ("column", r"""\bcolumn\s+["'](""" + _IDENTIFIER + r""")["']"""),
        ("constraint", r"""\bconstraint\s+["'](""" + _IDENTIFIER + r""")["']"""),
    ):
        match = re.search(pattern, text, re.I)
        if match:
            setattr(cause, field, match.group(1))
    number = re.search(r"\bError Number:\s*([1-9][0-9]{0,4})\b", text)
    if number:
        cause.number = int(number.group(1))
    return cause


def _unwrap(payload: object) -> object:
    for _ in range(3):
        if isinstance(payload, dict) and "d" in payload:
            payload = payload["d"]
        elif isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except json.JSONDecodeError:
                break
        else:
            break
    return payload


def _application_failure(payload: object) -> bool:
    if isinstance(payload, dict):
        return (
            any(payload.get(key) is False for key in ("Success", "success"))
            or any(payload.get(key) is True for key in ("HasError", "IsError", "hasError", "isError"))
            or any(payload.get(key) not in (None, False, "", "0", [], {}) for key in (
                "Error", "error", "Errors", "errors", "ErrorMessage", "errorMessage",
                "ErrorCode", "errorCode", "Exception", "exception", "ExceptionType",
            ))
            or payload.get("Status") in ("error", "ERROR", "failed", "Failed")
        )
    return isinstance(payload, str) and bool(
        re.search(_REFERENCE, payload)
        and re.search(r"error|exception|hiba|nem siker\u00fclt|sikertelen", payload, re.I)
    )


class ApplicationErrorCollector:
    def __init__(self, adapter: ReadOnlyRuntimeAdapter):
        self.target = adapter.environment.config.target
        self.target_json = self.target.model_dump_json()
        self.target_sha256 = hashlib.sha256(self.target_json.encode()).hexdigest()
        self.started = time.monotonic()
        self.directory: Path | None = None
        self.errors: list[ApplicationDiagnostic] = []
        self.resolved_login_probes: list[ApplicationDiagnostic] = []
        self.login_probe_pages: dict[int, int] = {}
        self.pages: set[int] = set()
        self.truncated = False
        self.baseline_log_id: int | None = None

    def observe_page(self, adapter: ReadOnlyRuntimeAdapter) -> None:
        current = _active.get()
        collector = current if current is not None and current.target_json == self.target_json else self
        adapter.application_errors = collector
        if adapter.context is not None and id(adapter.context) not in collector.pages:
            adapter.context.on("response", collector.observe)
            collector.pages.add(id(adapter.context))

    def observe(self, response: Response) -> None:
        url = urlsplit(response.url)
        base = urlsplit(self.target.spa_url).path.rstrip("/") + "/"
        if _origin(response.url) != _origin(self.target.spa_url) or not url.path.casefold().startswith(base.casefold()):
            return
        native = "/effectorproxyservice.asmx/" in url.path.lower()
        if not native and response.request.resource_type not in {"xhr", "fetch"}:
            return
        operation = url.path.rstrip("/").rsplit("/", 1)[-1]
        if not re.fullmatch(_IDENTIFIER, operation):
            operation = "api_request"
        if len(self.errors) + len(self.resolved_login_probes) >= 64:
            self.truncated = True
            return
        payload: object = None
        issue = None
        try:
            if int(response.headers.get("content-length", "0")) > 1024 * 1024:
                issue = "body_too_large"
            else:
                body = response.body()
                if len(body) > 1024 * 1024:
                    issue = "body_too_large"
                else:
                    try:
                        payload = _unwrap(json.loads(body))
                    except (ValueError, UnicodeError):
                        payload = body.decode("utf-8", errors="replace")
                        issue = "invalid_json"
        except Exception:
            issue = "body_unavailable"
        if response.status < 400 and not _application_failure(payload) and not (native and issue):
            return
        encoded = json.dumps(payload, ensure_ascii=False) if payload is not None else ""
        references = set(re.findall(r"(?<![A-Za-z0-9])(" + _REFERENCE + r")(?![A-Za-z0-9])", encoded))
        reference = next(iter(references)) if len(references) == 1 else None
        item = ApplicationDiagnostic(
            operation=operation, http_status=response.status, reference_code=reference,
            kind="http" if response.status >= 400 else "application" if _application_failure(payload) else "collection",
            collection_error=issue, lookup_status="pending" if reference else "missing_reference",
        )
        if native and operation.casefold() == "login" and response.status == 422 and issue is None:
            try:
                request = response.request.post_data_json
                request = request.get("requestJson") if isinstance(request, dict) else None
                if isinstance(request, str) and len(request) <= 16384:
                    request = json.loads(request)
                if (isinstance(request, dict) and set(request) == {"TryUserPass", "DisplayProfile"}
                        and request["TryUserPass"] is True
                        and isinstance(request["DisplayProfile"], str) and request["DisplayProfile"]):
                    self.login_probe_pages[id(item)] = id(response.request.frame.page)
                    item.authentication_probe = "pending"
            except Exception:
                pass
        self.errors.append(item)
        try:
            self.persist()
        except OSError:
            if len(self.errors) < 64 and not any(item.collection_error == "persistence_failed" for item in self.errors):
                self.errors.append(ApplicationDiagnostic(
                    operation="persist_application_diagnostics", http_status=response.status,
                    kind="collection", collection_error="persistence_failed", lookup_status="missing_reference",
                ))

    def login_probes(self, page: object) -> tuple[ApplicationDiagnostic, ...]:
        return tuple(item for item in self.errors if item.authentication_probe == "pending"
                     and self.login_probe_pages.get(id(item)) == id(page))

    def resolve_login_probes(self, probes: tuple[ApplicationDiagnostic, ...]) -> None:
        identities = {id(item) for item in probes if item.authentication_probe == "pending"
                      and id(item) in self.login_probe_pages}
        for item in self.errors:
            if id(item) in identities:
                item.authentication_probe = "resolved"
                self.resolved_login_probes.append(item)
                self.login_probe_pages.pop(id(item), None)
        self.errors[:] = [item for item in self.errors if id(item) not in identities]
        self.persist()

    def resolve(self, adapter: ReadOnlyRuntimeAdapter) -> None:
        for error in self.errors:
            if error.lookup_status != "pending":
                continue
            if self.baseline_log_id is None:
                error.lookup_status, error.lookup_error = "unavailable", "scope_unavailable"
                continue
            age = min(86520, math.ceil(time.monotonic() - self.started) + 120)
            statement = f"""
SET NOCOUNT ON;
SELECT JSON_QUERY(COALESCE((SELECT TOP(2) ReferenceCode AS reference_code,
 LEFT(Message,16384) AS message,LEFT(StackTrace,32768) AS stack
 FROM dbo.FSYS_ExceptionLog
 WHERE CONVERT(varbinary(128),ReferenceCode)=CONVERT(varbinary(128),N'{error.reference_code}')
 AND ID>{self.baseline_log_id}
 AND [Date]>=DATEADD(second,-{age},GETDATE()) AND [Date]<=DATEADD(second,120,GETDATE())
 ORDER BY ID DESC FOR JSON PATH),N'[]')) AS entries
FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;
"""
            try:
                result = _query_sql_json(adapter, statement)
            except Exception:
                error.lookup_status, error.lookup_error = "unavailable", "read_failed"
                continue
            entries = result.get("entries")
            if not isinstance(entries, list) or len(entries) > 2 or any(
                not isinstance(row, dict) or row.get("reference_code") != error.reference_code
                or not isinstance(row.get("message", ""), str) or not isinstance(row.get("stack", ""), str)
                or len(row.get("message", "")) > 16384 or len(row.get("stack", "")) > 32768
                for row in entries
            ):
                error.lookup_status, error.lookup_error = "unavailable", "invalid_result"
            elif not entries:
                error.lookup_status = "not_found"
            elif len(entries) != 1:
                error.lookup_status = "ambiguous"
            else:
                error.sql = extract_sql_cause(entries[0].get("message", ""), entries[0].get("stack", ""))
                error.lookup_status = "resolved" if error.sql is not None else "unrecognized"
        self.persist()

    def persist(self) -> None:
        if self.directory is None or not (self.errors or self.resolved_login_probes):
            return
        from oriana_codegen.validators.stage4_runtime_acceptance.recovery import _atomic_json

        _atomic_json(self.directory / "application-diagnostics.json", {
            "target_sha256": self.target_sha256, "truncated": self.truncated,
            "errors": [item.model_dump(exclude_none=True) for item in (*self.errors, *self.resolved_login_probes)],
        })

    def finish(self, adapter: ReadOnlyRuntimeAdapter) -> list[ValidationFinding]:
        try:
            self.resolve(adapter)
        except (OSError, ValueError):
            return [_finding(
                "RUNTIME_APPLICATION_DIAGNOSTICS",
                "Application diagnostics could not be persisted; inspect runtime evidence.",
                FindingCategory.EXECUTION,
            )]
        return []


def begin_application_reporting(adapter: ReadOnlyRuntimeAdapter, directory: Path) -> Token | None:
    collector = getattr(adapter, "application_errors", None)
    if not isinstance(collector, ApplicationErrorCollector):
        return None
    collector.directory = directory
    try:
        baseline = _query_sql_json(adapter, "SELECT COALESCE(MAX(ID),0) AS last_id FROM dbo.FSYS_ExceptionLog FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;")
        value = baseline.get("last_id")
        if type(value) is int and value >= 0:
            collector.baseline_log_id = value
    except Exception:
        collector.baseline_log_id = None
    return _active.set(collector)


def end_application_reporting(token: Token | None) -> None:
    if token is not None:
        _active.reset(token)


def load_application_diagnostics(directory: Path, target_sha256: str | None = None) -> list[ApplicationDiagnostic]:
    try:
        with (directory / "application-diagnostics.json").open("rb") as handle:
            content = handle.read(1024 * 1024 + 1)
    except FileNotFoundError:
        return []
    if len(content) > 1024 * 1024:
        raise ValueError("Application diagnostics exceed the size limit.")
    payload = json.loads(content)
    if (
        not isinstance(payload, dict)
        or not re.fullmatch(r"[a-f0-9]{64}", str(payload.get("target_sha256", "")))
        or (target_sha256 is not None and payload["target_sha256"] != target_sha256)
        or not isinstance(payload.get("truncated"), bool)
        or not isinstance(payload.get("errors"), list) or len(payload["errors"]) > 64
    ):
        raise ValueError("Application diagnostics have invalid target or shape.")
    diagnostics = [ApplicationDiagnostic.model_validate(item) for item in payload["errors"]]
    if any(item.authentication_probe == "resolved" and not item.resolved_login_probe for item in diagnostics):
        raise ValueError("Invalid resolved login probe diagnostics.")
    return diagnostics


def apply_application_diagnostics(payload: dict, diagnostics: list[ApplicationDiagnostic]) -> None:
    payload.pop("root_cause", None)
    if diagnostics:
        payload["application_diagnostics"] = [item.model_dump(exclude_none=True) for item in diagnostics]
        reference = payload.get("failure_reference_code")
        if not isinstance(reference, str) or re.fullmatch(_REFERENCE, reference) is None:
            return
        matches = [item for item in diagnostics if not item.resolved_login_probe
                   and item.kind != "collection" and item.reference_code == reference]
        if payload.get("status") != "PASS" and len(matches) == 1:
            payload["root_cause"] = matches[0].model_dump(exclude_none=True)


def add_application_diagnostics(result: ValidationResult, diagnostics: list[ApplicationDiagnostic]) -> None:
    payload = {"status": result.status.value, "failure_reference_code": result.metadata.get("failure_reference_code")}
    apply_application_diagnostics(payload, diagnostics)
    result.metadata.pop("root_cause", None)
    result.metadata.update({key: value for key, value in payload.items() if key not in {"status", "failure_reference_code"}})
    for item in diagnostics:
        if item.resolved_login_probe:
            finding = _finding(
                "RUNTIME_LOGIN_SESSION_PROBE",
                "Anonymous session probe was superseded by verified authentication; " + item.summary(),
                FindingCategory.EXECUTION,
            )
            finding.severity = Severity.WARNING
            result.findings.append(finding)
            continue
        finding = _finding("RUNTIME_APPLICATION_ERROR", item.summary(), FindingCategory.EXECUTION)
        finding.suggested_fix = "Inspect the application operation and identified SQL binding; do not change rollback safety rules."
        if result.status == ValidationStatus.PASS or item.kind == "collection":
            finding.severity = Severity.WARNING
        result.findings.append(finding)
        if item.lookup_status not in {"resolved", "missing_reference"}:
            lookup = _finding(
                "RUNTIME_APPLICATION_LOG_LOOKUP",
                f"{item.operation}: server log resolution={item.lookup_status}; original API failure is retained.",
                FindingCategory.EXECUTION,
            )
            lookup.severity = Severity.WARNING
            result.findings.append(lookup)


def update_runtime_application_diagnostics(payload: dict, directory: Path) -> None:
    try:
        apply_application_diagnostics(payload, load_application_diagnostics(directory, payload.get("target_sha256")))
    except (OSError, ValueError, TypeError):
        payload.update(
            status="ERROR", full_acceptance=False,
            application_diagnostics_error="Application diagnostics are unreadable or invalid; inspect saved evidence.",
        )


def update_validation_application_diagnostics(result: ValidationResult, directory: Path) -> None:
    try:
        add_application_diagnostics(result, load_application_diagnostics(directory, result.metadata.get("target_sha256")))
    except (OSError, ValueError, TypeError):
        result.status = ValidationStatus.ERROR
        result.metadata["full_acceptance"] = False
        result.findings.append(_finding(
            "RUNTIME_APPLICATION_DIAGNOSTICS",
            "Application diagnostics are unreadable or invalid; inspect saved evidence.",
            FindingCategory.EXECUTION,
        ))


def render_application_diagnostics(metadata: dict, cell: Callable[[object], str]) -> list[str]:
    lines: list[str] = []
    application_errors = metadata.get("application_diagnostics", [])
    if application_errors:
        root = metadata.get("root_cause")
        if isinstance(root, dict):
            sql = root.get("sql", {})
            details = [root.get("operation"), f"HTTP {root.get('http_status')}", root.get("reference_code"),
                       sql.get("exception_type"), sql.get("constraint"), sql.get("table"), sql.get("column")]
            lines.extend(["", "### Application root cause", "",
                          " - ".join(cell(value) for value in details if value is not None)])
        lines.extend([
            "", "### Application/API diagnostics", "",
            "| Operation | HTTP | Reference | SQL type | Table | Column | Constraint | Log lookup | Collection |",
            "|---|---|---|---|---|---|---|---|---|",
        ])
        for diagnostic in application_errors:
            sql = diagnostic.get("sql", {})
            lines.append("| " + " | ".join(cell(value) for value in (
                diagnostic.get("operation"), diagnostic.get("http_status"), diagnostic.get("reference_code"),
                sql.get("kind"), sql.get("table"), sql.get("column"), sql.get("constraint"),
                diagnostic.get("lookup_status"), diagnostic.get("collection_error"),
            )) + " |")
    return lines
