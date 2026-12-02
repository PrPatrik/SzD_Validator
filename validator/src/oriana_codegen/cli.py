"""Command-line entry point for running individual validation stages or the full chain.

The CLI converts command-line options into validator configuration, invokes either
one stage or the ordered validation chain, and prints a human-readable or JSON report.
It is the main executable interface for the current validation prototype.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from dataclasses import replace
from pathlib import Path

from oriana_codegen.config import load_settings
from oriana_codegen.config import resolve_project_path, validator_config_hash
from oriana_codegen.domain.models import (
    FindingCategory,
    SchemaConformanceMode,
    ValidationFinding,
    ValidationLayer,
    ValidationResult,
    ValidationRunContext,
    ValidationStatus,
)
from oriana_codegen.evaluation import persist_evaluation, run_first_three_stages
from oriana_codegen.reporting import allocate_run_paths, render_markdown_report
from oriana_codegen.validators.inventory import build_inventory
from oriana_codegen.validators.stage3_corporate_validator.corporate_validator import CorporateValidator
from oriana_codegen.validators.stage2_schema_conformance.schema_conformance import (
    SchemaConformanceValidator,
    schema_bundle_hash,
)
from oriana_codegen.validators.stage1_static_integrity.static_integrity import validate_stage as validate_static_integrity
from oriana_codegen.validators.validation_chain import ValidationChain, ValidationChainConfig
from oriana_codegen.validators.stage4_runtime_acceptance.preflight import run_local_preflight
from oriana_codegen.validators.stage4_runtime_acceptance.connection import run_readonly_connection
from oriana_codegen.validators.stage4_runtime_acceptance.smoke import run_readonly_smoke
from oriana_codegen.validators.stage4_runtime_acceptance.forms import run_controlled_forms
from oriana_codegen.validators.stage4_runtime_acceptance.runner import SpecificationRuntimeRunner
from oriana_codegen.validators.stage4_runtime_acceptance.generated import GeneratedRuntimeRunner


def _write_report(args: argparse.Namespace, results: list[ValidationResult]) -> None:
    if args.report_file is None:
        return
    text = render_markdown_report(args.package, results)
    if args.run_directory is not None:
        text += f"\n## Run evidence\n\n- Directory: `{args.run_directory}`\n- Runtime files: `{args.runtime_output}`\n"
        (args.run_directory / "validation-results.json").write_text(
            json.dumps([result.model_dump(mode="json") for result in results], ensure_ascii=True, indent=2),
            encoding="utf-8",
        )
    args.report_file.write_text(text, encoding="utf-8")
    if not args.as_json:
        print(f"Report: {args.report_file}")
        if args.run_directory is not None:
            print(f"Run evidence: {args.run_directory}")


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments and arguments[0] == "run":
        arguments = ["validate", "--stage", "full_chain", "--run-runtime-acceptance", *arguments[1:]]
    if arguments and arguments[0] == "runtime-preflight":
        return _runtime_preflight(arguments[1:])
    if arguments and arguments[0] == "runtime-connect":
        return _runtime_connect(arguments[1:])
    if arguments and arguments[0] == "runtime-smoke":
        return _runtime_smoke(arguments[1:])
    if arguments and arguments[0] == "runtime-forms":
        return _runtime_forms(arguments[1:])
    if arguments and arguments[0] == "runtime-recover":
        from oriana_codegen.validators.stage4_runtime_acceptance.recovery import recovery_main
        return recovery_main(arguments[1:])
    settings = load_settings()
    parser = argparse.ArgumentParser(prog="oriana-codegen")
    subparsers = parser.add_subparsers(dest="command", required=True)
    # "run" and the runtime-* commands are already intercepted and dispatched to their
    # own dedicated argument parsers above, before this point is ever reached. They are
    # still registered here, with no arguments of their own, purely so top-level
    # `--help` continues to list every available command; they never parse real argv.
    subparsers.add_parser("run", help="Run all four stages using project .env settings and generated tests")
    subparsers.add_parser(
        "runtime-preflight", help="Check local runtime preparation without connecting or deploying",
    )
    subparsers.add_parser("runtime-connect", help="Check read-only SSH, SQL and application login")
    subparsers.add_parser("runtime-smoke", help="Check one explicit screen and exact-key record without writes")
    subparsers.add_parser("runtime-forms", help="Run explicitly approved isolated single-table form trials")
    subparsers.add_parser("runtime-recover", help="Restore an approved owned shared runtime session")
    validate = subparsers.add_parser("validate", help="Run deterministic validation")
    validate.add_argument("package", type=resolve_project_path, nargs="?", default=settings.package_dir)
    validate.add_argument(
        "--stage",
        choices=("static_integrity", "schema_conformance", "corporate_validator",
             "runtime_acceptance", "evaluation", "full_chain"),
        default="static_integrity",
    )
    validate.add_argument(
        "--schema-mode",
        choices=tuple(mode.value for mode in SchemaConformanceMode),
        default=settings.schema_mode.value,
        help="Schema policy: platform-compatible by default, or strict.",
    )
    validate.add_argument(
        "--allow-sql-only",
        action="store_true",
        default=settings.allow_sql_only,
        help="Allow the full chain to continue when Stage 2 is skipped for a SQL-only package.",
    )
    validate.add_argument(
        "--xsd-dir",
        type=resolve_project_path,
        default=settings.xsd_dir,
        help=f"Oriana XSD directory (default: {settings.xsd_dir})",
    )
    validate.add_argument(
        "--baseline-dir",
        type=resolve_project_path,
        default=settings.baseline_dir,
        help=f"Known-good Oriana baseline directory (default: {settings.baseline_dir})",
    )
    validate.add_argument("--validator-exe", type=resolve_project_path, default=settings.validator_exe)
    validate.add_argument("--validator-config", type=resolve_project_path, default=settings.validator_config)
    validate.add_argument("--dacpac", type=resolve_project_path, default=settings.dacpac_dir)
    validate.add_argument(
        "--build-manifest", type=resolve_project_path, default=settings.build_manifest,
        help="SQL generator's successful build manifest; required by the complete Stage 3 profile.",
    )
    validate.add_argument("--validator-timeout", type=int, default=settings.validator_timeout)
    validate.add_argument(
        "--validator-log-root",
        type=resolve_project_path,
        default=settings.validator_run_root,
        help="Root directory for unique per-run corporate logs.",
    )
    dacpac_policy = validate.add_mutually_exclusive_group()
    dacpac_policy.add_argument(
        "--require-dacpac",
        action="store_true",
        dest="require_dacpac",
        help="Block Stage 3 unless a usable DACPAC is available.",
    )
    dacpac_policy.add_argument(
        "--allow-missing-dacpac",
        action="store_false",
        dest="require_dacpac",
        help="Explicit diagnostic profile: allow missing DACPAC/build evidence and report limited coverage.",
    )
    validate.set_defaults(require_dacpac=settings.dacpac_required)
    dacpac_switch = validate.add_mutually_exclusive_group()
    dacpac_switch.add_argument(
        "--enable-dacpac", action="store_true", dest="dacpac_enabled",
        help="Enable DACPAC checks and pass the DACPAC directory to the Validator.",
    )
    dacpac_switch.add_argument(
        "--disable-dacpac", action="store_false", dest="dacpac_enabled",
        help="Ignore DACPAC and build evidence inputs; report limited coverage.",
    )
    validate.set_defaults(dacpac_enabled=settings.dacpac_enabled)
    validate.add_argument(
        "--run-runtime-acceptance",
        action="store_true",
        default=settings.run_runtime_acceptance,
    )
    validate.add_argument(
        "--allowed-external-reference",
        action="append",
        default=sorted(settings.allowed_external_references),
        help="Allow a known external artifact reference; may be repeated.",
    )
    validate.add_argument("--json", action="store_true", dest="as_json")
    validate.add_argument("--runtime-config", type=resolve_project_path)
    validate.add_argument("--runtime-test-file", type=resolve_project_path)
    validate.add_argument("--runtime-plan", type=resolve_project_path)
    validate.add_argument("--runtime-output", type=resolve_project_path)
    validate.add_argument("--approved-target")
    validate.add_argument("--approved-plan-sha256")
    validate.add_argument("--allow-readonly-connect", action="store_true")
    validate.add_argument("--allow-test-writes", action="store_true")
    validate.add_argument("--allow-runtime-deploy", action="store_true")
    validate.add_argument(
        "--report-file",
        type=resolve_project_path,
        default=settings.report_file,
        help="Report directory is taken from this path; each run gets a package-YYYYMMDD-HHMM.md filename.",
    )
    args = parser.parse_args(arguments)
    runtime_options = (
        args.runtime_config, args.runtime_plan, args.runtime_output,
        args.approved_target, args.approved_plan_sha256, args.allow_readonly_connect,
        args.allow_test_writes, args.allow_runtime_deploy, args.runtime_test_file,
    )
    runtime_requested = (
        args.stage == "runtime_acceptance"
        or (args.stage == "full_chain" and args.run_runtime_acceptance)
    )
    if any(runtime_options) and not runtime_requested:
        parser.error("Runtime options require --stage runtime_acceptance or --stage full_chain --run-runtime-acceptance.")
    explicit_plan = args.runtime_plan
    if runtime_requested:
        args.runtime_config = args.runtime_config or settings.runtime_config
        args.runtime_plan = args.runtime_plan or settings.runtime_plan
        args.runtime_output = args.runtime_output or settings.runtime_output
        args.runtime_test_file = args.runtime_test_file or (settings.runtime_test_file if explicit_plan is None else None)
        args.approved_target = args.approved_target or settings.runtime_approved_target
        args.allow_readonly_connect = args.allow_readonly_connect or settings.runtime_allow_connect
        args.allow_runtime_deploy = args.allow_runtime_deploy or settings.runtime_allow_deploy
        args.allow_test_writes = args.allow_test_writes or settings.runtime_allow_test_writes
    runtime_configured = all((
        args.runtime_config, args.runtime_output, args.runtime_test_file or args.runtime_plan,
    ))
    if (any(runtime_options) or args.stage == "runtime_acceptance") and not runtime_configured:
        parser.error("Stage 4 requires runtime config/output and a selected test file or acceptance plan, on the CLI or in .env.")

    if args.command == "validate":
        if args.package is None:
            parser.error("package is required, or set ORIANA_PACKAGE_DIR in .env")
        args.run_directory = None
        if args.report_file is not None:
            data_root = args.runtime_output or settings.runtime_output or resolve_project_path("run_data")
            if data_root.name == "runtime":
                data_root = data_root.parent
            try:
                args.report_file, args.run_directory = allocate_run_paths(
                    args.package, args.report_file.parent, data_root,
                )
            except (OSError, ValueError) as exc:
                parser.error(f"Cannot allocate run output: {exc}")
            args.runtime_output = args.run_directory / "runtime"
            args.validator_log_root = args.run_directory / "corporate"
        runtime_runner = None
        if runtime_requested and runtime_configured and args.runtime_test_file:
            runtime_runner = GeneratedRuntimeRunner(
                args.runtime_config, args.runtime_test_file, args.runtime_output,
                arguments=settings.runtime_test_args, plan=args.runtime_plan,
                approved_target=args.approved_target, allow_readonly_connect=args.allow_readonly_connect,
                allow_deploy=args.allow_runtime_deploy, allow_test_writes=args.allow_test_writes,
                timeout=settings.runtime_test_timeout,
            )
        elif runtime_requested and runtime_configured:
            if explicit_plan is None and args.approved_plan_sha256 is None:
                try:
                    args.approved_plan_sha256 = hashlib.sha256(args.runtime_plan.read_bytes()).hexdigest()
                except OSError:
                    pass
            runtime_runner = SpecificationRuntimeRunner(
                args.runtime_config, args.runtime_plan, args.runtime_output,
                approved_target=args.approved_target,
                approved_plan_sha256=args.approved_plan_sha256,
                allow_readonly_connect=args.allow_readonly_connect,
                allow_deploy=args.allow_runtime_deploy,
                allow_test_writes=args.allow_test_writes,
            )
        if args.stage == "evaluation":
            effective_settings = replace(
                settings,
                xsd_dir=args.xsd_dir,
                baseline_dir=args.baseline_dir,
                allowed_external_references=frozenset(args.allowed_external_reference),
                schema_mode=SchemaConformanceMode(args.schema_mode),
                allow_sql_only=args.allow_sql_only,
                validator_exe=args.validator_exe,
                validator_config=args.validator_config,
                dacpac_dir=args.dacpac,
                validator_timeout=args.validator_timeout,
                validator_run_root=args.validator_log_root,
                dacpac_required=args.require_dacpac,
                dacpac_enabled=args.dacpac_enabled,
                build_manifest=args.build_manifest,
            )
            results = run_first_three_stages(args.package, effective_settings)
            output_dir = args.run_directory or Path("reports")
            payload = persist_evaluation(output_dir, results)
            _write_report(args, results)
            if args.as_json:
                print(json.dumps(payload, ensure_ascii=True, indent=2))
            else:
                for result in results:
                    print(f"{result.layer.value}: {result.status.value}")
            return 0 if payload["passed"] else 1
        if args.stage == "full_chain":
            validation_chain = ValidationChain(ValidationChainConfig(
                xsd_dir=args.xsd_dir,
                baseline_dir=args.baseline_dir,
                validator_exe=args.validator_exe,
                validator_config=args.validator_config,
                dacpac_dir=args.dacpac,
                validator_timeout_seconds=args.validator_timeout,
                validator_output_file=settings.validator_output_file,
                validator_run_root=args.validator_log_root,
                dacpac_required=args.require_dacpac,
                dacpac_enabled=args.dacpac_enabled,
                build_manifest=args.build_manifest,
                run_runtime_acceptance=args.run_runtime_acceptance,
                allowed_external_references=frozenset(args.allowed_external_reference),
                schema_mode=SchemaConformanceMode(args.schema_mode),
                allow_sql_only=args.allow_sql_only,
            ), runtime_runner=runtime_runner)
            results = validation_chain.run(args.package)
            passed = validation_chain.passed(results)
            report_results = results
            if args.report_file and not any(
                item.layer.value == "schema_conformance" for item in report_results
            ):
                report_results = [
                    *report_results,
                    SchemaConformanceValidator(
                        args.xsd_dir,
                        args.baseline_dir,
                        mode=SchemaConformanceMode(args.schema_mode),
                    ).validate_package(args.package),
                ]
            payload = {
                "passed": passed,
                "results": [item.model_dump(mode="json") for item in results],
            }
            _write_report(args, report_results)
            if args.as_json:
                print(json.dumps(payload, ensure_ascii=True, indent=2))
            else:
                for item in results:
                    print(f"{item.layer}: {item.status.value}")
                    for finding in item.findings:
                        artifact = finding.artifact_path or finding.artifact or "-"
                        print(f"[{finding.severity}/{finding.category}] {finding.rule_id} "
                              f"{artifact}: {finding.message}")
            return 0 if passed else 1
        if args.stage == "runtime_acceptance":
            assert runtime_runner is not None
            inventory = build_inventory(args.package)
            result = runtime_runner(args.package)
        elif args.stage == "corporate_validator":
            inventory = build_inventory(args.package)
            context = ValidationRunContext(
                validation_profile="corporate_validator",
                package_hash=inventory.package_hash,
                effective_config={
                    "validator_exe": str(args.validator_exe) if args.validator_exe else None,
                    "validator_config": str(args.validator_config) if args.validator_config else None,
                    "validator_config_sha256": validator_config_hash(args.validator_config),
                    "dacpac_dir": str(args.dacpac) if args.dacpac else None,
                    "validator_timeout_seconds": args.validator_timeout,
                    "validator_run_root": str(args.validator_log_root) if args.validator_log_root else None,
                    "dacpac_required": args.require_dacpac,
                    "dacpac_enabled": args.dacpac_enabled,
                    "build_manifest": str(args.build_manifest) if args.build_manifest else None,
                },
            )
            if args.validator_exe is None:
                result = ValidationResult(
                    layer=ValidationLayer.CORPORATE_VALIDATOR,
                    status=ValidationStatus.BLOCKED,
                    findings=[ValidationFinding(
                        layer=ValidationLayer.CORPORATE_VALIDATOR,
                        rule_id="CORPORATE_VALIDATOR_NOT_CONFIGURED",
                        severity="error",
                        category=FindingCategory.CONFIGURATION,
                        message="Validator.exe is not configured; validation did not run.",
                        suggested_fix="Set ORIANA_VALIDATOR_EXE or pass --validator-exe.",
                    )],
                    run_context=context,
                )
            else:
                result = CorporateValidator(
                    args.validator_exe,
                    args.validator_config,
                    args.validator_timeout,
                    settings.validator_output_file,
                    args.dacpac,
                    run_root=args.validator_log_root,
                    dacpac_required=args.require_dacpac,
                    dacpac_enabled=args.dacpac_enabled,
                    build_manifest=args.build_manifest,
                ).validate_package(args.package, inventory=inventory, run_context=context)
        elif args.stage == "schema_conformance":
            if args.xsd_dir is None:
                parser.error("--xsd-dir is required for --stage schema_conformance")
            inventory = build_inventory(args.package)
            result = SchemaConformanceValidator(
                args.xsd_dir,
                args.baseline_dir,
                mode=SchemaConformanceMode(args.schema_mode),
            ).validate_package(
                    args.package, inventory=inventory)
        else:
            inventory = build_inventory(args.package)
            result = validate_static_integrity(
                args.package,
                allowed_external_references=frozenset(args.allowed_external_reference),
                inventory=inventory,
            )
        if result.run_context is None:
            result.run_context = ValidationRunContext(
                validation_profile=args.stage,
                package_hash=inventory.package_hash,
                effective_config={
                    "schema_mode": args.schema_mode,
                    "allow_sql_only": args.allow_sql_only,
                    "xsd_dir": str(args.xsd_dir) if args.stage == "schema_conformance" else None,
                    "baseline_dir": (str(args.baseline_dir)
                                     if args.stage == "schema_conformance" else None),
                    "allowed_external_references": sorted(args.allowed_external_reference),
                },
                schema_bundle_hash=(
                    schema_bundle_hash(args.xsd_dir)
                    if args.stage == "schema_conformance" else None
                ),
            )
        payload = result.model_dump(mode="json")
        _write_report(args, [result])
        if args.as_json:
            print(json.dumps(payload, ensure_ascii=True, indent=2))
        else:
            print(f"{result.layer}: {result.status.value}")
            for finding in result.findings:
                artifact = finding.artifact_path or finding.artifact or "-"
                print(f"[{finding.severity}/{finding.category}] {finding.rule_id} "
                      f"{artifact}: {finding.message}")
        return 0 if result.passed else 1

    return 2


def _runtime_forms(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="oriana-codegen runtime-forms")
    parser.add_argument("--config", required=True)
    parser.add_argument("--plan", required=True)
    parser.add_argument("--journal-file", required=True, help="New local journal; parent directory must exist")
    parser.add_argument("--allow-test-writes", action="store_true")
    parser.add_argument("--approved-target", help="Exact target_id explicitly approved for this invocation")
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)
    result = run_controlled_forms(
        args.config, args.plan, args.journal_file,
        allow_test_writes=args.allow_test_writes, approved_target=args.approved_target,
    )
    if args.as_json:
        print(result.model_dump_json(indent=2))
    else:
        print(f"controlled_runtime_forms: {result.status} (full acceptance not evaluated)")
        for case in result.cases:
            print(f"{case.id}: {case.status}; cleanup: {case.cleanup}")
        findings = result.findings + (result.connection.findings if result.connection else [])
        for finding in findings:
            print(f"[{finding.severity}/{finding.category}] {finding.rule_id}: {finding.message}")
    return 0 if result.status == "FORM_PASS" else 1


def _runtime_smoke(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="oriana-codegen runtime-smoke")
    parser.add_argument("--config", required=True, help="Local runtime configuration JSON")
    parser.add_argument("--plan", required=True, help="Explicit read-only smoke plan JSON")
    parser.add_argument("--allow-readonly-connect", action="store_true")
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)
    result = run_readonly_smoke(
        args.config, args.plan, allow_readonly_connect=args.allow_readonly_connect,
    )
    if args.as_json:
        print(result.model_dump_json(indent=2))
    else:
        print(f"readonly_runtime_smoke: {result.status} (full acceptance not evaluated)")
        if result.connection is not None:
            for check in result.connection.checks:
                print(f"connection/{check.name}: {check.status}")
        for check in result.checks:
            print(f"{check.name}: {check.status}")
        for item in result.comparisons:
            print(f"field/{item.column}: {'MATCH' if item.matched else 'MISMATCH'}")
        findings = result.findings + (result.connection.findings if result.connection else [])
        for finding in findings:
            print(f"[{finding.severity}/{finding.category}] {finding.rule_id}: {finding.message}")
    return 0 if result.status == "SMOKE_PASS" else 1


def _runtime_connect(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="oriana-codegen runtime-connect")
    parser.add_argument("--config", required=True, help="Explicit local runtime configuration JSON")
    parser.add_argument(
        "--allow-readonly-connect", action="store_true",
        help="Permit SSH/XML/SQL reads and browser login (may create an application session)",
    )
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)
    result = run_readonly_connection(args.config, allow_readonly_connect=args.allow_readonly_connect)
    if args.as_json:
        print(result.model_dump_json(indent=2))
    else:
        print(f"readonly_runtime_connection: {result.status} (no deployment or business acceptance)")
        for check in result.checks:
            print(f"{check.name}: {check.status}")
        for finding in result.findings:
            print(f"[{finding.severity}/{finding.category}] {finding.rule_id}: {finding.message}")
    return 0 if result.connected else 1


def _runtime_preflight(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="oriana-codegen runtime-preflight")
    parser.add_argument("package", help="Local XML/SQL package directory")
    parser.add_argument("--config", required=True, help="Local runtime target configuration JSON")
    parser.add_argument("--test-manifest", required=True, help="Versioned local test manifest JSON")
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)
    result = run_local_preflight(args.package, args.config, args.test_manifest)
    if args.as_json:
        print(result.model_dump_json(indent=2))
    else:
        print(f"local_runtime_preflight: {result.status} (runtime not executed)")
        for finding in result.findings:
            print(f"[{finding.severity}/{finding.category}] {finding.rule_id}: {finding.message}")
    return 0 if result.ready else 1


if __name__ == "__main__":
    sys.exit(main())
