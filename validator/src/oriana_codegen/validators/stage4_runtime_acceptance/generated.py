"""Run a trusted generated deploy test selected by project configuration."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from collections.abc import Callable
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from typing import Any
from uuid import uuid4

from oriana_codegen.config import PROJECT_ROOT
from oriana_codegen.domain.models import FindingCategory, ValidationLayer, ValidationResult, ValidationStatus
from oriana_codegen.validators.inventory import PackageInventory, build_inventory
from oriana_codegen.validators.stage4_runtime_acceptance.application_errors import (
    _REFERENCE,
    update_runtime_application_diagnostics,
    update_validation_application_diagnostics,
)
from oriana_codegen.validators.stage4_runtime_acceptance.connection import _ProbeFailure
from oriana_codegen.validators.stage4_runtime_acceptance.deployment import deployment_journal_path
from oriana_codegen.validators.stage4_runtime_acceptance.diagnostics import (
    add_deployment_diagnostics,
    load_deployment_diagnostics,
)
from oriana_codegen.validators.stage4_runtime_acceptance.evidence import write_json
from oriana_codegen.validators.stage4_runtime_acceptance.preflight import RuntimePreflightConfig, _finding
from oriana_codegen.validators.stage4_runtime_acceptance.recovery_state import recovery_evidence_sha256, recovery_main


class GeneratedTestBlocked(Exception):
    """A documented prerequisite is absent before any live mutation."""


def _valid_case_subrecord(value: object) -> bool:
    """A bounded, typed secondary diagnostic (evidence/screenshot capture failure)."""
    return (
        isinstance(value, dict)
        and set(value) == {"phase", "exception_type", "message"}
        and all(isinstance(value[key], str) and 0 < len(value[key]) <= 256 for key in ("phase", "exception_type"))
        and isinstance(value["message"], str) and 0 < len(value["message"]) <= 8192
    )


def generated_test_main(execute: Callable[[argparse.Namespace], dict], argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Atomic generated Stage 4 deployment and business tests")
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--approved-target", required=True)
    parser.add_argument("--approved-package-sha256", required=True)
    parser.add_argument("--approved-target-sha256")
    parser.add_argument("--allow-readonly-connect", action="store_true")
    parser.add_argument("--allow-deploy", action="store_true")
    parser.add_argument("--allow-test-writes", action="store_true")
    args = parser.parse_args(argv)
    args.package = args.package.resolve()
    args.config = args.config.resolve()
    args.output = args.output.resolve()
    if args.output == args.package or args.package in args.output.parents or args.output.exists():
        parser.error("Evidence must use a new directory outside the package.")
    result: dict[str, Any] = {"status": "BLOCKED", "full_acceptance": False, "restore": "SKIPPED",
              "deployment_performed": False, "business_writes_attempted": False,
              "cases": [], "checks": {"connection_close": "PASS"}}
    inventory = None
    execution_started = False
    try:
        if not args.package.is_dir():
            raise ValueError("Package directory does not exist.")
        inventory = build_inventory(args.package)
        result["package_hash"] = inventory.package_hash
        config_raw = args.config.read_bytes()
        config = RuntimePreflightConfig.model_validate_json(config_raw)
        fingerprint = hashlib.sha256(config.target.model_dump_json().encode()).hexdigest()
        result["target_sha256"] = fingerprint
        if not inventory.xml_artifacts or inventory.package_hash != args.approved_package_sha256:
            raise ValueError("Package does not match the approved nonempty XML package.")
        if args.approved_target != config.target.target_id or not args.allow_readonly_connect:
            raise ValueError("Explicit configured-target and connection approval are required.")
        if args.approved_target_sha256 is not None and args.approved_target_sha256 != fingerprint:
            raise ValueError("Target fingerprint differs from approval.")
        args.approved_target_sha256 = fingerprint
        execution_started = True
        result["checks"]["connection_close"] = "UNKNOWN"
        outcome = execute(args)
        if not isinstance(outcome, dict) or not isinstance(outcome.get("checks", {}), dict):
            raise ValueError("Invalid generated outcome")
        json.dumps(outcome)
        result.update(outcome)
        if result.get("package_hash") != inventory.package_hash or result.get("target_sha256") != fingerprint:
            raise ValueError("Test returned mismatched input fingerprints.")
        if args.config.read_bytes() != config_raw:
            result.update(status="ERROR", message="Runtime configuration changed during execution.")
    except GeneratedTestBlocked as error:
        result.update(status="BLOCKED", message=str(error), blocked_reasons=[str(error)])
        result["checks"]["connection_close"] = "PASS"
    except (KeyboardInterrupt, SystemExit):
        result.update(status="ERROR", full_acceptance=False, restore="MANUAL_REQUIRED",
                      recovery_required=True, message="Generated test was interrupted; reconcile its deployment journal before rerunning.")
        raise
    except (OSError, ValueError, KeyError, TypeError):
        result.update(status="ERROR" if execution_started else "BLOCKED",
                      recovery_required=execution_started,
                      message="Generated test inputs or outcome are invalid; inspect saved evidence before retrying.")
    except Exception:
        result.update(status="ERROR", recovery_required=True,
                      message="Generated test stopped unexpectedly; inspect recovery journals before retrying.")
    finally:
        journal_path = deployment_journal_path(args.output)
        if execution_started and journal_path.is_file():
            try:
                if journal_path.stat().st_size > 16 * 1024 * 1024:
                    raise ValueError("Invalid journal size")
                journal = json.loads(journal_path.read_bytes())
                if not isinstance(journal, dict) or not isinstance(journal.get("locked"), bool):
                    raise ValueError("Invalid deployment journal")
                result["deployment_performed"] = bool(result.get("deployment_performed") or journal.get("files") or journal.get("sql_attempts"))
                result["lock_retained"] = journal["locked"]
                if journal["locked"] or journal.get("sql_uncertain") or journal.get("recovery_required"):
                    result.update(status="ERROR", full_acceptance=False, restore="MANUAL_REQUIRED", recovery_required=True)
                    result.setdefault("checks", {})["baseline_restored"] = "ERROR"
            except (OSError, ValueError, TypeError):
                result.update(status="ERROR", full_acceptance=False, restore="MANUAL_REQUIRED", recovery_required=True,
                              message="Deployment journal is unreadable or invalid; restoration cannot be certified.")
        result.setdefault("checks", {})["package_unchanged"] = "PASS" if inventory is not None and inventory.matches_current() else "ERROR"
        if result["checks"]["package_unchanged"] != "PASS":
            result["status"] = "ERROR"
        try:
            diagnostics = load_deployment_diagnostics(args.output, result.get("diagnostics"))
            if diagnostics:
                result["diagnostics"] = [item.model_dump(exclude_none=True) for item in diagnostics]
        except (OSError, ValueError, TypeError):
            result.update(status="ERROR", full_acceptance=False, message="Runtime diagnostics are unreadable or invalid; inspect saved evidence.")
        update_runtime_application_diagnostics(result, args.output)
        result["full_acceptance"] = result["status"] == "PASS" and result.get("full_acceptance") is True
        args.output.mkdir(parents=True, exist_ok=True)
        report = args.output / "report.json"
        write_json(report, result)
    print(json.dumps({key: result[key] for key in ("status", "restore", "full_acceptance")}, ensure_ascii=True))
    return 0 if result["status"] == "PASS" else 1


class GeneratedRuntimeRunner:
    def __init__(
        self, config: Path, test_file: Path, output: Path, *, arguments: tuple[str, ...] = (),
        plan: Path | None = None, approved_target: str | None = None,
        allow_readonly_connect: bool = False, allow_deploy: bool = False,
        allow_test_writes: bool = False, timeout: int = 1800,
    ):
        self.config = config
        self.test_file = test_file
        self.output = output
        self.arguments = arguments
        self.plan = plan
        self.approved_target = approved_target
        self.allow_readonly_connect = allow_readonly_connect
        self.allow_deploy = allow_deploy
        self.allow_test_writes = allow_test_writes
        self.timeout = timeout

    def _recover_timeout(
        self, package: Path, directory: Path, inventory: PackageInventory, script: bytes,
        config_raw: bytes, plan_bytes: bytes | None, target_hash: str,
    ) -> dict:
        payload: dict[str, Any] = {"status": "ERROR", "full_acceptance": False, "restore": "MANUAL_REQUIRED",
                   "recovery_required": True, "checks": {}}
        attempt = {"status": "ERROR"}
        payload["automatic_recovery"] = attempt
        try:
            if (not self.allow_readonly_connect or not (self.allow_deploy or self.allow_test_writes)
                    or directory.resolve() != directory
                    or directory.resolve().parent != self.output.resolve()
                    or not inventory.matches_current() or self.test_file.read_bytes() != script
                    or self.config.read_bytes() != config_raw
                    or (self.plan is not None and self.plan.read_bytes() != plan_bytes)):
                raise ValueError("Timeout recovery inputs or permissions differ from the approved run.")
            manifest_path = directory / "deployment-inputs.json"
            if manifest_path.stat().st_size > 16 * 1024 * 1024:
                raise ValueError("Invalid recovery manifest size.")
            manifest = json.loads(manifest_path.read_bytes())
            run_id = manifest["run_id"]
            if not isinstance(run_id, str) or (manifest["deploy"] and not self.allow_deploy):
                raise ValueError("Invalid recovery run or deployment approval.")
            fixture_path = directory / "fixture-recovery.json"
            if fixture_path.is_file() and not self.allow_test_writes:
                if fixture_path.stat().st_size > 16 * 1024 * 1024:
                    raise ValueError("Invalid fixture recovery size.")
                fixture = json.loads(fixture_path.read_bytes())
                if fixture.get("writes_attempted") is not False:
                    raise ValueError("Fixture recovery exceeds the run's write approval.")
            evidence_hash = recovery_evidence_sha256(directory)
            recovery_directory = self.output.resolve() / (directory.name + "-recovery")
            report = recovery_directory / "recovery-report.json"
            attempt["report"] = str(report)
            if self.approved_target is None:
                # Deployment starts only after the child validated approved_target, so this means inconsistent inputs.
                raise ValueError("Recovery requires an approved target; none was configured.")
            with redirect_stdout(StringIO()):
                returncode = recovery_main([
                    "--package", str(package.resolve()), "--config", str(self.config.resolve()),
                    "--evidence", str(directory), "--output", str(recovery_directory),
                    "--approved-target", self.approved_target,
                    "--approved-target-sha256", target_hash,
                    "--approved-package-sha256", inventory.package_hash,
                    "--approved-run-id", run_id, "--approved-evidence-sha256", evidence_hash,
                    "--allow-recovery",
                ])
            if report.stat().st_size > 16 * 1024 * 1024:
                raise ValueError("Invalid recovery report size.")
            recovered = json.loads(report.read_bytes())
            if (recovered["package_hash"] != inventory.package_hash
                    or recovered["target_sha256"] != target_hash
                    or recovered["approved_run_id"] != run_id
                    or recovered["approved_evidence_sha256"] != evidence_hash
                    or not isinstance(recovered.get("checks"), dict)):
                raise ValueError("Recovery report does not bind to the timed-out run.")
            checks = recovered["checks"]
            verified = (returncode == 0 and recovered.get("status") == "PASS"
                        and recovered.get("restore") == "PASS" and recovered.get("lock_retained") is False
                        and recovered.get("recovery_required", False) is False
                        and all(value in {"PASS", "SKIPPED"} for value in checks.values())
                        and all(checks.get(key) == "PASS" for key in (
                            "baseline_restored", "deployment_close", "connection_close", "package_unchanged")))
            attempt["status"] = "PASS" if verified else "ERROR"
            payload.update(checks=checks, recovery_required=not verified)
            if isinstance(recovered.get("lock_retained"), bool):
                payload["lock_retained"] = recovered["lock_retained"]
            if verified:
                payload["restore"] = "PASS"
        except (Exception, SystemExit) as error:
            attempt["exception_type"] = type(error).__name__
        return payload

    def __call__(self, package: Path) -> ValidationResult:
        started = time.perf_counter()
        result = ValidationResult(
            layer=ValidationLayer.RUNTIME_ACCEPTANCE, status=ValidationStatus.BLOCKED,
            metadata={"scope": "generated_deploy_test", "runtime_executed": False},
        )
        directory = None
        payload = {}
        try:
            test_file = self.test_file.resolve()
            if not test_file.is_relative_to((PROJECT_ROOT / "deploy_tests").resolve()) or test_file.suffix != ".py":
                raise _ProbeFailure("RUNTIME_TEST_FILE", "Select a Python test inside the project's deploy_tests directory.")
            script = test_file.read_bytes()
            if not script or len(script) > 2 * 1024 * 1024:
                raise _ProbeFailure("RUNTIME_TEST_FILE", "Generated test must be nonempty and at most 2 MiB.")
            compile(script, str(test_file), "exec")
            if not package.is_dir():
                raise _ProbeFailure("RUNTIME_PACKAGE", "Configured package directory does not exist.")
            inventory = build_inventory(package)
            if not inventory.xml_artifacts:
                raise _ProbeFailure("RUNTIME_PACKAGE", "Runtime validation requires a nonempty XML package.")
            config_raw = self.config.read_bytes()
            config = RuntimePreflightConfig.model_validate_json(config_raw)
            target = config.target
            target_hash = hashlib.sha256(target.model_dump_json().encode()).hexdigest()
            if self.approved_target != target.target_id or not self.allow_readonly_connect:
                raise _ProbeFailure("RUNTIME_APPROVAL", "Configure the approved target and permit runtime connections explicitly.")
            if not 1 <= self.timeout <= 86400:
                raise _ProbeFailure("RUNTIME_TEST_TIMEOUT", "Generated test timeout must be between 1 and 86400 seconds.")
            output = self.output.resolve()
            if output == package.resolve() or package.resolve() in output.parents:
                raise _ProbeFailure("RUNTIME_OUTPUT", "Runtime evidence must stay outside the validated package.")
            directory = output / uuid4().hex
            plan_bytes = self.plan.read_bytes() if self.plan is not None else None
            substitutions = {
                "package": str(package.resolve()), "runtime_config": str(self.config.resolve()),
                "output": str(directory), "target_id": target.target_id,
                "package_sha256": inventory.package_hash, "target_sha256": target_hash,
            }
            if self.plan is not None and plan_bytes is not None:
                substitutions.update(plan=str(self.plan.resolve()), plan_sha256=hashlib.sha256(plan_bytes).hexdigest())
            template = self.arguments or (
                "--package", "{package}", "--config", "{runtime_config}", "--output", "{output}",
                "--approved-target", "{target_id}", "--approved-package-sha256", "{package_sha256}",
            )
            try:
                arguments = [argument.format_map(substitutions) for argument in template]
            except (KeyError, ValueError, AttributeError, IndexError):
                raise _ProbeFailure("RUNTIME_TEST_ARGUMENTS", "Generated test arguments contain an unknown or invalid placeholder.") from None
            for flag, allowed in (
                ("--allow-readonly-connect", self.allow_readonly_connect),
                ("--allow-deploy", self.allow_deploy),
                ("--allow-test-writes", self.allow_test_writes),
            ):
                if flag in arguments and not allowed:
                    raise _ProbeFailure("RUNTIME_APPROVAL", "Generated test arguments exceed configured runtime permissions.")
                if allowed and flag not in arguments:
                    arguments.append(flag)
            output.mkdir(parents=True, exist_ok=True)
            result.metadata.update(
                runtime_executed=True, test_file=str(test_file),
                test_sha256=hashlib.sha256(script).hexdigest(), package_hash=inventory.package_hash,
                target_id=target.target_id, target_sha256=target_hash,
                evidence_directory=str(directory),
            )
            completed = subprocess.run(
                [sys.executable, str(test_file), *arguments], cwd=PROJECT_ROOT,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=False,
                timeout=self.timeout, check=False,
            )
            result.metadata["returncode"] = completed.returncode
            if not inventory.matches_current() or test_file.read_bytes() != script:
                raise _ProbeFailure("RUNTIME_INPUT_CHANGED", "Package or generated test changed during execution.")
            if self.plan is not None and self.plan.read_bytes() != plan_bytes:
                raise _ProbeFailure("RUNTIME_INPUT_CHANGED", "Selected test plan changed during execution.")
            report = directory / "report.json"
            if not report.resolve().is_relative_to(directory.resolve()) or report.stat().st_size > 16 * 1024 * 1024:
                raise ValueError("Invalid report location or size")
            reported = json.loads(report.read_bytes())
            if not isinstance(reported, dict) or reported.get("package_hash") != inventory.package_hash or reported.get("target_sha256") != target_hash:
                raise ValueError("Report does not bind to this package and target")
            payload = reported
            reference = payload.get("failure_reference_code")
            if reference is not None:
                if not isinstance(reference, str) or re.fullmatch(_REFERENCE, reference) is None:
                    raise ValueError("Invalid application failure reference")
                result.metadata["failure_reference_code"] = reference
            status = ValidationStatus(payload["status"])
            blocked_reasons = payload.get("blocked_reasons", [])
            if not isinstance(blocked_reasons, list) or any(not isinstance(reason, str) or len(reason) > 1024 for reason in blocked_reasons):
                raise ValueError("Invalid prerequisite explanations")
            if status == ValidationStatus.BLOCKED:
                for reason in blocked_reasons:
                    result.findings.append(_finding("RUNTIME_TEST_PREREQUISITE", reason, FindingCategory.ENVIRONMENT))
            if status == ValidationStatus.ERROR:
                step = payload.get("execution_step", "generated_test")
                exception_type = payload.get("exception_type", "unclassified")
                if not isinstance(step, str) or not isinstance(exception_type, str) or len(step) > 128 or len(exception_type) > 128:
                    raise ValueError("Invalid execution diagnostic")
                result.findings.append(_finding("RUNTIME_TEST_EXECUTION", "Generated test failed at " + step
                                               + " (" + exception_type + "); inspect report.json and restoration evidence.", FindingCategory.EXECUTION))
            if completed.returncode not in (0, 1) or (completed.returncode != 0 and status == ValidationStatus.PASS):
                raise ValueError("Exit code and result are inconsistent")
            cases = payload.get("cases", [])
            if not isinstance(cases, list) or any(
                not isinstance(case, dict) or not isinstance(case.get("id"), str)
                or case.get("status") not in {"PASS", "FAIL", "BLOCKED", "ERROR", "SKIPPED"}
                or any(
                    case.get(key) is not None and (
                        not isinstance(case[key], str) or len(case[key]) > 8192
                    ) for key in ("criterion_id", "message")
                )
                or any(
                    case.get(key) is not None and not _valid_case_subrecord(case[key])
                    for key in ("evidence_error", "screenshot_error")
                )
                for case in cases
            ) or len({case["id"] for case in cases}) != len(cases):
                raise ValueError("Invalid business case results")
            required_case_ids = payload.get("required_case_ids")
            if required_case_ids is not None and (
                not isinstance(required_case_ids, list) or not required_case_ids or len(required_case_ids) > 512
                or any(not isinstance(item, str) or not 0 < len(item) <= 128 for item in required_case_ids)
                or len(set(required_case_ids)) != len(required_case_ids)
            ):
                raise ValueError("Invalid required case identifiers")
            checks = payload.get("checks", {})
            if not isinstance(checks, dict):
                raise ValueError("Invalid lifecycle checks")
            result.metadata.update(
                generated_report=str(report), restore=payload.get("restore"), checks=checks,
                full_acceptance=payload.get("full_acceptance") is True,
                cases=[{
                    key: case[key] for key in (
                        "id", "status", "criterion_id", "message", "evidence_error", "screenshot_error",
                    ) if key in case
                } for case in cases],
                **({"required_case_ids": required_case_ids} if required_case_ids is not None else {}),
            )
            mutated = payload.get("deployment_performed") is True or payload.get("business_writes_performed") is True or payload.get("business_writes_attempted") is True
            if payload.get("lock_retained") is True or payload.get("restore") not in {"PASS", "SKIPPED"} or (mutated and (
                payload.get("restore") != "PASS" or checks.get("baseline_restored") != "PASS"
            )):
                raise _ProbeFailure("RUNTIME_RESTORE", "Generated test did not verify restoration; inspect its recovery journal before another run.")
            if checks.get("connection_close") != "PASS" or checks.get("package_unchanged") != "PASS":
                raise _ProbeFailure("RUNTIME_TEST_LIFECYCLE", "Generated test did not verify connection closure and unchanged package.")
            if status == ValidationStatus.PASS and any(case["status"] == "ERROR" for case in cases):
                status = ValidationStatus.ERROR
            elif status == ValidationStatus.PASS and any(case["status"] == "FAIL" for case in cases):
                status = ValidationStatus.FAIL
            missing_required = (
                sorted(set(required_case_ids) - {case["id"] for case in cases if case["status"] == "PASS"})
                if required_case_ids is not None else []
            )
            if status == ValidationStatus.PASS and (
                payload.get("full_acceptance") is not True or not cases
                or any(case["status"] != "PASS" for case in cases)
                or missing_required
            ):
                status = ValidationStatus.BLOCKED
                message = "Successful deployment or partial tests are not full business acceptance."
                if missing_required:
                    shown = ", ".join(missing_required[:20])
                    message += f" Missing required case(s): {shown}" + (
                        f" (+{len(missing_required) - 20} more)" if len(missing_required) > 20 else "")
                result.findings.append(_finding("RUNTIME_COVERAGE", message))
            result.status = status
        except _ProbeFailure as error:
            if result.metadata["runtime_executed"]:
                result.status = ValidationStatus.ERROR
            result.findings.append(_finding(error.rule_id, str(error), FindingCategory.EXECUTION if result.metadata["runtime_executed"] else FindingCategory.CONFIGURATION))
        except subprocess.TimeoutExpired:
            result.status = ValidationStatus.ERROR
            assert directory is not None
            payload = self._recover_timeout(package, directory, inventory, script, config_raw, plan_bytes, target_hash)
            result.metadata.update(
                recovery_required=payload["recovery_required"], restore=payload["restore"],
                checks=payload["checks"], full_acceptance=False, automatic_recovery=payload["automatic_recovery"],
            )
            message = ("Generated test timed out; shared recovery verified restoration. Business acceptance remains interrupted."
                       if payload["restore"] == "PASS" else
                       "Generated test timed out; automatic recovery could not verify restoration. Reconcile its saved journal before rerunning.")
            result.findings.append(_finding("RUNTIME_TEST_TIMEOUT", message, FindingCategory.EXECUTION))
        except (OSError, ValueError, KeyError, TypeError, SyntaxError):
            result.status = ValidationStatus.ERROR if result.metadata["runtime_executed"] else ValidationStatus.BLOCKED
            result.findings.append(_finding("RUNTIME_TEST_RESULT", "Generated test, configuration or result is missing or invalid; raw process output is withheld.", FindingCategory.EXECUTION if result.metadata["runtime_executed"] else FindingCategory.CONFIGURATION))
        if directory is not None and result.metadata["runtime_executed"]:
            try:
                diagnostics = load_deployment_diagnostics(directory, payload.get("diagnostics"))
                add_deployment_diagnostics(result, diagnostics, restore_verified=payload.get("restore") == "PASS")
                result.metadata.update({
                    key: payload[key] for key in ("recovery_required", "lock_retained") if key in payload
                })
            except (OSError, ValueError, TypeError):
                result.status = ValidationStatus.ERROR
                result.findings.append(_finding(
                    "RUNTIME_DIAGNOSTICS", "Runtime diagnostics are unreadable or invalid; inspect saved evidence.",
                    FindingCategory.EXECUTION,
                ))
            update_validation_application_diagnostics(result, directory)
        result.metadata["full_acceptance"] = (
            result.status == ValidationStatus.PASS and result.metadata.get("full_acceptance") is True
        )
        result.duration_ms = (time.perf_counter() - started) * 1000
        if directory is not None and result.metadata["runtime_executed"]:
            try:
                directory.mkdir(parents=True, exist_ok=True)
                (directory / "validation-result.json").write_text(result.model_dump_json(indent=2), encoding="utf-8")
            except OSError:
                result.status = ValidationStatus.ERROR
                result.metadata["full_acceptance"] = False
                result.findings.append(_finding("RUNTIME_REPORT", "Runtime result could not be persisted.", FindingCategory.EXECUTION))
        return result