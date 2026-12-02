"""Stage 3: preflight and execute the corporate Validator in an isolated run directory."""

from __future__ import annotations

import hashlib
import json
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from oriana_codegen.config import PROJECT_ROOT
from oriana_codegen.validators.dacpac import (
    BuildEvidenceError, check_dacpac, file_sha256, verify_build_manifest,
)
from oriana_codegen.domain.models import (
    FindingCategory,
    Severity,
    ValidationFinding,
    ValidationLayer,
    ValidationResult,
    ValidationRunContext,
    ValidationStatus,
)
from oriana_codegen.validators.stage3_corporate_validator.corporate_output import decide_status, parse_output
from oriana_codegen.validators.inventory import (
    PackageInventory,
    ROOT_TO_PLATFORM_FOLDER,
    build_inventory,
    expected_root_from_name,
)


PLATFORM_PACKAGE_FOLDERS = (
    "BusinessObject", "Chart", "ComboDefinition", "Component", "DataDefinition",
    "DisplayDefinition", "EmbeddedWebDisplay", "EditForm", "FragmentList",
    "GraphDisplay", "MinorMenu", "Profile", "Screen", "Workflow", "SQL",
)


@dataclass(frozen=True)
class ProcessOutcome:
    returncode: int | None
    stdout: bytes
    stderr: bytes
    duration_ms: float
    failure_type: str | None = None
    failure_message: str | None = None
    timed_out: bool = False


@dataclass(frozen=True)
class PreparedConfiguration:
    executable: Path
    config: Path | None
    dacpac_dir: Path | None
    dacpac_hash: str | None
    dacpac_required: bool
    coverage_reasons: tuple[str, ...]
    effective_config: dict[str, Any]


def _resolve(path: str | Path, base_dir: Path = PROJECT_ROOT) -> Path:
    resolved = Path(path).expanduser()
    if not resolved.is_absolute():
        resolved = base_dir / resolved
    return resolved.resolve()


def _finding(
    rule_id: str,
    message: str,
    category: FindingCategory,
    *,
    severity: Severity = Severity.ERROR,
    suggested_fix: str | None = None,
    artifact: str | None = None,
    artifact_path: str | None = None,
) -> ValidationFinding:
    return ValidationFinding(
        layer=ValidationLayer.CORPORATE_VALIDATOR,
        rule_id=rule_id,
        severity=severity,
        category=category,
        artifact=artifact,
        artifact_path=artifact_path,
        message=message,
        suggested_fix=suggested_fix,
    )


def _dacpac_hash(directory: Path | None) -> str | None:
    if directory is None or not directory.is_dir():
        return None
    digest = hashlib.sha256()
    found = False
    try:
        for path in sorted(directory.rglob("*.dacpac")):
            found = True
            digest.update(path.relative_to(directory).as_posix().encode("utf-8"))
            digest.update(b"\0")
            digest.update(hashlib.sha256(path.read_bytes()).digest())
            digest.update(b"\n")
    except OSError:
        return None
    return digest.hexdigest() if found else None


def check_configuration(
    executable: str | Path,
    config: str | Path | None,
    dacpac_dir: str | Path | None,
    timeout_seconds: int,
    dacpac_required: bool,
    *,
    dacpac_enabled: bool = True,
) -> tuple[PreparedConfiguration | None, list[ValidationFinding]]:
    """Check launch prerequisites without treating them as artifact failures."""
    findings: list[ValidationFinding] = []
    executable_path = _resolve(executable)
    config_path = _resolve(config) if config is not None else None
    dacpac_path = _resolve(dacpac_dir) if dacpac_enabled and dacpac_dir is not None else None
    dacpac_required = dacpac_enabled and dacpac_required

    if not executable_path.is_file():
        findings.append(_finding(
            "CORPORATE_VALIDATOR_NOT_FOUND",
            f"Validator executable was not found: {executable_path}",
            FindingCategory.ENVIRONMENT,
            suggested_fix="Configure an existing Validator.exe path.",
        ))
    if timeout_seconds <= 0:
        findings.append(_finding(
            "CORPORATE_VALIDATOR_TIMEOUT_CONFIGURATION",
            "Validator timeout must be greater than zero.",
            FindingCategory.CONFIGURATION,
            suggested_fix="Set a positive Validator timeout.",
        ))

    config_hash = None
    if config_path is not None:
        config_file = config_path / "validatorsettings.json" if config_path.is_dir() else config_path
        try:
            config_bytes = config_file.read_bytes()
            json.loads(config_bytes)
            config_hash = hashlib.sha256(config_bytes).hexdigest()
        except FileNotFoundError:
            findings.append(_finding(
                "CORPORATE_VALIDATOR_CONFIG_NOT_FOUND",
                f"Validator configuration was not found or read: {config_file}",
                FindingCategory.CONFIGURATION,
                suggested_fix="Provide a readable validatorsettings.json or omit -c to use the verified default configuration.",
            ))
        except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            findings.append(_finding(
                "CORPORATE_VALIDATOR_CONFIG_INVALID",
                f"Validator configuration could not be read as JSON: {exc}",
                FindingCategory.CONFIGURATION,
                suggested_fix="Restore a readable, valid validatorsettings.json; do not modify XML.",
            ))

    coverage_reasons: list[str] = []
    dacpac_digest = _dacpac_hash(dacpac_path) if dacpac_enabled else None
    has_dacpac = dacpac_digest is not None
    if dacpac_required and not has_dacpac:
        expected = str(dacpac_path) if dacpac_path else "ORIANA_DACPAC_DIR"
        findings.append(_finding(
            "CORPORATE_DACPAC_REQUIRED",
            f"This validation profile requires a readable DACPAC, but none was found at {expected}.",
            FindingCategory.CONFIGURATION,
            suggested_fix="Configure the profile-required DACPAC before validation; do not modify XML.",
        ))
    elif not dacpac_enabled:
        coverage_reasons.append("DACPAC and SQL build evidence checks are explicitly disabled.")
    elif not has_dacpac:
        coverage_reasons.append(
            "DACPAC validation is disabled or no .dacpac files are available; database-schema coverage is limited."
        )
    if has_dacpac and dacpac_path is not None:
        try:
            for path in dacpac_path.rglob("*.dacpac"):
                check_dacpac(path)
        except (OSError, BuildEvidenceError) as exc:
            findings.append(_finding(
                "CORPORATE_DACPAC_INVALID", str(exc), FindingCategory.CONFIGURATION,
                suggested_fix="Provide the intact output of a successful SQL build.",
            ))

    if findings:
        return None, findings
    effective_config: dict[str, Any] = {
        "validator_exe": str(executable_path),
        "validator_config": str(config_path) if config_path else None,
        "validator_config_sha256": config_hash,
        "dacpac_dir": str(dacpac_path) if dacpac_path else None,
        "dacpac_sha256": dacpac_digest,
        "dacpac_required": dacpac_required,
        "dacpac_enabled": dacpac_enabled,
        "timeout_seconds": timeout_seconds,
        "working_directory": str(PROJECT_ROOT.resolve()),
        "output_encoding": "utf-8",
    }
    return PreparedConfiguration(
        executable=executable_path,
        config=config_path,
        dacpac_dir=dacpac_path,
        dacpac_hash=dacpac_digest,
        dacpac_required=dacpac_required,
        coverage_reasons=tuple(coverage_reasons),
        effective_config=effective_config,
    ), []


def build_command(prepared: PreparedConfiguration, staged_package: Path) -> list[str]:
    command = [str(prepared.executable), "-e", "-p", str(staged_package.resolve())]
    if prepared.config is not None:
        command.extend(("-c", str(prepared.config)))
    if prepared.dacpac_dir is not None:
        command.extend(("--dacpac", str(prepared.dacpac_dir)))
    return command


def execute_validator(
    command: list[str],
    timeout_seconds: int,
    cwd: Path = PROJECT_ROOT,
) -> ProcessOutcome:
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            command,
            cwd=str(cwd.resolve()),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=False,
            timeout=timeout_seconds,
            check=False,
        )
        return ProcessOutcome(
            completed.returncode,
            completed.stdout or b"",
            completed.stderr or b"",
            (time.perf_counter() - started) * 1000,
        )
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout if isinstance(exc.stdout, bytes) else (exc.stdout or "").encode("utf-8")
        stderr = exc.stderr if isinstance(exc.stderr, bytes) else (exc.stderr or "").encode("utf-8")
        return ProcessOutcome(
            None, stdout, stderr, (time.perf_counter() - started) * 1000,
            failure_type="TimeoutExpired",
            failure_message=f"Validator exceeded {timeout_seconds}s.",
            timed_out=True,
        )
    except OSError as exc:
        return ProcessOutcome(
            None, b"", b"", (time.perf_counter() - started) * 1000,
            failure_type=type(exc).__name__, failure_message=str(exc),
        )


def _decode_output(data: bytes) -> tuple[str, bool]:
    try:
        return data.decode("utf-8"), False
    except UnicodeDecodeError:
        return data.decode("utf-8", errors="replace"), True


class CorporateValidator:
    """Run one corporate validation and retain its complete per-run evidence."""

    def __init__(
        self,
        executable: str | Path,
        config: str | Path | None = None,
        timeout_seconds: int = 120,
        output_file: str | Path | None = None,
        dacpac_dir: str | Path | None = None,
        *,
        run_root: str | Path | None = None,
        dacpac_required: bool = True,
        build_manifest: str | Path | None = None,
        dacpac_enabled: bool = True,
    ):
        self.executable = executable
        self.config = config
        self.timeout_seconds = timeout_seconds
        self.output_file = Path(output_file) if output_file else None
        self.dacpac_dir = dacpac_dir
        self.run_root = Path(run_root) if run_root else PROJECT_ROOT / "run_data"
        self.dacpac_required = dacpac_required
        self.build_manifest = build_manifest
        self.dacpac_enabled = dacpac_enabled

    def validate_package(
        self,
        package_dir: str | Path,
        inventory: PackageInventory | None = None,
        run_context: ValidationRunContext | None = None,
    ) -> ValidationResult:
        started = time.perf_counter()
        package = _resolve(package_dir)
        inventory = inventory or build_inventory(package)
        context = run_context or ValidationRunContext(
            validation_profile="corporate_validator",
            package_hash=inventory.package_hash,
            effective_config=self._configured_summary(),
        )
        if context.package_hash != inventory.package_hash:
            return self._early_result(
                package, inventory, context,
                [_finding("CORPORATE_RUN_CONTEXT_MISMATCH",
                          "Run-context package hash does not match the supplied inventory.",
                          FindingCategory.INPUT,
                          suggested_fix="Rebuild the shared inventory and rerun the validation chain.")],
                started,
            )

        run_root = _resolve(self.run_root)
        try:
            if run_root == package or package in run_root.parents:
                raise ValueError("Run logs must not be created inside the validated package.")
            run_dir = run_root / context.run_id
            if run_dir.resolve().parent != run_root or Path(context.run_id).name != context.run_id:
                raise ValueError("Run ID must name a single directory inside the run-log root.")
            run_dir.mkdir(parents=True, exist_ok=False)
            probe = run_dir / ".write-check"
            probe.write_bytes(b"")
            probe.unlink()
        except (OSError, ValueError) as exc:
            return self._early_result(
                package, inventory, context,
                [_finding("CORPORATE_RUN_LOG_DIRECTORY_UNAVAILABLE", str(exc),
                          FindingCategory.CONFIGURATION,
                          suggested_fix="Configure a writable run-log directory outside the package.")],
                started,
            )

        findings: list[ValidationFinding] = []
        if not package.is_dir():
            findings.append(_finding(
                "CORPORATE_PACKAGE_NOT_FOUND", f"Package directory does not exist: {package}",
                FindingCategory.INPUT,
                suggested_fix="Select an existing package directory; the validator was not launched.",
            ))
        elif inventory.package.resolve() != package:
            findings.append(_finding(
                "CORPORATE_INVENTORY_PACKAGE_MISMATCH",
                "The supplied inventory belongs to a different package path.",
                FindingCategory.INPUT,
                suggested_fix="Build the inventory from the exact package passed to Stage 3.",
            ))
        else:
            try:
                if not inventory.matches_current():
                    findings.append(_finding(
                        "CORPORATE_PACKAGE_CHANGED_BEFORE_RUN",
                        "Package content differs from the supplied inventory snapshot.",
                        FindingCategory.INPUT,
                        suggested_fix="Rebuild the shared inventory and rerun all stages.",
                    ))
            except OSError as exc:
                findings.append(_finding(
                    "CORPORATE_PACKAGE_READ_ERROR", str(exc), FindingCategory.ENVIRONMENT,
                    suggested_fix="Resolve package access before launching the validator.",
                ))

        prepared, configuration_findings = check_configuration(
            self.executable,
            self.config,
            self.dacpac_dir,
            self.timeout_seconds,
            self.dacpac_required,
            dacpac_enabled=self.dacpac_enabled,
        )
        findings.extend(configuration_findings)
        build_evidence: dict[str, Any] = {}
        if prepared is not None and self.dacpac_enabled and (
            self.dacpac_required or self.build_manifest is not None
        ):
            try:
                if self.build_manifest is None:
                    raise BuildEvidenceError("Successful SQL build evidence is required before Stage 3.")
                if prepared.dacpac_dir is None:
                    raise BuildEvidenceError("Build evidence requires a configured DACPAC directory.")
                manifest_path = _resolve(self.build_manifest)
                manifest = verify_build_manifest(manifest_path, inventory, prepared.dacpac_dir)
                build_evidence = {
                    "build_id": manifest.build_id,
                    "build_manifest": str(manifest_path),
                    "build_manifest_sha256": file_sha256(manifest_path),
                    "verified": True,
                }
            except (OSError, BuildEvidenceError) as exc:
                findings.append(_finding(
                    "CORPORATE_BUILD_EVIDENCE", str(exc), FindingCategory.CONFIGURATION,
                    suggested_fix="Regenerate the SQL build and its manifest from the current inputs; validation does not build SQL.",
                ))
        elif prepared is not None and self.dacpac_enabled:
            prepared = PreparedConfiguration(
                prepared.executable, prepared.config, prepared.dacpac_dir, prepared.dacpac_hash,
                prepared.dacpac_required,
                (*prepared.coverage_reasons, "SQL build provenance is not verified in the explicitly limited profile."),
                prepared.effective_config,
            )
        metadata: dict[str, Any] = {
            "run_id": context.run_id,
            "package": str(package),
            "package_hash": inventory.package_hash,
            "run_dir": str(run_dir),
            "working_directory": str(PROJECT_ROOT.resolve()),
            "returncode": None,
            "duration_ms": 0.0,
            "stdout_bytes": 0,
            "stderr_bytes": 0,
            "stdout_encoding": "utf-8",
            "coverage_limited": False,
            "coverage_reasons": [],
            "reported_warning_count": 0,
            "reported_error_count": 0,
            "validator_version": None,
            "latest_validator_version": None,
            "effective_config": prepared.effective_config if prepared else self._configured_summary(),
            "log_errors": [],
            "build_evidence": build_evidence,
        }
        if findings or prepared is None:
            return self._finish_run(
                ValidationStatus.BLOCKED, findings, metadata, context, started,
                run_dir=run_dir,
            )

        staged_package, staging_findings = self._build_staging_package(inventory, run_dir)
        if staging_findings:
            return self._finish_run(
                ValidationStatus.BLOCKED, staging_findings, metadata, context, started,
                run_dir=run_dir,
            )

        command = build_command(prepared, staged_package)
        staged_hash_before = build_inventory(staged_package).package_hash
        outcome = execute_validator(command, self.timeout_seconds, PROJECT_ROOT)
        if build_evidence:
            try:
                assert prepared.dacpac_dir is not None
                assert self.build_manifest is not None
                manifest_path = _resolve(self.build_manifest)
                verify_build_manifest(manifest_path, inventory, prepared.dacpac_dir)
                if file_sha256(manifest_path) != build_evidence["build_manifest_sha256"]:
                    raise BuildEvidenceError("Build manifest changed while validation was running.")
            except (OSError, BuildEvidenceError) as exc:
                findings.append(_finding(
                    "CORPORATE_BUILD_CHANGED", str(exc), FindingCategory.EXECUTION,
                    suggested_fix="Discard this run and validate again using immutable build outputs.",
                ))
        metadata.update({
            "argv": command,
            "returncode": outcome.returncode,
            "duration_ms": outcome.duration_ms,
            "stdout_bytes": len(outcome.stdout),
            "stderr_bytes": len(outcome.stderr),
            "staged_package": str(staged_package),
            "staged_package_hash_before": staged_hash_before,
            "dacpac_sha256": prepared.dacpac_hash,
            "coverage_limited": bool(prepared.coverage_reasons),
            "coverage_reasons": list(prepared.coverage_reasons),
            "process_failure_type": outcome.failure_type,
        })
        stdout_text, stdout_decode_error = _decode_output(outcome.stdout)
        stderr_text, stderr_decode_error = _decode_output(outcome.stderr)
        parsed = parse_output(stdout_text, stderr_text, inventory)
        findings.extend(parsed.findings)
        parsed_error_count = sum(f.severity == Severity.ERROR for f in parsed.findings)
        if outcome.returncode not in (None, 0) and parsed_error_count == 0:
            findings.append(_finding(
                "CORPORATE_VALIDATOR_UNCLASSIFIED_FAILURE",
                "Validator exited unsuccessfully without a proven artifact-error diagnostic.",
                FindingCategory.EXECUTION,
                suggested_fix="Review the preserved stdout/stderr and validator exit behavior; do not start an XML repair.",
            ))
        if (parsed.summary_error_count is not None
                and parsed.summary_error_count > parsed_error_count):
            findings.append(_finding(
                "CORPORATE_VALIDATOR_DIAGNOSTIC_MISMATCH",
                "Validator summary reports more errors than the parser could classify.",
                FindingCategory.EXECUTION,
                suggested_fix="Review the raw logs and extend parsing only from verified output formats.",
            ))
        metadata.update({
            "stdout": stdout_text,
            "stderr": stderr_text,
            "summary_warning_count": parsed.summary_warning_count,
            "summary_error_count": parsed.summary_error_count,
            "reported_warning_count": sum(f.severity == Severity.WARNING for f in parsed.findings),
            "reported_error_count": sum(f.severity == Severity.ERROR for f in parsed.findings),
            "validator_version": parsed.validator_version,
            "validation_failure_termination": parsed.validation_failure_termination,
            "latest_validator_version": parsed.latest_version,
            "coverage_limited": bool(metadata["coverage_limited"] or parsed.coverage_limited),
            "coverage_reasons": list(dict.fromkeys(
                [*metadata["coverage_reasons"], *parsed.coverage_reasons]
            )),
            "unclassified_line_count": len(parsed.unclassified_lines),
        })

        if outcome.failure_type:
            environment_failure = outcome.failure_type in {"FileNotFoundError", "PermissionError"}
            findings.append(_finding(
                "CORPORATE_VALIDATOR_TIMEOUT" if outcome.timed_out else "CORPORATE_VALIDATOR_START_ERROR",
                outcome.failure_message or "Validator process could not be started.",
                FindingCategory.ENVIRONMENT if environment_failure else FindingCategory.EXECUTION,
                suggested_fix="Resolve the executable or process environment; do not modify XML.",
            ))
        if stdout_decode_error or stderr_decode_error:
            findings.append(_finding(
                "CORPORATE_VALIDATOR_OUTPUT_ENCODING",
                "Validator output was not valid UTF-8; replacement decoding was used and raw bytes were preserved.",
                FindingCategory.EXECUTION,
                suggested_fix="Confirm output encoding before interpreting the validator messages.",
            ))

        try:
            source_changed = not inventory.matches_current()
            staged_hash_after = build_inventory(staged_package).package_hash
            staged_changed = staged_hash_after != staged_hash_before
        except OSError:
            source_changed, staged_changed = True, True
            staged_hash_after = None
        if source_changed or staged_changed:
            findings.append(_finding(
                "PACKAGE_CHANGED_DURING_VALIDATION",
                "The source or staged package changed while the corporate validator was running.",
                FindingCategory.INPUT,
                suggested_fix="Discard this result and rerun all stages against a fresh package snapshot.",
            ))
        metadata["package_unchanged"] = not source_changed
        metadata["staged_package_unchanged"] = not staged_changed
        metadata["staged_package_hash_after"] = staged_hash_after

        required_coverage_missing = prepared.dacpac_required and parsed.coverage_limited
        if required_coverage_missing:
            findings.append(_finding(
                "CORPORATE_REQUIRED_DACPAC_COVERAGE_MISSING",
                "The validator reported that required DACPAC checks were unavailable.",
                FindingCategory.CONFIGURATION,
                suggested_fix="Provide the profile-required DACPAC; do not modify XML.",
            ))

        log_errors = self._write_process_logs(run_dir, command, outcome, stdout_text, stderr_text)
        metadata["log_errors"] = log_errors
        metadata["stdout_log"] = str(run_dir / "corporate.stdout.txt")
        metadata["stderr_log"] = str(run_dir / "corporate.stderr.txt")
        metadata["report_file"] = str(run_dir / "report.json")
        if log_errors:
            findings.append(_finding(
                "CORPORATE_RUN_LOG_WRITE_ERROR",
                "One or more per-run log files could not be saved: " + "; ".join(log_errors),
                FindingCategory.EXECUTION,
                suggested_fix="Resolve run-log storage access; captured process output remains in memory.",
            ))

        status = decide_status(
            outcome.returncode,
            findings,
            execution_error=bool(
                (outcome.failure_type and outcome.failure_type not in {"FileNotFoundError", "PermissionError"})
                or stdout_decode_error or stderr_decode_error or log_errors),
            required_coverage_missing=required_coverage_missing,
            package_changed=source_changed or staged_changed,
            summary_error_count=parsed.summary_error_count,
            parsed_error_count=sum(f.severity == Severity.ERROR for f in parsed.findings),
        )
        return self._finish_run(
            status, findings, metadata, context, started,
            run_dir=run_dir, command=command, outcome=outcome,
        )

    def _finish_run(
        self,
        status: ValidationStatus,
        findings: list[ValidationFinding],
        metadata: dict[str, Any],
        context: ValidationRunContext,
        started: float,
        *,
        run_dir: Path | None = None,
        command: list[str] | None = None,
        outcome: ProcessOutcome | None = None,
    ) -> ValidationResult:
        result = self._result(status, findings, metadata, context, started)
        if run_dir is None:
            return result
        if outcome is not None:
            self._write_legacy_output_mirror(
                metadata["stdout"], metadata["stderr"], result,
            )
        report_error = self._write_report(run_dir, result, command or [], outcome)
        if report_error:
            result.metadata["report_write_error"] = report_error
            self._limit_coverage(
                result.metadata,
                "The final validation report could not be saved; durable run evidence is incomplete.",
            )
            if outcome is not None:
                result.findings.append(_finding(
                    "CORPORATE_REPORT_WRITE_ERROR",
                    f"Run report could not be saved: {report_error}",
                    FindingCategory.EXECUTION,
                    suggested_fix="Resolve run-log storage access; process findings remain available in memory.",
                ))
                result.status = ValidationStatus.ERROR
        return result

    def _configured_summary(self) -> dict[str, Any]:
        return {
            "validator_exe": str(_resolve(self.executable)),
            "validator_config": str(_resolve(self.config)) if self.config else None,
            "dacpac_dir": str(_resolve(self.dacpac_dir)) if self.dacpac_dir else None,
            "dacpac_required": self.dacpac_required,
            "dacpac_enabled": self.dacpac_enabled,
            "timeout_seconds": self.timeout_seconds,
            "run_root": str(_resolve(self.run_root)),
            "working_directory": str(PROJECT_ROOT.resolve()),
            "build_manifest": str(_resolve(self.build_manifest)) if self.build_manifest else None,
        }

    def _build_staging_package(
        self,
        inventory: PackageInventory,
        run_dir: Path,
    ) -> tuple[Path, list[ValidationFinding]]:
        staged = run_dir / "package"
        findings: list[ValidationFinding] = []
        try:
            staged.mkdir()
            for folder in PLATFORM_PACKAGE_FOLDERS:
                (staged / folder).mkdir()
            targets: set[str] = set()
            for item in inventory.artifacts:
                if item.read_error:
                    findings.append(_finding(
                        "CORPORATE_ARTIFACT_UNREADABLE",
                        f"Artifact could not be read: {item.read_error}",
                        FindingCategory.ENVIRONMENT,
                        artifact=item.name,
                        artifact_path=item.relative_path,
                        suggested_fix="Resolve file access; do not edit XML.",
                    ))
                    continue
                folder = item.platform_folder
                if not folder and item.extension == ".xml":
                    root_type = expected_root_from_name(item.name)
                    folder = ROOT_TO_PLATFORM_FOLDER.get(root_type or "")
                if not folder:
                    findings.append(_finding(
                        "CORPORATE_ARTIFACT_FOLDER_UNKNOWN",
                        f"Cannot map artifact to a Validator package folder: {item.relative_path}",
                        FindingCategory.INPUT,
                        artifact=item.name,
                        artifact_path=item.relative_path,
                        suggested_fix="Review the artifact type and platform package layout; the validator was not launched.",
                    ))
                    continue
                target = staged / folder / item.path.name
                key = target.relative_to(staged).as_posix().casefold()
                if key in targets:
                    findings.append(_finding(
                        "CORPORATE_STAGING_PATH_COLLISION",
                        f"Multiple source artifacts map to the same staged path: {key}",
                        FindingCategory.INPUT,
                        artifact=item.name,
                        artifact_path=item.relative_path,
                        suggested_fix="Resolve duplicate platform artifact paths before running Stage 3.",
                    ))
                    continue
                targets.add(key)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(item.content)
        except OSError as exc:
            findings.append(_finding(
                "CORPORATE_STAGING_ERROR",
                f"Could not create the platform-layout package copy: {exc}",
                FindingCategory.EXECUTION,
                suggested_fix="Resolve local staging storage access; the source package was not changed.",
            ))
        return staged, findings

    def _write_process_logs(
        self,
        run_dir: Path,
        command: list[str],
        outcome: ProcessOutcome,
        stdout_text: str,
        stderr_text: str,
    ) -> list[str]:
        errors: list[str] = []
        payloads = {
            "corporate.stdout.txt": stdout_text.encode("utf-8"),
            "corporate.stderr.txt": stderr_text.encode("utf-8"),
            "corporate.stdout.bin": outcome.stdout,
            "corporate.stderr.bin": outcome.stderr,
            "argv.json": json.dumps(command, ensure_ascii=True, indent=2).encode("utf-8"),
        }
        for filename, payload in payloads.items():
            try:
                (run_dir / filename).write_bytes(payload)
            except OSError as exc:
                errors.append(f"{filename}: {exc}")
        return errors

    def _write_report(
        self,
        run_dir: Path,
        result: ValidationResult,
        command: list[str],
        outcome: ProcessOutcome | None,
    ) -> str | None:
        report = {
            "run_id": result.run_context.run_id if result.run_context else None,
            "package_hash": result.run_context.package_hash if result.run_context else None,
            "status": result.status.value,
            "argv": command,
            "cwd": str(PROJECT_ROOT.resolve()),
            "returncode": outcome.returncode if outcome else None,
            "duration_ms": outcome.duration_ms if outcome else result.duration_ms,
            "effective_config": result.metadata.get("effective_config", {}),
            "result": result.model_dump(mode="json"),
        }
        try:
            (run_dir / "report.json").write_text(
                json.dumps(report, ensure_ascii=True, indent=2), encoding="utf-8"
            )
        except (OSError, TypeError, ValueError) as exc:
            return str(exc)
        return None

    def _write_legacy_output_mirror(
        self,
        stdout_text: str,
        stderr_text: str,
        result: ValidationResult,
    ) -> None:
        if self.output_file is None:
            return
        base = _resolve(self.output_file)
        package = Path(result.metadata["package"]).resolve()
        if base == package or package in base.parents:
            result.metadata["legacy_output_mirror_error"] = "Legacy output mirror is inside the validated package and was not written."
            return
        mirror = base.with_name(f"{base.stem}-{result.run_context.run_id}{base.suffix or '.txt'}")
        try:
            mirror.parent.mkdir(parents=True, exist_ok=True)
            mirror.write_text("[STDOUT]\n" + stdout_text + "\n[STDERR]\n" + stderr_text,
                              encoding="utf-8")
            result.metadata["legacy_output_mirror"] = str(mirror)
        except OSError as exc:
            result.metadata["legacy_output_mirror_error"] = str(exc)
            result.findings.append(_finding(
                "CORPORATE_LEGACY_LOG_MIRROR_ERROR",
                f"Legacy log mirror could not be written: {exc}",
                FindingCategory.EXECUTION,
                severity=Severity.WARNING,
                suggested_fix="Per-run logs remain authoritative; resolve the optional mirror path if needed.",
            ))

    @staticmethod
    def _limit_coverage(metadata: dict[str, Any], reason: str) -> None:
        metadata["coverage_limited"] = True
        metadata["coverage_reasons"] = list(dict.fromkeys([
            *metadata.get("coverage_reasons", []), reason,
        ]))

    def _result(
        self,
        status: ValidationStatus,
        findings: list[ValidationFinding],
        metadata: dict[str, Any],
        context: ValidationRunContext,
        started: float,
    ) -> ValidationResult:
        if status in {ValidationStatus.BLOCKED, ValidationStatus.ERROR}:
            self._limit_coverage(
                metadata,
                "Validation did not complete with all required checks available.",
            )
        return ValidationResult(
            layer=ValidationLayer.CORPORATE_VALIDATOR,
            status=status,
            findings=findings,
            duration_ms=(time.perf_counter() - started) * 1000,
            metadata=metadata,
            run_context=context,
        )

    def _early_result(
        self,
        package: Path,
        inventory: PackageInventory,
        context: ValidationRunContext,
        findings: list[ValidationFinding],
        started: float,
    ) -> ValidationResult:
        return self._finish_run(
            decide_status(None, findings, required_coverage_missing=True),
            findings,
            {"package": str(package), "package_hash": inventory.package_hash,
             "run_id": context.run_id, "argv": [], "effective_config": self._configured_summary()},
            context,
            started,
        )
