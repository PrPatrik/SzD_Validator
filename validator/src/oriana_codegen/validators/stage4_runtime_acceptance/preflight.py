"""Local-only runtime preparation; never connects, deploys, or executes tests."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path, PureWindowsPath
from typing import Annotated, Literal, TypeVar
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError, computed_field, model_validator

from oriana_codegen.domain.models import (
    FindingCategory,
    Severity,
    ValidationFinding,
    ValidationLayer,
)
from oriana_codegen.validators.inventory import build_inventory


Text = Annotated[str, Field(min_length=1)]
Sha256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
CREDENTIAL_VARIABLES = {
    "os_user": "ORIANA_VM_OS_USER",
    "os_pass": "ORIANA_VM_OS_PASS",
    "app_user": "ORIANA_APP_USER",
    "app_pass": "ORIANA_APP_PASS",
    "sql_user": "ORIANA_SQL_USER",
    "sql_pass": "ORIANA_SQL_PASS",
}


class _InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)


class RuntimeTarget(_InputModel):
    target_id: Text
    instance: Annotated[str, Field(pattern=r"^[A-Za-z][A-Za-z0-9_-]*$")]
    spa_url: Text
    xml_root: Text
    sql_database: Text
    ssh_host: Annotated[str, Field(pattern=r"^[A-Za-z0-9_.:-]+$")]
    ssh_port: int = Field(default=22, ge=1, le=65535)
    sql_auth: Literal["windows", "sql"] = "windows"
    sql_server: Annotated[str, Field(pattern=r"^[A-Za-z0-9_.\\,:-]+$")] = "localhost"


class CredentialsSource(_InputModel):
    mode: Literal["file", "environment"]
    file: Text | None = None

    @model_validator(mode="after")
    def check_source(self) -> CredentialsSource:
        if (self.mode == "file") != (self.file is not None):
            raise ValueError("File credentials require a path; environment credentials forbid one.")
        return self


class RuntimePreflightConfig(_InputModel):
    format_version: Literal["1"]
    target: RuntimeTarget
    credentials: CredentialsSource
    browser: Literal["chromium"]
    browser_executable: Text
    timeout_seconds: int = Field(gt=0, le=3600)
    known_hosts_file: Text | None = None
    authenticated_selector: Text | None = None


class RuntimeCredentials(BaseModel):
    model_config = ConfigDict(extra="forbid")

    os_user: str
    os_pass: SecretStr
    app_user: str
    app_pass: SecretStr
    sql_user: str | None = None
    sql_pass: SecretStr | None = None


@dataclass(frozen=True)
class PreparedRuntimeEnvironment:
    config: RuntimePreflightConfig
    directory: Path
    credentials: RuntimeCredentials = field(repr=False)


class SpecificationReference(_InputModel):
    id: Text
    version: Text
    file: Text
    sha256: Sha256


class RuntimeTestReference(_InputModel):
    id: Text
    criterion_id: Text
    file: Text
    sha256: Sha256


class RuntimeTestManifest(_InputModel):
    format_version: Literal["1"]
    package_hash: Sha256
    specification: SpecificationReference
    tests: list[RuntimeTestReference] = Field(min_length=1)

    @model_validator(mode="after")
    def unique_test_ids(self) -> RuntimeTestManifest:
        if len({test.id for test in self.tests}) != len(self.tests):
            raise ValueError("Test identifiers must be unique.")
        return self


class RuntimePreflightResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scope: Literal["local_runtime_preflight"] = "local_runtime_preflight"
    status: Literal["READY", "BLOCKED"]
    runtime_executed: Literal[False] = False
    findings: list[ValidationFinding] = Field(default_factory=list)
    duration_ms: float
    target_id: str | None = None
    package_hash: str | None = None
    specification_hash: str | None = None
    test_manifest_hash: str | None = None
    tests_checked: int = 0

    @computed_field
    @property
    def ready(self) -> bool:
        return self.status == "READY"


Model = TypeVar("Model", bound=BaseModel)


def _finding(
    rule_id: str,
    message: str,
    category: FindingCategory = FindingCategory.CONFIGURATION,
) -> ValidationFinding:
    return ValidationFinding(
        layer=ValidationLayer.RUNTIME_ACCEPTANCE,
        rule_id=rule_id,
        severity=Severity.ERROR,
        category=category,
        message=message,
        suggested_fix="Correct the runtime inputs and rerun the requested runtime command.",
    )


def _local_path(raw: str | Path, base: Path) -> Path:
    if PureWindowsPath(raw).drive.startswith("\\\\"):
        raise ValueError("Network paths are not local preflight inputs.")
    path = Path(raw).expanduser()
    path = path if path.is_absolute() else base / path
    resolved = path.resolve()
    if PureWindowsPath(resolved).drive.startswith("\\\\"):
        raise ValueError("Network paths are not local preflight inputs.")
    return resolved


def _read_model(
    path: Path, model: type[Model], rule: str, findings: list[ValidationFinding],
) -> tuple[Model | None, bytes | None]:
    try:
        content = path.read_bytes()
    except OSError:
        findings.append(_finding(
            rule, "Required local JSON file is missing or unreadable.", FindingCategory.INPUT,
        ))
        return None, None
    try:
        # Validate decoded JSON in Python mode so strict models also reject coercions.
        value = model.model_validate(json.loads(content))
    except (UnicodeDecodeError, json.JSONDecodeError, ValidationError, ValueError):
        findings.append(_finding(
            rule, "Local JSON input is malformed, unsupported, or does not match its schema.",
            FindingCategory.INPUT,
        ))
        return None, content
    return value, content


def _check_target(target: RuntimeTarget, findings: list[ValidationFinding]) -> None:
    try:
        url = urlsplit(target.spa_url)
        valid_url = (
            url.scheme in {"http", "https"}
            and bool(url.hostname)
            and url.port != 0
            and url.username is None
            and url.password is None
            and not url.query
            and not url.fragment
            and url.path.rstrip("/").casefold() == f"/{target.instance}".casefold()
            and not any(char.isspace() for char in target.spa_url)
        )
    except ValueError:
        valid_url = False
    xml_root = PureWindowsPath(target.xml_root)
    valid_xml = (
        xml_root.is_absolute()
        and not xml_root.drive.startswith("\\\\")
        and ".." not in xml_root.parts
        and xml_root.name.casefold() == "xml"
        and xml_root.parent.name.casefold() == target.instance.casefold()
    )
    if not valid_url or not valid_xml:
        findings.append(_finding(
            "RUNTIME_TARGET_MISMATCH",
            "SPA instance path and absolute Windows XML root must match "
            "the explicitly configured instance. URL credentials, query and fragment are forbidden.",
        ))


def _check_credentials(
    source: CredentialsSource, base: Path, findings: list[ValidationFinding],
) -> RuntimeCredentials | None:
    required = ("os_user", "os_pass", "app_user", "app_pass")
    if source.mode == "environment":
        values = {
            key: os.environ.get(variable, "") for key, variable in CREDENTIAL_VARIABLES.items()
        }
        if all(values[key].strip() for key in required):
            return RuntimeCredentials.model_validate({key: value for key, value in values.items() if value})
        findings.append(_finding(
            "RUNTIME_CREDENTIALS",
            "Required OS and application credential environment variables are missing or empty.",
        ))
        return None
    assert source.file is not None
    try:
        path = _local_path(source.file, base)
        content = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError, ValueError):
        findings.append(_finding(
            "RUNTIME_CREDENTIALS", "Credential file is not a readable local UTF-8 file.",
        ))
        return None
    values = {}
    duplicate = False
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if key not in CREDENTIAL_VARIABLES:
            continue
        duplicate |= key in values
        values[key] = re.sub(r"\s+#.*$", "", value).strip()
    if duplicate or any(not values.get(key) for key in required):
        findings.append(_finding(
            "RUNTIME_CREDENTIALS",
            "Credential file must define os_user, os_pass, app_user and app_pass exactly once "
            "with non-empty values.",
        ))
        return None
    return RuntimeCredentials.model_validate(values)


def _check_environment(
    config: RuntimePreflightConfig, base: Path, findings: list[ValidationFinding],
) -> None:
    for module in ("paramiko", "playwright"):
        if importlib.util.find_spec(module) is None:
            findings.append(_finding(
                "RUNTIME_DEPENDENCY",
                f"Required runtime Python package is not installed: {module}.",
                FindingCategory.ENVIRONMENT,
            ))
    try:
        browser = _local_path(config.browser_executable, base)
        with browser.open("rb") as stream:
            present = bool(stream.read(1))
        if not present or (os.name == "nt" and browser.suffix.casefold() != ".exe"):
            raise ValueError("Not a browser executable file.")
    except (OSError, ValueError):
        findings.append(_finding(
            "RUNTIME_BROWSER",
            "Configured Chromium executable must be a readable, non-empty local executable file.",
            FindingCategory.ENVIRONMENT,
        ))


def _check_file_hash(
    filename: str, expected_hash: str, base: Path, rule: str,
    findings: list[ValidationFinding],
) -> str | None:
    try:
        content = _local_path(filename, base).read_bytes()
    except (OSError, ValueError):
        findings.append(_finding(rule, "Referenced local file is missing or unreadable.", FindingCategory.INPUT))
        return None
    actual_hash = hashlib.sha256(content).hexdigest()
    if not content.strip() or actual_hash != expected_hash:
        findings.append(_finding(
            rule, "Referenced file is empty or does not match the manifest SHA-256.",
            FindingCategory.INPUT,
        ))
    return actual_hash


def prepare_runtime_environment(
    config_file: str | Path,
) -> tuple[PreparedRuntimeEnvironment | None, list[ValidationFinding]]:
    """Read and check local inputs shared by preflight and connection diagnostics."""
    from oriana_codegen.config import PROJECT_ROOT

    findings: list[ValidationFinding] = []
    try:
        config_path = _local_path(config_file, PROJECT_ROOT)
    except (OSError, ValueError):
        return None, [_finding(
            "RUNTIME_CONFIGURATION", "Runtime configuration path must be local and usable.",
        )]
    config, _ = _read_model(config_path, RuntimePreflightConfig, "RUNTIME_CONFIGURATION", findings)
    if config is None:
        return None, findings
    _check_target(config.target, findings)
    credentials = _check_credentials(config.credentials, config_path.parent, findings)
    if config.target.sql_auth == "sql" and credentials is not None and (
        not credentials.sql_user or not credentials.sql_user.strip()
        or credentials.sql_pass is None or not credentials.sql_pass.get_secret_value().strip()
    ):
        findings.append(_finding(
            "RUNTIME_SQL_CREDENTIALS",
            "SQL authentication requires non-empty sql_user and sql_pass credentials.",
        ))
    _check_environment(config, config_path.parent, findings)
    if findings or credentials is None:
        return None, findings
    return PreparedRuntimeEnvironment(config, config_path.parent, credentials), findings


def run_local_preflight(
    package_dir: str | Path,
    config_file: str | Path,
    test_manifest_file: str | Path,
) -> RuntimePreflightResult:
    """Check local readiness, not Stage 1–3 results, approvals, or runtime correctness.

    Relative top-level paths use the project root. References inside a JSON file
    are relative to that file. Test files are hashed, never imported or executed.
    """
    from oriana_codegen.config import PROJECT_ROOT

    started = time.perf_counter()
    environment, findings = prepare_runtime_environment(config_file)
    result = RuntimePreflightResult(status="BLOCKED", duration_ms=0)
    manifest: RuntimeTestManifest | None = None
    if environment is not None:
        result.target_id = environment.config.target.target_id

    try:
        package = _local_path(package_dir, PROJECT_ROOT)
        if not package.is_dir():
            raise ValueError("Not a package directory.")
        inventory = build_inventory(package)
        if not inventory.artifacts or any(item.read_error for item in inventory.artifacts):
            raise ValueError("Package artifacts are absent or unreadable.")
        result.package_hash = inventory.package_hash
    except (OSError, ValueError):
        findings.append(_finding(
            "RUNTIME_PACKAGE", "Package must be a readable local directory containing XML or SQL artifacts.",
            FindingCategory.INPUT,
        ))

    try:
        manifest_path = _local_path(test_manifest_file, PROJECT_ROOT)
        manifest, raw_manifest = _read_model(
            manifest_path, RuntimeTestManifest, "RUNTIME_TEST_MANIFEST", findings,
        )
        if raw_manifest is not None:
            result.test_manifest_hash = hashlib.sha256(raw_manifest).hexdigest()
        if manifest is not None:
            if result.package_hash is not None and result.package_hash != manifest.package_hash:
                findings.append(_finding(
                    "RUNTIME_PACKAGE_VERSION", "Test manifest belongs to a different package snapshot.",
                    FindingCategory.INPUT,
                ))
            spec = manifest.specification
            result.specification_hash = _check_file_hash(
                spec.file, spec.sha256, manifest_path.parent, "RUNTIME_SPECIFICATION_VERSION", findings,
            )
            for test in manifest.tests:
                _check_file_hash(
                    test.file, test.sha256, manifest_path.parent, "RUNTIME_TEST_VERSION", findings,
                )
                result.tests_checked += 1
    except (OSError, ValueError):
        findings.append(_finding(
            "RUNTIME_TEST_MANIFEST", "Test manifest path must be local and usable.", FindingCategory.INPUT,
        ))
    result.findings = findings
    result.status = "BLOCKED" if findings else "READY"
    result.duration_ms = (time.perf_counter() - started) * 1000
    return result
