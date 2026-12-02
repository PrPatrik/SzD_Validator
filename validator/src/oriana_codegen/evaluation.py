"""Run the first three validation stages independently and persist their results.

The normal ValidationChain is fail-fast. This evaluation mode runs Static integrity,
Schema conformance, and Corporate Validator independently so their findings can be
compared on the same package.
"""

from __future__ import annotations

import json
from pathlib import Path

from oriana_codegen.config import ValidationSettings, effective_validation_config, resolve_project_path
from oriana_codegen.domain.models import (
    FindingCategory,
    ValidationFinding,
    ValidationLayer,
    ValidationResult,
    ValidationRunContext,
    ValidationStatus,
)
from oriana_codegen.validators.stage3_corporate_validator.corporate_validator import CorporateValidator
from oriana_codegen.validators.stage2_schema_conformance.schema_conformance import (
    SchemaConformanceValidator,
    schema_bundle_hash,
)
from oriana_codegen.validators.stage1_static_integrity.static_integrity import validate_package as validate_static_integrity
from oriana_codegen.validators.stage1_static_integrity.static_rules import validate_package as validate_static_rules
from oriana_codegen.validators.inventory import build_inventory
from oriana_codegen.validators.gate_policy import stage_accepted, results_accepted


def run_first_three_stages(
    package_dir: str | Path,
    settings: ValidationSettings,
) -> list[ValidationResult]:
    """Run Stage 1, Stage 2, and Stage 3 independently."""
    package = resolve_project_path(package_dir)
    inventory = build_inventory(package)
    context = ValidationRunContext(
        validation_profile="first_three_stages",
        package_hash=inventory.package_hash,
        schema_bundle_hash=schema_bundle_hash(settings.xsd_dir),
        effective_config=effective_validation_config(
            xsd_dir=settings.xsd_dir,
            baseline_dir=settings.baseline_dir,
            schema_mode=settings.schema_mode,
            allow_sql_only=settings.allow_sql_only,
            validator_exe=settings.validator_exe,
            validator_config=settings.validator_config,
            dacpac_dir=settings.dacpac_dir,
            validator_run_root=settings.validator_run_root,
            dacpac_required=settings.dacpac_required,
            dacpac_enabled=settings.dacpac_enabled,
            build_manifest=settings.build_manifest,
            validator_timeout_seconds=settings.validator_timeout,
            run_runtime_acceptance=settings.run_runtime_acceptance,
            allowed_external_references=settings.allowed_external_references,
        ),
    )
    results = [
        validate_static_integrity(
            package,
            allowed_external_references=settings.allowed_external_references,
            inventory=inventory,
        ),
        validate_static_rules(package, inventory=inventory),
        SchemaConformanceValidator(
            settings.xsd_dir,
            settings.baseline_dir,
            mode=settings.schema_mode,
        ).validate_package(package, inventory=inventory),
    ]
    if settings.validator_exe:
        results.append(CorporateValidator(
            settings.validator_exe,
            settings.validator_config,
            settings.validator_timeout,
            settings.validator_output_file,
            settings.dacpac_dir,
            run_root=settings.validator_run_root,
            dacpac_required=settings.dacpac_required,
            dacpac_enabled=settings.dacpac_enabled,
            build_manifest=settings.build_manifest,
        ).validate_package(package, inventory=inventory, run_context=context))
    else:
        results.append(ValidationResult(
            layer=ValidationLayer.CORPORATE_VALIDATOR,
            status=ValidationStatus.BLOCKED,
            findings=[ValidationFinding(
                layer=ValidationLayer.CORPORATE_VALIDATOR,
                rule_id="CORPORATE_VALIDATOR_CONFIGURATION",
                severity="error",
                category=FindingCategory.CONFIGURATION,
                message="Validator.exe is not configured.",
                suggested_fix="Set ORIANA_VALIDATOR_EXE in .env.",
            )],
        ))
    for result in results:
        result.run_context = context
    return results


def persist_evaluation(output_dir: str | Path, results: list[ValidationResult]) -> dict:
    """Write Stage 1, Stage 2, Stage 3, and combined JSON reports."""
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    by_layer: dict[ValidationLayer, list[ValidationResult]] = {}
    for result in results:
        by_layer.setdefault(result.layer, []).append(result)
    groups = {
        "stage1_static_integrity": by_layer.get(ValidationLayer.STATIC_INTEGRITY, []),
        "stage2_schema_conformance": by_layer.get(ValidationLayer.SCHEMA_CONFORMANCE, []),
        "stage3_corporate_validator": by_layer.get(ValidationLayer.CORPORATE_VALIDATOR, []),
    }
    allow_sql_only = bool(
        results and results[0].run_context
        and results[0].run_context.effective_config.get("allow_sql_only")
    )
    for name, stage_results in groups.items():
        (directory / f"{name}.json").write_text(
            json.dumps({
                "passed": bool(stage_results) and all(
                    stage_accepted(result, allow_sql_only) for result in stage_results),
                "package_hash": (stage_results[0].run_context.package_hash
                                 if stage_results and stage_results[0].run_context else None),
                "results": [result.model_dump(mode="json") for result in stage_results],
            }, ensure_ascii=True, indent=2),
            encoding="utf-8",
        )
    payload = {
        "passed": results_accepted(results, allow_sql_only),
        "package_hash": (results[0].run_context.package_hash
                 if results and results[0].run_context else None),
        "run_context": (results[0].run_context.model_dump(mode="json")
                if results and results[0].run_context else None),
        "results": [result.model_dump(mode="json") for result in results],
    }
    (directory / "first_three_stages.json").write_text(
        json.dumps(payload, ensure_ascii=True, indent=2),
        encoding="utf-8",
    )
    return payload
