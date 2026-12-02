"""Load shared validation paths and options from a local .env file.

The configuration centralizes package, XSD, baseline, corporate Validator, and
runtime settings. Values passed explicitly on the CLI still take precedence, while
the .env file stays local and must never contain committed credentials.
"""

from __future__ import annotations

import os
import hashlib
import json
import logging
from dataclasses import dataclass
from pathlib import Path

from oriana_codegen.domain.models import SchemaConformanceMode


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ENV_FILE = PROJECT_ROOT / ".env"


def validator_config_hash(path: Path | None) -> str | None:
    """Optional audit fingerprint; Stage 3 separately reports invalid configuration."""
    if path is None:
        return None
    try:
        filename = path / "validatorsettings.json" if path.is_dir() else path
        return hashlib.sha256(filename.read_bytes()).hexdigest()
    except OSError as exc:
        logging.getLogger(__name__).warning("Validator configuration fingerprint unavailable: %s", exc)
        return None


def resolve_project_path(path: str | Path) -> Path:
    resolved = Path(path).expanduser()
    if not resolved.is_absolute():
        resolved = PROJECT_ROOT / resolved
    return resolved.resolve()


def effective_validation_config(
    *,
    xsd_dir: Path | None,
    baseline_dir: Path | None,
    schema_mode: SchemaConformanceMode,
    allow_sql_only: bool,
    validator_exe: Path | None,
    validator_config: Path | None,
    dacpac_dir: Path | None,
    validator_run_root: Path | None,
    dacpac_required: bool,
    dacpac_enabled: bool,
    build_manifest: Path | None,
    validator_timeout_seconds: int,
    run_runtime_acceptance: bool,
    allowed_external_references: frozenset[str],
) -> dict[str, object]:
    """Shared audit/report snapshot of the settings used for a validation run."""
    return {
        "xsd_dir": str(xsd_dir) if xsd_dir else None,
        "baseline_dir": str(baseline_dir) if baseline_dir else None,
        "schema_mode": schema_mode.value,
        "allow_sql_only": allow_sql_only,
        "validator_exe": str(validator_exe) if validator_exe else None,
        "validator_configured": validator_exe is not None,
        "validator_config": str(validator_config) if validator_config else None,
        "validator_config_sha256": validator_config_hash(validator_config),
        "dacpac_dir": str(dacpac_dir) if dacpac_dir else None,
        "validator_run_root": str(validator_run_root) if validator_run_root else None,
        "dacpac_required": dacpac_required,
        "dacpac_enabled": dacpac_enabled,
        "build_manifest": str(build_manifest) if build_manifest else None,
        "validator_timeout_seconds": validator_timeout_seconds,
        "dacpac_configured": dacpac_dir is not None,
        "runtime_acceptance_requested": run_runtime_acceptance,
        "allowed_external_references": sorted(allowed_external_references),
    }


@dataclass(frozen=True)
class ValidationSettings:
    package_dir: Path | None
    xsd_dir: Path
    baseline_dir: Path
    validator_exe: Path | None
    validator_config: Path | None
    dacpac_dir: Path | None
    validator_timeout: int
    validator_output_file: Path | None
    run_runtime_acceptance: bool
    allowed_external_references: frozenset[str]
    report_file: Path | None
    schema_mode: SchemaConformanceMode = SchemaConformanceMode.PLATFORM_COMPATIBLE
    allow_sql_only: bool = False
    validator_run_root: Path | None = None
    dacpac_required: bool = True
    build_manifest: Path | None = None
    dacpac_enabled: bool = True
    runtime_config: Path | None = None
    runtime_plan: Path | None = None
    runtime_output: Path | None = None
    runtime_test_file: Path | None = None
    runtime_test_args: tuple[str, ...] = ()
    runtime_approved_target: str | None = None
    runtime_allow_connect: bool = False
    runtime_allow_deploy: bool = False
    runtime_allow_test_writes: bool = False
    runtime_test_timeout: int = 1800


def _read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def _value(values: dict[str, str], key: str, default: str = "") -> str:
    return os.environ.get(key, values.get(key, default)).strip()


def _path(raw: str) -> Path | None:
    return resolve_project_path(raw) if raw else None


def _bool(values: dict[str, str], key: str, default: str) -> bool:
    return _value(values, key, default).lower() in {"1", "true", "yes", "on"}


def _test_arguments(raw: str) -> tuple[str, ...]:
    arguments = json.loads(raw)
    if not isinstance(arguments, list) or len(arguments) > 128 or any(
        not isinstance(argument, str) or not argument or len(argument) > 4096 or "\0" in argument
        for argument in arguments
    ):
        raise ValueError("ORIANA_RUNTIME_TEST_ARGS must be a JSON array of bounded nonempty strings.")
    return tuple(arguments)


def load_settings(env_file: str | Path | None = None) -> ValidationSettings:
    values = _read_env_file(Path(env_file) if env_file else DEFAULT_ENV_FILE)
    references = frozenset(
        item.strip()
        for item in _value(values, "ORIANA_ALLOWED_EXTERNAL_REFERENCES").split(",")
        if item.strip()
    )
    return ValidationSettings(
        package_dir=_path(_value(values, "ORIANA_PACKAGE_DIR")),
        xsd_dir=resolve_project_path(_value(values, "ORIANA_XSD_DIR", r"C:\Oriana\szakdoga\xsd")),
        baseline_dir=resolve_project_path(_value(values, "ORIANA_BASELINE_DIR", r"C:\Oriana\szakdoga\baseline")),
        validator_exe=_path(_value(values, "ORIANA_VALIDATOR_EXE")),
        validator_config=_path(_value(values, "ORIANA_VALIDATOR_CONFIG")),
        dacpac_dir=_path(_value(values, "ORIANA_DACPAC_DIR")),
        validator_timeout=int(_value(values, "ORIANA_VALIDATOR_TIMEOUT", "120")),
        validator_output_file=_path(_value(values, "ORIANA_VALIDATOR_OUTPUT_FILE")),
        run_runtime_acceptance=_bool(values, "ORIANA_RUN_RUNTIME_ACCEPTANCE", "false"),
        allowed_external_references=references,
        report_file=_path(_value(values, "ORIANA_REPORT_FILE")),
        schema_mode=SchemaConformanceMode(
            _value(values, "ORIANA_SCHEMA_MODE", SchemaConformanceMode.PLATFORM_COMPATIBLE.value).lower()
        ),
        allow_sql_only=_bool(values, "ORIANA_ALLOW_SQL_ONLY", "false"),
        validator_run_root=_path(_value(values, "ORIANA_VALIDATOR_RUN_ROOT")),
        dacpac_required=_bool(values, "ORIANA_DACPAC_REQUIRED", "true"),
        build_manifest=_path(_value(values, "ORIANA_SQL_BUILD_MANIFEST")),
        dacpac_enabled=_bool(values, "ORIANA_DACPAC_ENABLED", "true"),
        runtime_config=_path(_value(values, "ORIANA_RUNTIME_CONFIG", "runtime/runtime.local.json")),
        runtime_plan=_path(_value(values, "ORIANA_RUNTIME_PLAN")),
        runtime_output=_path(_value(values, "ORIANA_RUNTIME_OUTPUT", "run_data/runtime")),
        runtime_test_file=_path(_value(values, "ORIANA_RUNTIME_TEST_FILE")),
        runtime_test_args=_test_arguments(_value(values, "ORIANA_RUNTIME_TEST_ARGS", "[]")),
        runtime_approved_target=_value(values, "ORIANA_RUNTIME_APPROVED_TARGET") or None,
        runtime_allow_connect=_bool(values, "ORIANA_RUNTIME_ALLOW_CONNECT", "false"),
        runtime_allow_deploy=_bool(values, "ORIANA_RUNTIME_ALLOW_DEPLOY", "false"),
        runtime_allow_test_writes=_bool(values, "ORIANA_RUNTIME_ALLOW_TEST_WRITES", "false"),
        runtime_test_timeout=int(_value(values, "ORIANA_RUNTIME_TEST_TIMEOUT", "1800")),
    )