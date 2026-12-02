"""Specification-bound acceptance using the existing live smoke and form adapters."""

from __future__ import annotations

import hashlib
import time
from pathlib import Path
from typing import Literal
from uuid import uuid4

from pydantic import Field, model_validator

from oriana_codegen.config import PROJECT_ROOT
from oriana_codegen.domain.models import (
    ValidationFinding, FindingCategory, ValidationLayer, ValidationResult, ValidationStatus,
)
from oriana_codegen.validators.inventory import PackageInventory, build_inventory
from oriana_codegen.validators.stage4_runtime_acceptance.connection import (
    ReadOnlyRuntimeAdapter, _ProbeFailure, prepare_readonly_connection,
)
from oriana_codegen.validators.stage4_runtime_acceptance.deployment import RuntimeDeployment
from oriana_codegen.validators.stage4_runtime_acceptance.recovery import finalize_runtime
from oriana_codegen.validators.stage4_runtime_acceptance.diagnostics import (
    add_deployment_diagnostics, load_deployment_diagnostics,
)
from oriana_codegen.validators.stage4_runtime_acceptance.application_errors import (
    update_validation_application_diagnostics,
)
from oriana_codegen.validators.stage4_runtime_acceptance.forms import (
    ControlledFormPlan, run_controlled_forms,
)
from oriana_codegen.validators.stage4_runtime_acceptance.preflight import (
    PreparedRuntimeEnvironment, Sha256, SpecificationReference, _finding, _local_path, _read_model,
)
from oriana_codegen.validators.stage4_runtime_acceptance.smoke import (
    NonBlank, ReadOnlySmokePlan, _PlanModel, run_readonly_smoke,
)


class HashedFile(_PlanModel):
    file: NonBlank
    sha256: Sha256


class SqlDeployment(_PlanModel):
    forward: HashedFile
    rollback: HashedFile


class AcceptancePlan(_PlanModel):
    format_version: Literal["1"]
    target_id: NonBlank
    target_sha256: Sha256
    package_hash: Sha256
    specification: SpecificationReference
    required_criteria: list[NonBlank] = Field(min_length=1, max_length=64)
    isolated_target: Literal[True]
    deploy: bool = False
    sql: list[SqlDeployment] = Field(default_factory=list, max_length=32)
    smoke: list[HashedFile] = Field(default_factory=list, max_length=32)
    forms: HashedFile | None = None

    @model_validator(mode="after")
    def check_scope(self) -> AcceptancePlan:
        if len(set(self.required_criteria)) != len(self.required_criteria):
            raise ValueError("Required criterion ids must be unique.")
        if not self.smoke and self.forms is None:
            raise ValueError("At least one executable acceptance plan is required.")
        if self.sql and not self.deploy:
            raise ValueError("SQL deployment requires explicit deployment mode.")
        return self


def _verified(reference: HashedFile | SpecificationReference, base: Path) -> Path:
    path = _local_path(reference.file, base)
    if hashlib.sha256(path.read_bytes()).hexdigest() != reference.sha256:
        raise _ProbeFailure("RUNTIME_INPUT_HASH", "An acceptance input does not match its approved hash.")
    return path


class SpecificationRuntimeRunner:
    """A full-chain runner; construction never connects or changes the target."""

    def __init__(
        self, config: Path, plan: Path, output: Path, *,
        approved_target: str | None = None, approved_plan_sha256: str | None = None,
        allow_deploy: bool = False, allow_test_writes: bool = False,
        allow_readonly_connect: bool = False,
    ):
        self.config = config
        self.plan = plan
        self.output = output
        self.approved_target = approved_target
        self.approved_plan_sha256 = approved_plan_sha256
        self.allow_deploy = allow_deploy
        self.allow_test_writes = allow_test_writes
        self.allow_readonly_connect = allow_readonly_connect

    def __call__(self, package_dir: Path) -> ValidationResult:
        started = time.perf_counter()
        result = ValidationResult(
            layer=ValidationLayer.RUNTIME_ACCEPTANCE, status=ValidationStatus.BLOCKED,
            metadata={"scope": "specification_acceptance_v1", "runtime_executed": False,
                      "cases": [], "restore": "SKIPPED", "close": "SKIPPED"},
        )
        directory = None
        try:
            output = _local_path(self.output, PROJECT_ROOT)
            if output == package_dir.resolve() or package_dir.resolve() in output.parents:
                raise _ProbeFailure("RUNTIME_OUTPUT", "Runtime evidence must be stored outside the validated package.")
            directory = output / uuid4().hex
            directory.mkdir(parents=True, exist_ok=False)
            result.metadata["report_file"] = str(directory / "runtime-report.json")
            self._run(package_dir, directory, result)
        except _ProbeFailure as exc:
            result.findings.append(_finding(exc.rule_id, str(exc), FindingCategory.CONFIGURATION))
        except (OSError, ValueError):
            result.status = ValidationStatus.ERROR
            result.findings.append(_finding(
                "RUNTIME_LOCAL_IO", "Runtime inputs or evidence could not be read or persisted.",
                FindingCategory.EXECUTION,
            ))
        except (ImportError, EOFError):
            result.status = ValidationStatus.ERROR
            result.findings.append(_finding(
                "RUNTIME_DEPENDENCY", "Runtime dependency could not be loaded.",
                FindingCategory.ENVIRONMENT,
            ))
        if directory is not None:
            try:
                add_deployment_diagnostics(
                    result, load_deployment_diagnostics(directory),
                    restore_verified=result.metadata.get("restore") == "PASS",
                )
            except (OSError, ValueError, TypeError):
                result.status = ValidationStatus.ERROR
                result.findings.append(_finding(
                    "RUNTIME_DIAGNOSTICS", "Deployment diagnostics are unreadable or invalid; inspect recovery evidence.",
                    FindingCategory.EXECUTION,
                ))
        result.duration_ms = (time.perf_counter() - started) * 1000
        filename = result.metadata.get("report_file")
        if filename is not None:
            try:
                Path(filename).write_text(result.model_dump_json(indent=2), encoding="utf-8")
            except OSError:
                result.status = ValidationStatus.ERROR
                result.findings.append(_finding(
                    "RUNTIME_REPORT", "Runtime report could not be persisted.", FindingCategory.EXECUTION,
                ))
        return result

    def _run(self, package: Path, directory: Path, result: ValidationResult) -> None:
        plan_path = _local_path(self.plan, PROJECT_ROOT)
        plan, raw = _read_model(plan_path, AcceptancePlan, "RUNTIME_ACCEPTANCE_PLAN", result.findings)
        if plan is None or raw is None:
            return
        digest = hashlib.sha256(raw).hexdigest()
        inventory = build_inventory(package)
        result.metadata.update(package_hash=inventory.package_hash, plan_hash=digest, target_id=plan.target_id)
        if self.approved_target != plan.target_id or self.approved_plan_sha256 != digest:
            raise _ProbeFailure("RUNTIME_APPROVAL", "Explicit target and exact acceptance-plan hash approval are required.")
        if inventory.package_hash != plan.package_hash or not inventory.xml_artifacts:
            raise _ProbeFailure("RUNTIME_PACKAGE", "Acceptance requires the exact approved, non-empty XML package.")
        if not self.allow_readonly_connect:
            raise _ProbeFailure("RUNTIME_APPROVAL", "Runtime connection and browser login must be explicitly permitted.")
        if plan.deploy and not self.allow_deploy:
            raise _ProbeFailure("RUNTIME_DEPLOY_APPROVAL", "Deployment requires explicit --allow-runtime-deploy.")
        if plan.forms is not None and not self.allow_test_writes:
            raise _ProbeFailure("RUNTIME_FORM_APPROVAL", "Form acceptance requires explicit --allow-test-writes.")
        _verified(plan.specification, plan_path.parent)
        smoke_paths: list[Path] = []
        forms_path: Path | None = None
        criteria: set[str] = set()
        case_ids: set[str] = set()
        references: list[tuple[HashedFile, type[ReadOnlySmokePlan] | type[ControlledFormPlan]]] = [
            (reference, ReadOnlySmokePlan) for reference in plan.smoke
        ]
        if plan.forms is not None:
            references.append((plan.forms, ControlledFormPlan))
        for index, (reference, model) in enumerate(references):
            path = _verified(reference, plan_path.parent)
            child, _ = _read_model(path, model, "RUNTIME_ACCEPTANCE_BINDING", result.findings)
            if child is None:
                return
            if child.target_id != plan.target_id or child.specification != plan.specification:
                raise _ProbeFailure("RUNTIME_ACCEPTANCE_BINDING", "All tests must bind to the same target and specification.")
            _verified(child.specification, path.parent)
            cases = child.cases if isinstance(child, ControlledFormPlan) else [child]
            for case in cases:
                if case.id in case_ids:
                    raise _ProbeFailure("RUNTIME_CASE_DUPLICATE", "Acceptance case ids must be unique.")
                case_ids.add(case.id)
                criteria.add(case.criterion_id)
            # Freeze child plans and specification bytes without rewriting approved content.
            child_dir = directory / f"input-{index}"
            child_dir.mkdir()
            local = child_dir / "plan.json"
            local.write_bytes(path.read_bytes())
            specification_path = Path(child.specification.file)
            if specification_path.is_absolute() or ".." in specification_path.parts:
                raise _ProbeFailure("RUNTIME_SPECIFICATION_PATH", "Child specification paths must stay inside their plan folder.")
            destination = child_dir / specification_path
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination == local:
                raise _ProbeFailure("RUNTIME_SPECIFICATION_PATH", "Specification cannot overwrite its test plan.")
            destination.write_bytes(_verified(child.specification, path.parent).read_bytes())
            if isinstance(child, ControlledFormPlan):
                forms_path = local
            else:
                smoke_paths.append(local)
        if criteria != set(plan.required_criteria):
            raise _ProbeFailure("RUNTIME_COVERAGE", "Every required criterion must have an executable test; unknown criteria are blocked.")
        sql: list[tuple[bytes, bytes]] = []
        forward_paths: list[Path] = []
        for item in plan.sql:
            forward = _verified(item.forward, plan_path.parent)
            rollback = _verified(item.rollback, plan_path.parent)
            forward_paths.append(forward)
            sql.append((forward.read_bytes(), rollback.read_bytes()))
        if plan.deploy and (
            set(forward_paths) != {item.path.resolve() for item in inventory.sql_artifacts}
            or len(set(forward_paths)) != len(forward_paths)
        ):
            raise _ProbeFailure("RUNTIME_SQL_COVERAGE", "Deployment must explicitly cover every package SQL file exactly once.")
        expected_sql = {item.path.resolve(): item.content for item in inventory.sql_artifacts}
        if any(content != expected_sql.get(path) for path, (content, _) in zip(forward_paths, sql, strict=True)):
            raise _ProbeFailure("RUNTIME_SQL_CHANGED", "SQL deployment bytes differ from the validated package.")
        environment, known_hosts, findings = prepare_readonly_connection(self.config)
        result.findings.extend(findings)
        if findings or environment is None or known_hosts is None:
            return
        target_hash = hashlib.sha256(environment.config.target.model_dump_json().encode("utf-8")).hexdigest()
        if environment.config.target.target_id != plan.target_id or target_hash != plan.target_sha256:
            raise _ProbeFailure("RUNTIME_TARGET", "Configured runtime target differs from the approved fingerprint.")
        (directory / "acceptance-plan.json").write_bytes(raw)
        result.metadata["required_criteria"] = plan.required_criteria
        frozen = environment.config.model_copy(deep=True)
        frozen.browser_executable = str(_local_path(frozen.browser_executable, environment.directory))
        frozen.known_hosts_file = str(known_hosts)
        if frozen.credentials.file is not None:
            frozen.credentials.file = str(_local_path(frozen.credentials.file, environment.directory))
        frozen_config = directory / "runtime-config.json"
        frozen_config.write_text(frozen.model_dump_json(indent=2), encoding="utf-8")
        self._execute(environment, known_hosts, inventory, directory, sql, plan, frozen_config,
                      smoke_paths, forms_path, result)

    def _execute(
        self, environment: PreparedRuntimeEnvironment, known_hosts: Path,
        inventory: PackageInventory, directory: Path, sql: list[tuple[bytes, bytes]],
        plan: AcceptancePlan, config: Path, smoke_paths: list[Path], forms_path: Path | None,
        result: ValidationResult,
    ) -> None:
        from paramiko import SSHException

        adapter = ReadOnlyRuntimeAdapter(environment, known_hosts)
        deployment = RuntimeDeployment(adapter, inventory, directory, sql, deploy=plan.deploy)
        errors = (_ProbeFailure, SSHException, OSError, EOFError, UnicodeError)
        result.status = ValidationStatus.ERROR
        try:
            adapter.connect_ssh()
            result.metadata["runtime_executed"] = True
            deployment.begin()
            result.metadata["deployment_performed"] = plan.deploy
            outcomes: list[ValidationStatus] = []
            for path in smoke_paths:
                partial = run_readonly_smoke(config, path, allow_readonly_connect=True)
                outcomes.append(ValidationStatus.PASS if partial.status == "SMOKE_PASS" else ValidationStatus(partial.status))
                result.metadata["cases"].append(partial.model_dump(mode="json"))
                result.findings.extend(partial.findings)
                if partial.connection:
                    result.findings.extend(partial.connection.findings)
            if forms_path is not None and all(status == ValidationStatus.PASS for status in outcomes):
                if not inventory.matches_current():
                    raise _ProbeFailure("RUNTIME_PACKAGE_CHANGED", "Package changed before form writes.")
                forms = run_controlled_forms(
                    config, forms_path, directory / "forms-journal.json",
                    allow_test_writes=True, approved_target=plan.target_id,
                )
                if any(
                    case.cleanup == "ERROR" or (case.save_attempted and case.ui_outcome is None)
                    for case in forms.cases
                ):
                    deployment.recovery_required = True
                    deployment.journal()
                outcomes.append(ValidationStatus.PASS if forms.status == "FORM_PASS" else ValidationStatus(forms.status))
                result.metadata["cases"].append(forms.model_dump(mode="json"))
                result.findings.extend(forms.findings)
                if forms.connection:
                    result.findings.extend(forms.connection.findings)
            elif forms_path is not None:
                outcomes.append(ValidationStatus.BLOCKED)
                result.findings.append(_finding("RUNTIME_FORMS_SKIPPED", "Form tests did not start because smoke acceptance failed."))
            if not inventory.matches_current():
                raise _ProbeFailure("RUNTIME_PACKAGE_CHANGED", "Package changed during runtime acceptance.")
            result.status = next(
                status for status in (ValidationStatus.ERROR, ValidationStatus.FAIL,
                                      ValidationStatus.BLOCKED, ValidationStatus.PASS)
                if status in outcomes
            )
        except errors as exc:
            result.status = ValidationStatus.ERROR
            result.findings.append(_finding(
                exc.rule_id if isinstance(exc, _ProbeFailure) else "RUNTIME_EXECUTION",
                str(exc) if isinstance(exc, _ProbeFailure) else "Runtime execution failed; raw remote details are withheld.",
                FindingCategory.EXECUTION,
            ))
        finally:
            lifecycle = {"status": result.status.value, "cases": [], "checks": {}}
            try:
                finalize_runtime(adapter, deployment, inventory, lifecycle, directory)
            finally:
                result.status = ValidationStatus(lifecycle["status"])
                result.metadata.update({key: value for key, value in lifecycle.items()
                                        if key not in {"status", "cases", "full_acceptance", "connection_findings"}})
                if lifecycle.get("restore") == "MANUAL_REQUIRED":
                    result.metadata["restore"] = "ERROR"
                result.metadata["deployment_close"] = lifecycle["checks"].get("deployment_close", "ERROR")
                result.metadata["close"] = lifecycle["checks"].get("connection_close", "ERROR")
                result.findings.extend(ValidationFinding.model_validate(item) for item in lifecycle.get("connection_findings", []))
            if result.metadata["restore"] == "ERROR":
                result.findings.append(_finding(
                    "RUNTIME_RESTORE", "Restoration failed; keep the target isolated and recover using the deployment journal.",
                    FindingCategory.EXECUTION,
                ))
            if type(deployment.restore_attempts) is int:
                result.metadata["restore_attempts"] = deployment.restore_attempts
            if result.metadata["deployment_close"] == "ERROR":
                result.findings.append(_finding("RUNTIME_DEPLOY_CLOSE", "Deployment transport could not be closed.", FindingCategory.EXECUTION))
            update_validation_application_diagnostics(result, directory)
