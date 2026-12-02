"""Orchestrate static integrity, schema, corporate, and runtime validation stages in order.

The chain enforces the quality-gate sequence: static checks must pass before schema
validation, schema checks before the corporate Validator, and all requested earlier
stages before runtime acceptance. It also distinguishes artifact failures from missing
environment or adapter configuration.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from oriana_codegen.config import effective_validation_config, resolve_project_path
from oriana_codegen.domain.models import (
    FindingCategory,
    SchemaConformanceMode,
    Severity,
    ValidationFinding,
    ValidationLayer,
    ValidationResult,
    ValidationRunContext,
    ValidationStatus,
)
from oriana_codegen.validators.stage3_corporate_validator.corporate_validator import CorporateValidator
from oriana_codegen.validators.stage4_runtime_acceptance.runtime_acceptance import RuntimeAcceptanceRunner
from oriana_codegen.validators.stage2_schema_conformance.schema_conformance import (
    SchemaConformanceValidator,
    schema_bundle_hash,
)
from oriana_codegen.validators.stage1_static_integrity.static_integrity import validate_package as validate_static_integrity
from oriana_codegen.validators.stage1_static_integrity.static_rules import validate_package as validate_static_rules
from oriana_codegen.validators.inventory import PackageInventory, build_inventory
from oriana_codegen.validators.gate_policy import stage_accepted, results_accepted


@dataclass(frozen=True)
class ValidationChainConfig:
    xsd_dir: Path | None = None
    baseline_dir: Path | None = None
    validator_exe: Path | None = None
    validator_config: Path | None = None
    dacpac_dir: Path | None = None
    validator_timeout_seconds: int = 120
    validator_output_file: Path | None = None
    validator_run_root: Path | None = None
    dacpac_required: bool = True
    build_manifest: Path | None = None
    run_runtime_acceptance: bool = False
    allowed_external_references: frozenset[str] = frozenset()
    schema_mode: SchemaConformanceMode = SchemaConformanceMode.PLATFORM_COMPATIBLE
    allow_sql_only: bool = False
    dacpac_enabled: bool = True


class ValidationChain:
    """Deterministic static -> schema -> corporate -> runtime orchestration."""

    def __init__(self, config: ValidationChainConfig,
                 runtime_runner: RuntimeAcceptanceRunner | None = None):
        self.config = config
        self.runtime_runner = runtime_runner

    def run(self, package_dir: str | Path) -> list[ValidationResult]:
        package = resolve_project_path(package_dir)
        inventory = build_inventory(package)
        context = ValidationRunContext(
            validation_profile="validation_chain",
            package_hash=inventory.package_hash,
            schema_bundle_hash=schema_bundle_hash(self.config.xsd_dir),
            effective_config=_effective_config(self.config),
        )
        results = [
            validate_static_integrity(
                package,
                allowed_external_references=self.config.allowed_external_references,
                inventory=inventory,
            ),
            validate_static_rules(package, inventory=inventory),
        ]
        if not all(result.passed for result in results):
            _append_skipped(results, ValidationLayer.SCHEMA_CONFORMANCE, "static gate failed")
            _append_skipped(results, ValidationLayer.CORPORATE_VALIDATOR, "static gate failed")
            if self.config.run_runtime_acceptance:
                _append_skipped(results, ValidationLayer.RUNTIME_ACCEPTANCE, "static gate failed")
            return _finalize(results, inventory, context)

        results.append(SchemaConformanceValidator(
            self.config.xsd_dir,
            self.config.baseline_dir,
            mode=self.config.schema_mode,
        ).validate_package(
                package, inventory=inventory))
        if not stage_accepted(results[-1], self.config.allow_sql_only):
            _append_skipped(results, ValidationLayer.CORPORATE_VALIDATOR, "schema gate failed")
            if self.config.run_runtime_acceptance:
                _append_skipped(results, ValidationLayer.RUNTIME_ACCEPTANCE, "schema gate failed")
            return _finalize(results, inventory, context)

        if self.config.validator_exe is None:
            results.append(_corporate_configuration_error(
                "Corporate Validator is not configured; validation did not run.",
            ))
            if self.config.run_runtime_acceptance:
                _append_skipped(results, ValidationLayer.RUNTIME_ACCEPTANCE, "corporate validator blocked")
            return _finalize(results, inventory, context)

        corporate_validator = CorporateValidator(
            self.config.validator_exe,
            self.config.validator_config,
            self.config.validator_timeout_seconds,
            self.config.validator_output_file,
            self.config.dacpac_dir,
            run_root=self.config.validator_run_root,
            dacpac_required=self.config.dacpac_required,
            dacpac_enabled=self.config.dacpac_enabled,
            build_manifest=self.config.build_manifest,
        )
        results.append(corporate_validator.validate_package(
            package, inventory=inventory, run_context=context))
        if not stage_accepted(results[-1]):
            if self.config.run_runtime_acceptance:
                _append_skipped(results, ValidationLayer.RUNTIME_ACCEPTANCE, "corporate gate failed")
            return _finalize(results, inventory, context)

        if self.config.run_runtime_acceptance:
            if self.runtime_runner is None:
                results.append(_configuration_error(
                    "RUNTIME_CONFIGURATION",
                    "runtime_acceptance was requested but no runner is configured."))
            else:
                results.append(self.runtime_runner(package))
        return _finalize(results, inventory, context)

    def passed(self, results: list[ValidationResult]) -> bool:
        return results_accepted(results, self.config.allow_sql_only, self.config.run_runtime_acceptance)


def _configuration_error(rule_id: str, message: str) -> ValidationResult:
    finding = ValidationFinding(
        layer=ValidationLayer.RUNTIME_ACCEPTANCE,
        rule_id=rule_id,
        severity="error",
        category=FindingCategory.CONFIGURATION,
        message=message,
        suggested_fix="Provide the required explicit validation configuration.",
    )
    return ValidationResult(layer=finding.layer, status=ValidationStatus.BLOCKED, findings=[finding])


def _corporate_configuration_error(message: str) -> ValidationResult:
    finding = ValidationFinding(
        layer=ValidationLayer.CORPORATE_VALIDATOR,
        rule_id="CORPORATE_VALIDATOR_CONFIGURATION",
        severity="error",
        category=FindingCategory.CONFIGURATION,
        message=message,
        suggested_fix="Set ORIANA_VALIDATOR_EXE or pass --validator-exe.",
    )
    return ValidationResult(layer=finding.layer, status=ValidationStatus.BLOCKED, findings=[finding])


def _effective_config(config: ValidationChainConfig) -> dict[str, object]:
    return effective_validation_config(
        xsd_dir=config.xsd_dir,
        baseline_dir=config.baseline_dir,
        schema_mode=config.schema_mode,
        allow_sql_only=config.allow_sql_only,
        validator_exe=config.validator_exe,
        validator_config=config.validator_config,
        dacpac_dir=config.dacpac_dir,
        validator_run_root=config.validator_run_root,
        dacpac_required=config.dacpac_required,
        dacpac_enabled=config.dacpac_enabled,
        build_manifest=config.build_manifest,
        validator_timeout_seconds=config.validator_timeout_seconds,
        run_runtime_acceptance=config.run_runtime_acceptance,
        allowed_external_references=config.allowed_external_references,
    )


def _append_skipped(
    results: list[ValidationResult],
    layer: ValidationLayer,
    reason: str,
) -> None:
    results.append(ValidationResult(
        layer=layer,
        status=ValidationStatus.SKIPPED,
        metadata={"reason": reason},
    ))


def _finalize(
    results: list[ValidationResult],
    inventory: PackageInventory,
    context: ValidationRunContext,
) -> list[ValidationResult]:
    if not inventory.matches_current() and results:
        last = results[-1]
        if not any(item.rule_id == "PACKAGE_CHANGED_DURING_VALIDATION" for item in last.findings):
            last.findings.append(ValidationFinding(
                layer=last.layer,
                rule_id="PACKAGE_CHANGED_DURING_VALIDATION",
                severity=Severity.ERROR,
                category=FindingCategory.INPUT,
                message="The package content changed while validation was running.",
                suggested_fix="Re-run all stages against the current package contents.",
            ))
        last.status = ValidationStatus.ERROR
    for result in results:
        result.run_context = context
    return results
