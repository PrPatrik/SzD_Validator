"""Offline controls for the integrated runner; these are not live acceptance evidence."""

import base64
import hashlib
import io
import json
import shutil
import stat
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from oriana_codegen import cli
from oriana_codegen.domain.models import ValidationStatus
from oriana_codegen.validators.inventory import build_inventory
from oriana_codegen.validators.stage4_runtime_acceptance import runner
from oriana_codegen.validators.stage4_runtime_acceptance.connection import _ProbeFailure
from oriana_codegen.validators.stage4_runtime_acceptance.deployment import RuntimeDeployment, deployment_journal_path
from oriana_codegen.validators.stage4_runtime_acceptance.forms import (
    FormCaseResult,
    RuntimeFormResult,
)
from oriana_codegen.validators.stage4_runtime_acceptance.preflight import (
    PreparedRuntimeEnvironment,
    RuntimeCredentials,
    RuntimePreflightConfig,
)
from oriana_codegen.validators.stage4_runtime_acceptance.runner import SpecificationRuntimeRunner
from oriana_codegen.validators.stage4_runtime_acceptance.smoke import RuntimeSmokeResult


def _hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _reference(path):
    return {"file": str(path), "sha256": _hash(path)}


def _catalog_result(statement, digest="A"):
    count = statement.count("AS [baseline_")
    if count:
        return {"visible": 1, **{f"baseline_{index}": {"sha256": digest * 64} for index in range(count)}}
    return {"visible": 1} if "AS visible" in statement else {"sha256": digest * 64}


@pytest.fixture(autouse=True)
def isolated_cli_runtime_settings(monkeypatch):
    from dataclasses import replace
    settings = replace(
        cli.load_settings(), runtime_config=None, runtime_plan=None, runtime_output=None,
        runtime_test_file=None, runtime_test_args=(), runtime_approved_target=None,
        runtime_allow_connect=False, runtime_allow_deploy=False, runtime_allow_test_writes=False,
        run_runtime_acceptance=False, report_file=None,
    )
    monkeypatch.setattr(cli, "load_settings", lambda: settings)


def test_project_runtime_settings_are_loaded_without_cli_arguments(tmp_path, monkeypatch):
    from oriana_codegen.config import load_settings, resolve_project_path
    values = {
        "ORIANA_RUNTIME_CONFIG": "runtime/runtime.local.json",
        "ORIANA_RUNTIME_TEST_FILE": "deploy_tests/generated.py",
        "ORIANA_RUNTIME_TEST_ARGS": '["business", "--output", "{output}"]',
        "ORIANA_RUNTIME_ALLOW_CONNECT": "true",
        "ORIANA_RUNTIME_ALLOW_DEPLOY": "true",
        "ORIANA_RUNTIME_ALLOW_TEST_WRITES": "true",
        "ORIANA_RUNTIME_APPROVED_TARGET": "isolated-test",
    }
    for key in values:
        monkeypatch.delenv(key, raising=False)
    env = tmp_path / ".env"
    env.write_text("\n".join(key + "=" + value for key, value in values.items()), encoding="utf-8")
    settings = load_settings(env)
    assert settings.runtime_test_file == resolve_project_path("deploy_tests/generated.py")
    assert settings.runtime_test_args == ("business", "--output", "{output}")
    assert settings.runtime_allow_connect and settings.runtime_allow_deploy and settings.runtime_allow_test_writes
    assert settings.runtime_approved_target == "isolated-test"
    monkeypatch.setenv("ORIANA_RUNTIME_ALLOW_DEPLOY", "false")
    assert not load_settings(env).runtime_allow_deploy


@pytest.fixture
def acceptance(tmp_path, monkeypatch):
    package = tmp_path / "package"
    package.mkdir()
    (package / "BusinessObject_Test.xml").write_text(
        '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject"/>',
        encoding="utf-8",
    )
    spec = tmp_path / "spec.md"
    spec.write_text("T-AC1: Name must match the specified record.", encoding="utf-8")
    specification = {"id": "spec", "version": "1", "file": "spec.md", "sha256": _hash(spec)}
    smoke = tmp_path / "smoke.json"
    smoke.write_text(json.dumps({
        "format_version": "1", "id": "read-name", "criterion_id": "T-AC1",
        "target_id": "test", "specification": specification,
        "screen": {"path": "Test/Screen_Test", "ready_selector": "#ready"},
        "record": {"table": "Test", "key_column": "Id", "record_id": 1,
                   "expected": {"Name": {"type": "string", "value": "Expected"}}},
    }), encoding="utf-8")
    config = RuntimePreflightConfig.model_validate({
        "format_version": "1",
        "target": {
            "target_id": "test", "instance": "Test", "spa_url": "http://localhost/Test/",
            "xml_root": r"C:\Oriana\Test\XML", "sql_database": "Test", "ssh_host": "localhost",
        },
        "credentials": {"mode": "environment"},
        "browser": "chromium", "browser_executable": "chrome.exe", "timeout_seconds": 2,
        "known_hosts_file": "known_hosts", "authenticated_selector": "#logged-in",
    })
    environment = PreparedRuntimeEnvironment(
        config, tmp_path, RuntimeCredentials(
            os_user="test", os_pass="secret-os", app_user="test", app_pass="secret-app",
        ),
    )
    plan_path = tmp_path / "acceptance.json"
    plan = {
        "format_version": "1", "target_id": "test",
        "target_sha256": hashlib.sha256(config.target.model_dump_json().encode()).hexdigest(),
        "package_hash": build_inventory(package).package_hash,
        "specification": specification, "required_criteria": ["T-AC1"],
        "isolated_target": True, "smoke": [_reference(smoke)],
    }
    plan_path.write_text(json.dumps(plan), encoding="utf-8")
    monkeypatch.setattr(runner, "prepare_readonly_connection",
                        lambda path: (environment, tmp_path / "known_hosts", []))
    adapter = MagicMock()
    adapter.close.return_value = []
    monkeypatch.setattr(runner, "ReadOnlyRuntimeAdapter", lambda *args: adapter)
    deployment = MagicMock(files=[], sql_attempts=0, diagnostics=[], business_recovery=None)
    deployment.locked = True
    monkeypatch.setattr(runner, "RuntimeDeployment", lambda *args, **kwargs: deployment)
    smoke_run = MagicMock(return_value=RuntimeSmokeResult(status="SMOKE_PASS"))
    monkeypatch.setattr(runner, "run_readonly_smoke", smoke_run)

    def execute(**options):
        parameters = {
            "approved_target": "test", "approved_plan_sha256": _hash(plan_path),
            "allow_readonly_connect": True,
        }
        parameters.update(options)
        return SpecificationRuntimeRunner(
            tmp_path / "runtime.json", plan_path, tmp_path / "runs", **parameters,
        )(package)

    return SimpleNamespace(
        package=package, plan=plan, path=plan_path, execute=execute,
        deployment=deployment, adapter=adapter, smoke_run=smoke_run,
        environment=environment, smoke=smoke,
    )


def test_acceptance_pass_has_persistent_report_and_restoration(acceptance):
    result = acceptance.execute()
    assert result.status == ValidationStatus.PASS
    assert result.metadata["restore"] == result.metadata["close"] == "PASS"
    report = Path(result.metadata["report_file"])
    persisted = json.loads(report.read_text(encoding="utf-8"))
    assert persisted["status"] == "PASS"
    assert "secret-os" not in report.read_text(encoding="utf-8")
    acceptance.deployment.restore.assert_called_once()
    acceptance.adapter.close.assert_called_once()


@pytest.mark.parametrize("options", [
    {"approved_target": "different"}, {"approved_plan_sha256": "0" * 64},
    {"allow_readonly_connect": False},
])
def test_approval_blocks_before_network(acceptance, options):
    result = acceptance.execute(**options)
    assert result.status == ValidationStatus.BLOCKED
    acceptance.adapter.connect_ssh.assert_not_called()
    acceptance.deployment.begin.assert_not_called()


@pytest.mark.parametrize("change", ["coverage", "package", "spec", "binding", "target", "empty"])
def test_invalid_inputs_block_before_network(acceptance, change):
    if change == "coverage":
        acceptance.plan["required_criteria"].append("T-AC2")
    elif change == "package":
        acceptance.plan["package_hash"] = "0" * 64
    elif change == "spec":
        (acceptance.path.parent / "spec.md").write_text("Changed", encoding="utf-8")
    elif change == "binding":
        acceptance.smoke.write_text("{}", encoding="utf-8")
    elif change == "target":
        acceptance.plan["target_sha256"] = "0" * 64
    else:
        acceptance.plan["smoke"] = []
    acceptance.path.write_text(json.dumps(acceptance.plan), encoding="utf-8")
    result = acceptance.execute()
    assert result.status == ValidationStatus.BLOCKED
    assert result.findings
    acceptance.adapter.connect_ssh.assert_not_called()


@pytest.mark.parametrize("status", ["FAIL", "BLOCKED", "ERROR"])
def test_partial_results_never_become_pass(acceptance, status):
    acceptance.smoke_run.return_value = RuntimeSmokeResult(status=status)
    result = acceptance.execute()
    assert result.status == status
    acceptance.deployment.restore.assert_called_once()


def test_restore_error_overrides_business_failure_without_hiding_it(acceptance):
    acceptance.smoke_run.return_value = RuntimeSmokeResult(status="FAIL")
    acceptance.deployment.restore.side_effect = OSError("private remote details")
    result = acceptance.execute()
    assert result.status == "ERROR"
    assert result.metadata["cases"][0]["status"] == "FAIL"
    assert result.metadata["restore"] == "ERROR"
    assert "private remote details" not in result.model_dump_json()
    acceptance.adapter.close.assert_called_once()


def test_deploy_requires_separate_permission(acceptance):
    acceptance.plan["deploy"] = True
    acceptance.path.write_text(json.dumps(acceptance.plan), encoding="utf-8")
    result = acceptance.execute()
    assert result.status == "BLOCKED"
    assert result.findings[0].rule_id == "RUNTIME_DEPLOY_APPROVAL"
    acceptance.deployment.begin.assert_not_called()


def test_deployment_error_still_attempts_restoration_and_close(acceptance):
    acceptance.deployment.begin.side_effect = _ProbeFailure("RUNTIME_TEST", "Fixed diagnostic.")
    result = acceptance.execute()
    assert result.status == "ERROR"
    acceptance.smoke_run.assert_not_called()
    acceptance.deployment.restore.assert_called_once()
    acceptance.deployment.close.assert_called_once()
    acceptance.adapter.close.assert_called_once()


def test_runtime_cli_options_require_full_chain():
    with pytest.raises(SystemExit) as exc:
        cli.main(["validate", "--runtime-plan", "plan.json"])
    assert exc.value.code == 2


@pytest.mark.parametrize("status,exit_code", [
    ("SMOKE_PASS", 0), ("FAIL", 1), ("BLOCKED", 1), ("ERROR", 1),
])
def test_standalone_runtime_uses_shared_runner(acceptance, monkeypatch, capsys, status, exit_code):
    from dataclasses import replace
    settings = replace(cli.load_settings(), report_file=None)
    monkeypatch.setattr(cli, "load_settings", lambda: settings)
    chain = MagicMock(side_effect=AssertionError("Standalone Stage 4 must not rerun other stages"))
    monkeypatch.setattr(cli, "ValidationChain", chain)
    acceptance.smoke_run.return_value = RuntimeSmokeResult(status=status)
    assert cli.main([
        "validate", str(acceptance.package), "--stage", "runtime_acceptance",
        "--runtime-config", str(acceptance.path.parent / "runtime.json"),
        "--runtime-plan", str(acceptance.path),
        "--runtime-output", str(acceptance.path.parent / "standalone"),
        "--approved-target", "test", "--approved-plan-sha256", _hash(acceptance.path),
        "--allow-readonly-connect", "--json",
    ]) == exit_code
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == ("PASS" if status == "SMOKE_PASS" else status)
    chain.assert_not_called()
    acceptance.deployment.restore.assert_called_once()
    acceptance.adapter.close.assert_called_once()


def test_standalone_runtime_requires_configuration_before_execution():
    with pytest.raises(SystemExit) as exc:
        cli.main(["validate", "--stage", "runtime_acceptance"])
    assert exc.value.code == 2


def test_cli_constructs_runner_only_for_explicit_runtime_configuration(acceptance, monkeypatch):
    from dataclasses import replace
    settings = replace(cli.load_settings(), report_file=None)
    monkeypatch.setattr(cli, "load_settings", lambda: settings)
    captured = {}

    class Chain:
        def __init__(self, config, runtime_runner=None):
            captured["runner"] = runtime_runner

        def run(self, package):
            return []

        def passed(self, results):
            return True

    monkeypatch.setattr(cli, "ValidationChain", Chain)
    assert cli.main([
        "validate", str(acceptance.package), "--stage", "full_chain",
        "--run-runtime-acceptance", "--runtime-config", "runtime.json",
        "--runtime-plan", str(acceptance.path), "--runtime-output", "runs",
        "--approved-target", "test", "--approved-plan-sha256", _hash(acceptance.path),
        "--allow-readonly-connect",
    ]) == 0
    assert isinstance(captured["runner"], SpecificationRuntimeRunner)
    acceptance.adapter.connect_ssh.assert_not_called()


def test_failed_static_gate_never_starts_runtime(acceptance):
    from oriana_codegen.validators.validation_chain import ValidationChain, ValidationChainConfig
    (acceptance.package / "BusinessObject_Test.xml").write_text("<broken", encoding="utf-8")
    runtime = MagicMock()
    results = ValidationChain(
        ValidationChainConfig(run_runtime_acceptance=True), runtime_runner=runtime,
    ).run(acceptance.package)
    assert results[-1].status == "SKIPPED"
    runtime.assert_not_called()


@pytest.mark.parametrize("cleanup", ["PASS", "ERROR"])
def test_form_results_and_cleanup_are_integrated(acceptance, monkeypatch, cleanup):
    example = Path(__file__).resolve().parents[1] / "runtime" / "runtime-forms.example.json"
    form_plan = json.loads(example.read_text(encoding="utf-8"))
    form_plan["target_id"] = "test"
    form_plan["specification"] = acceptance.plan["specification"]
    path = acceptance.path.parent / "forms.json"
    path.write_text(json.dumps(form_plan), encoding="utf-8")
    acceptance.plan["forms"] = _reference(path)
    acceptance.plan["required_criteria"].extend(case["criterion_id"] for case in form_plan["cases"])
    acceptance.path.write_text(json.dumps(acceptance.plan), encoding="utf-8")
    form_result = RuntimeFormResult(
        status="FORM_PASS" if cleanup == "PASS" else "ERROR",
        cases=[FormCaseResult(
            id=case["id"], criterion_id=case["criterion_id"], marker="owned",
            status="PASS" if cleanup == "PASS" else "ERROR", cleanup=cleanup,
        ) for case in form_plan["cases"]],
    )
    run = MagicMock(return_value=form_result)
    monkeypatch.setattr(runner, "run_controlled_forms", run)
    result = acceptance.execute(allow_test_writes=True)
    assert result.status == ("PASS" if cleanup == "PASS" else "ERROR")
    if cleanup == "ERROR":
        assert acceptance.deployment.recovery_required is True
        acceptance.deployment.journal.assert_called()
    else:
        assert result.metadata["cases"][1]["status"] == "FORM_PASS"
    run.assert_called_once()


def test_output_inside_package_is_blocked_without_evidence_pollution(acceptance):
    result = SpecificationRuntimeRunner(
        acceptance.path, acceptance.path, acceptance.package / "runs",
    )(acceptance.package)
    assert result.status == "BLOCKED"
    assert result.findings[0].rule_id == "RUNTIME_OUTPUT"
    assert not (acceptance.package / "runs").exists()


@pytest.fixture
def generated_test(acceptance, monkeypatch):
    from oriana_codegen.validators.stage4_runtime_acceptance import generated
    root = acceptance.path.parent
    tests = root / "deploy_tests"
    tests.mkdir()
    script = tests / "generated.py"
    script.write_text("pass\n", encoding="utf-8")
    config = root / "runtime.json"
    config.write_text(acceptance.environment.config.model_dump_json(), encoding="utf-8")
    monkeypatch.setattr(generated, "PROJECT_ROOT", root)
    payload = {
        "status": "PASS", "package_hash": acceptance.plan["package_hash"],
        "target_sha256": acceptance.plan["target_sha256"], "full_acceptance": True,
        "restore": "PASS", "deployment_performed": True,
        "checks": {"baseline_restored": "PASS", "connection_close": "PASS", "package_unchanged": "PASS"},
        "cases": [{"id": "AC1", "status": "PASS"}],
    }

    def launch(command, **options):
        assert options["shell"] is False
        output = Path(command[command.index("--output") + 1])
        output.mkdir(parents=True)
        (output / "report.json").write_text(json.dumps(payload), encoding="utf-8")
        return SimpleNamespace(returncode=0)

    process = MagicMock(side_effect=launch)
    monkeypatch.setattr(generated.subprocess, "run", process)
    runtime = generated.GeneratedRuntimeRunner(
        config, script, root / "generated-runs", approved_target="test", allow_readonly_connect=True,
    )
    return SimpleNamespace(runtime=runtime, payload=payload, process=process, generated=generated, package=acceptance.package)


@pytest.mark.parametrize("application", ["round8", "round10"])
def test_generated_case_results_use_common_markdown_format(generated_test, application):
    from oriana_codegen.reporting import render_markdown_report

    selected = generated_test.runtime.test_file.with_name(f"stage4_{application}.py")
    selected.write_text("pass\n", encoding="utf-8")
    generated_test.runtime.test_file = selected
    cases = [
        {"id": "T-AC1", "criterion_id": "AC1", "status": "PASS", "message": "Readback verified."},
        {"id": "T-AC2", "criterion_id": "AC2", "status": "FAIL", "message": "UI action absent | new\nNo write attempted."},
        {"id": "T-AC3", "criterion_id": "AC3", "status": "BLOCKED", "message": "A prerequisite failed."},
    ]
    generated_test.payload.update(status="FAIL", full_acceptance=False, cases=cases)
    result = generated_test.runtime(generated_test.package)
    assert result.status == "FAIL"
    assert result.metadata["cases"] == cases
    markdown = render_markdown_report(generated_test.package, [result])
    assert "## Runtime acceptance results" in markdown
    assert "- Result: **FAIL**" in markdown
    assert "- Restoration: **PASS**" in markdown
    assert "- Connection closure: **PASS**" in markdown
    assert "PASS: 1, FAIL: 1, BLOCKED: 1" in markdown
    assert "| AC2 | T-AC2 | FAIL | UI action absent \\| new No write attempted. |" in markdown
    assert "| AC3 | T-AC3 | BLOCKED | A prerequisite failed. |" in markdown


@pytest.mark.parametrize("details", [{"message": []}, {"criterion_id": {}}, {"message": "x" * 8193}])
def test_generated_case_result_rejects_invalid_details(generated_test, details):
    generated_test.payload["cases"][0].update(details)
    result = generated_test.runtime(generated_test.package)
    assert result.status == "ERROR"
    assert any(finding.rule_id == "RUNTIME_TEST_RESULT" for finding in result.findings)


@pytest.mark.parametrize("reference", [True, [], "invalid", "261119100443.9925 extra"])
def test_generated_failure_reference_must_be_an_exact_safe_identifier(generated_test, reference):
    generated_test.payload["failure_reference_code"] = reference
    result = generated_test.runtime(generated_test.package)
    assert result.status == "ERROR" and result.metadata["full_acceptance"] is False
    assert "root_cause" not in result.metadata
    assert any(finding.rule_id == "RUNTIME_TEST_RESULT" for finding in result.findings)


def test_generated_blocker_is_exposed_as_a_cli_finding(generated_test):
    generated_test.payload.update(status="BLOCKED", blocked_reasons=["Fresh package baseline required."])
    result = generated_test.runtime(generated_test.package)
    assert result.status == "BLOCKED"
    assert result.findings[0].rule_id == "RUNTIME_TEST_PREREQUISITE"
    assert result.findings[0].message == "Fresh package baseline required."


def test_generated_execution_error_exposes_only_step_and_type(generated_test):
    generated_test.payload.update(status="ERROR", execution_step="employee_ui", exception_type="TimeoutError")
    result = generated_test.runtime(generated_test.package)
    assert result.status == "ERROR"
    assert result.findings[0].rule_id == "RUNTIME_TEST_EXECUTION"
    assert "employee_ui (TimeoutError)" in result.findings[0].message


@pytest.mark.parametrize("mode", ["runtime_error", "restore_error", "subprocess_timeout"])
def test_application_sql_root_cause_reaches_parent_json_and_markdown(generated_test, mode):
    import subprocess

    from oriana_codegen.reporting import render_markdown_report
    from oriana_codegen.validators.stage4_runtime_acceptance.application_errors import ApplicationDiagnostic, SqlCause
    from oriana_codegen.validators.stage4_runtime_acceptance.diagnostics import DeploymentDiagnostic

    generated_test.payload.update(
        status="ERROR", full_acceptance=False, execution_step="open_new_form", exception_type="TimeoutError",
        failure_reference_code="261119100443.9925",
        diagnostics=[DeploymentDiagnostic.from_error(
            TimeoutError("private session"), phase="runtime", operation="open_new_form",
        ).model_dump()],
    )
    if mode == "restore_error":
        generated_test.payload.update(restore="MANUAL_REQUIRED", lock_retained=True)
        generated_test.payload["diagnostics"].append(DeploymentDiagnostic.from_error(
            ValueError("private restore"), phase="restore", operation="restore",
        ).model_dump())

    def launch(command, **options):
        output = Path(command[command.index("--output") + 1])
        output.mkdir(parents=True, exist_ok=True)
        diagnostic = ApplicationDiagnostic(
            operation="CreateFormData", http_status=422, reference_code="261119100443.9925",
            lookup_status="resolved", sql=SqlCause(
                kind="check_constraint", table="dbo.OEXP_RecipeBoxRecipe", column="Category",
                constraint="CK_OEXP_RecipeBoxRecipe_Category",
            ),
        )
        (output / "application-diagnostics.json").write_text(json.dumps({
            "target_sha256": generated_test.payload["target_sha256"], "truncated": False,
            "errors": [diagnostic.model_dump(exclude_none=True)],
        }), encoding="utf-8")
        if mode == "subprocess_timeout":
            raise subprocess.TimeoutExpired(command, 1)
        (output / "report.json").write_text(json.dumps(generated_test.payload), encoding="utf-8")
        return SimpleNamespace(returncode=1)

    generated_test.process.side_effect = launch
    result = generated_test.runtime(generated_test.package)
    assert result.status == "ERROR"
    if mode == "subprocess_timeout":
        assert "root_cause" not in result.metadata
    else:
        assert result.metadata["root_cause"]["sql"]["constraint"] == "CK_OEXP_RecipeBoxRecipe_Category"
    assert "private" not in result.model_dump_json()
    markdown = render_markdown_report(generated_test.package, [result])
    assert "CK_OEXP_RecipeBoxRecipe_Category" in markdown
    assert "dbo.OEXP_RecipeBoxRecipe" in markdown and "Category" in markdown
    if mode != "subprocess_timeout":
        assert markdown.index("Application root cause") < markdown.index("TimeoutError")
    else:
        assert "Application root cause" not in markdown
    if mode == "restore_error":
        assert result.metadata["lock_retained"] and "ValueError" in markdown
    evidence = Path(result.metadata["evidence_directory"])
    saved = json.loads((evidence / "validation-result.json").read_bytes())
    assert saved["metadata"].get("root_cause") == result.metadata.get("root_cause")


def test_shared_generated_entrypoint_adds_application_cause_without_test_specific_reporting(acceptance, tmp_path):
    from oriana_codegen.validators.stage4_runtime_acceptance.generated import generated_test_main

    config = tmp_path / "runtime.json"
    config.write_text(acceptance.environment.config.model_dump_json(), encoding="utf-8")
    output = tmp_path / "entrypoint-evidence"

    def execute(args):
        args.output.mkdir()
        (args.output / "application-diagnostics.json").write_text(json.dumps({
            "target_sha256": args.approved_target_sha256, "truncated": False,
            "errors": [{
                "operation": "CreateFormData", "http_status": 422, "lookup_status": "resolved",
                "reference_code": "261119100443.9925",
                "sql": {"kind": "check_constraint", "constraint": "CK_OEXP_RecipeBoxRecipe_Category"},
            }],
        }), encoding="utf-8")
        return {
            "status": "ERROR", "exception_type": "TimeoutError", "restore": "PASS",
            "failure_reference_code": "261119100443.9925",
            "restore_error": {"exception_type": "ValueError"}, "cases": [],
            "package_hash": args.approved_package_sha256, "target_sha256": args.approved_target_sha256,
            "checks": {"connection_close": "PASS"},
        }

    assert generated_test_main(execute, [
        "--package", str(acceptance.package), "--config", str(config), "--output", str(output),
        "--approved-target", "test", "--approved-package-sha256", acceptance.plan["package_hash"],
        "--allow-readonly-connect",
    ]) == 1
    report = json.loads((output / "report.json").read_bytes())
    assert report["root_cause"]["sql"]["constraint"] == "CK_OEXP_RecipeBoxRecipe_Category"
    assert report["exception_type"] == "TimeoutError" and report["restore_error"]["exception_type"] == "ValueError"


def test_generated_deployment_diagnostics_reach_markdown_and_metadata(generated_test):
    from oriana_codegen.reporting import render_markdown_report

    generated_test.payload.update(
        status="ERROR", restore="MANUAL_REQUIRED", lock_retained=True,
        diagnostics=[{
            "phase": phase, "operation": "replace_local_journal",
            "path": r"C:\evidence\deployment-journal.json", "exception_type": "PermissionError",
            "message": "Permission denied.", "suggested_fix": "Check directory permissions and file locks.",
            "errno": 13, "winerror": 5,
        } for phase in ("deploy", "restore")],
    )
    result = generated_test.runtime(generated_test.package)
    assert result.status == "ERROR"
    assert len(result.metadata["diagnostics"]) == 2
    markdown = render_markdown_report(generated_test.package, [result])
    for phase in ("deploy", "restore"):
        assert any(
            phase in finding.message and "replace_local_journal" in finding.message
            and "deployment-journal.json" in finding.message and "winerror=5" in finding.message
            for finding in result.findings
        )
    assert "Permission denied." in markdown and "file locks" in markdown


@pytest.mark.parametrize("mode", ["timeout", "missing_report", "invalid_report", "recovered", "recovered_runtime_error"])
def test_generated_sidecar_diagnostics_survive_missing_reports_and_recovered_retries(generated_test, mode):
    from oriana_codegen.validators.stage4_runtime_acceptance.diagnostics import DeploymentDiagnostic

    if mode == "recovered_runtime_error":
        generated_test.payload["status"] = "ERROR"
    launch = generated_test.process.side_effect

    def process(command, **options):
        completed = launch(command, **options)
        directory = Path(command[command.index("--output") + 1])
        diagnostic = DeploymentDiagnostic.from_error(
            PermissionError(13, "private secret"), phase="restore", operation="remove_deployed_xml", path="test.xml",
        )
        (directory / "deployment-diagnostics.json").write_text(
            json.dumps([diagnostic.model_dump(exclude_none=True)]), encoding="utf-8",
        )
        if mode == "timeout":
            raise generated_test.generated.subprocess.TimeoutExpired("private secret", 1)
        if mode == "missing_report":
            (directory / "report.json").unlink()
        if mode == "invalid_report":
            (directory / "report.json").write_text("[]", encoding="utf-8")
        return completed

    generated_test.process.side_effect = process
    result = generated_test.runtime(generated_test.package)
    assert result.status == ("PASS" if mode == "recovered" else "ERROR")
    finding = next(item for item in result.findings if item.rule_id == "RUNTIME_RESTORE_OPERATION")
    assert finding.severity == ("warning" if mode in {"recovered", "recovered_runtime_error"} else "error")
    assert "remove_deployed_xml" in finding.message and "test.xml" in finding.message
    assert "private" not in result.model_dump_json() and "secret" not in result.model_dump_json()


def test_generated_entrypoint_merges_diagnostics_when_script_omits_them(generated_test):
    runtime = generated_test.runtime
    output = runtime.output / "entrypoint-diagnostics"
    diagnostic = {
        "phase": "deploy", "operation": "acquire_deployment_lock", "path": "target-lock",
        "exception_type": "FileExistsError", "message": "Resource already exists.",
        "suggested_fix": "Reconcile the unfinished deployment.",
    }

    def execute(args):
        args.output.mkdir(parents=True)
        (args.output / "deployment-diagnostics.json").write_text(json.dumps([diagnostic]), encoding="utf-8")
        return {**generated_test.payload, "status": "ERROR"}

    arguments = ["--package", str(generated_test.package), "--config", str(runtime.config),
                 "--output", str(output), "--approved-target", "test",
                 "--approved-package-sha256", generated_test.payload["package_hash"], "--allow-readonly-connect"]
    assert generated_test.generated.generated_test_main(execute, arguments) == 1
    payload = json.loads((output / "report.json").read_bytes())
    assert payload["diagnostics"][0]["operation"] == "acquire_deployment_lock"


def test_final_report_diagnostics_do_not_depend_on_an_older_sidecar(tmp_path):
    from oriana_codegen.validators.stage4_runtime_acceptance.diagnostics import (
        DeploymentDiagnostic,
        load_deployment_diagnostics,
    )

    diagnostic = DeploymentDiagnostic.from_error(PermissionError(13, "private"), operation="write_diagnostics")
    (tmp_path / "deployment-diagnostics.json").write_text("invalid older evidence", encoding="utf-8")
    assert load_deployment_diagnostics(tmp_path, [diagnostic.model_dump()]) == [diagnostic]


@pytest.mark.parametrize("sql_errors", [
    [{"number": 229}], [{"number": 229, "line": 1, "unexpected": 7}], [{"number": "229", "line": 1}],
])
def test_sql_diagnostic_locations_remain_strictly_validated(tmp_path, sql_errors):
    from oriana_codegen.validators.stage4_runtime_acceptance.diagnostics import (
        DeploymentDiagnostic,
        load_deployment_diagnostics,
    )

    diagnostic = DeploymentDiagnostic.from_error(OSError("private"), operation="execute_sql").model_dump()
    diagnostic["sql_errors"] = sql_errors
    with pytest.raises(ValueError):
        load_deployment_diagnostics(tmp_path, [diagnostic])


def test_selected_generated_script_uses_shared_result_contract(generated_test):
    generated_test.runtime.plan = None
    result = generated_test.runtime(generated_test.package)
    assert result.status == "PASS"
    assert result.metadata["full_acceptance"] is True
    assert result.metadata["cases"] == [{"id": "AC1", "status": "PASS"}]
    saved = json.loads(Path(result.metadata["evidence_directory"], "validation-result.json").read_bytes())
    assert saved["metadata"]["full_acceptance"] is True
    generated_test.process.assert_called_once()


@pytest.mark.parametrize("failure", ["diagnostics", "report"])
def test_generated_late_failure_clears_full_acceptance(generated_test, monkeypatch, failure):
    launch = generated_test.process.side_effect
    write_text = Path.write_text

    def process(command, **options):
        completed = launch(command, **options)
        if failure == "diagnostics":
            directory = Path(command[command.index("--output") + 1])
            (directory / "deployment-diagnostics.json").write_text("invalid", encoding="utf-8")
        return completed

    def persist(path, *args, **kwargs):
        if failure == "report" and path.name == "validation-result.json":
            raise OSError("private persistence failure")
        return write_text(path, *args, **kwargs)

    generated_test.process.side_effect = process
    monkeypatch.setattr(Path, "write_text", persist)
    result = generated_test.runtime(generated_test.package)
    assert result.status == "ERROR"
    assert result.metadata["full_acceptance"] is False
    expected_rule = "RUNTIME_DIAGNOSTICS" if failure == "diagnostics" else "RUNTIME_REPORT"
    assert any(finding.rule_id == expected_rule for finding in result.findings)
    if failure == "diagnostics":
        saved = json.loads(Path(result.metadata["evidence_directory"], "validation-result.json").read_bytes())
        assert saved["status"] == "ERROR"
        assert saved["metadata"]["full_acceptance"] is False


@pytest.mark.parametrize("status", ["PASS", "FAIL", "ERROR", "BLOCKED", "SKIPPED", "config_changed"])
def test_generated_entrypoint_full_acceptance_requires_final_pass(generated_test, status):
    runtime = generated_test.runtime
    output = runtime.output / "acceptance-invariant"

    def execute(args):
        if status == "config_changed":
            args.config.write_text("changed", encoding="utf-8")
        return {**generated_test.payload, "status": "PASS" if status == "config_changed" else status}

    arguments = ["--package", str(generated_test.package), "--config", str(runtime.config),
                 "--output", str(output), "--approved-target", "test",
                 "--approved-package-sha256", generated_test.payload["package_hash"], "--allow-readonly-connect"]
    assert generated_test.generated.generated_test_main(execute, arguments) == (0 if status == "PASS" else 1)
    payload = json.loads((output / "report.json").read_bytes())
    assert payload["status"] == ("ERROR" if status == "config_changed" else status)
    assert payload["full_acceptance"] is (status == "PASS")


@pytest.mark.parametrize("connect", [True, False])
def test_common_generated_entrypoint_needs_no_phase_or_custom_arguments(generated_test, capsys, connect):
    runtime = generated_test.runtime
    output = runtime.output / "entrypoint"
    execute = MagicMock(return_value=generated_test.payload)
    arguments = ["--package", str(generated_test.package), "--config", str(runtime.config),
                 "--output", str(output), "--approved-target", "test",
                 "--approved-package-sha256", generated_test.payload["package_hash"]]
    if connect:
        arguments.append("--allow-readonly-connect")
    assert generated_test.generated.generated_test_main(execute, arguments) == (0 if connect else 1)
    payload = json.loads((output / "report.json").read_bytes())
    assert payload["status"] == ("PASS" if connect else "BLOCKED")
    assert payload["package_hash"] == generated_test.payload["package_hash"]
    assert payload["target_sha256"] == generated_test.payload["target_sha256"]
    if connect:
        execute.assert_called_once()
    else:
        execute.assert_not_called()


@pytest.mark.parametrize("interrupt", [True, False])
def test_generated_entrypoint_never_hides_an_owned_unrestored_deployment(generated_test, interrupt):
    runtime = generated_test.runtime
    output = runtime.output / "interrupted"

    def execute(args):
        args.output.mkdir(parents=True)
        (args.output / "deployment-journal.json").write_text(json.dumps({
            "locked": True, "sql_attempts": 7, "files": [{"restored": True}],
            "sql_uncertain": True, "recovery_required": False,
        }), encoding="utf-8")
        if interrupt:
            raise KeyboardInterrupt()
        return {**generated_test.payload, "status": "BLOCKED", "restore": "SKIPPED", "deployment_performed": False}

    arguments = ["--package", str(generated_test.package), "--config", str(runtime.config),
                 "--output", str(output), "--approved-target", "test",
                 "--approved-package-sha256", generated_test.payload["package_hash"], "--allow-readonly-connect"]
    if interrupt:
        with pytest.raises(KeyboardInterrupt):
            generated_test.generated.generated_test_main(execute, arguments)
    else:
        assert generated_test.generated.generated_test_main(execute, arguments) == 1
    payload = json.loads((output / "report.json").read_bytes())
    assert payload["status"] == "ERROR" and payload["restore"] == "MANUAL_REQUIRED"
    assert payload["deployment_performed"] and payload["lock_retained"] and payload["recovery_required"]
    assert not payload["full_acceptance"]


@pytest.mark.parametrize("locked", [False, True])
def test_generated_entrypoint_uses_the_authoritative_restoration_journal(generated_test, locked):
    runtime = generated_test.runtime
    output = runtime.output / "restoration-journal"

    def execute(args):
        args.output.mkdir(parents=True)
        original = {"locked": True, "sql_attempts": 1, "files": [], "sql_uncertain": True}
        (args.output / "deployment-journal.json").write_text(json.dumps(original), encoding="utf-8")
        restored = {**original, "locked": locked, "sql_uncertain": False, "sql_restored": [0]}
        (args.output / "restoration-journal.json").write_text(json.dumps(restored), encoding="utf-8")
        return dict(generated_test.payload)

    arguments = ["--package", str(generated_test.package), "--config", str(runtime.config),
                 "--output", str(output), "--approved-target", "test",
                 "--approved-package-sha256", generated_test.payload["package_hash"], "--allow-readonly-connect"]
    assert generated_test.generated.generated_test_main(execute, arguments) == (1 if locked else 0)
    payload = json.loads((output / "report.json").read_bytes())
    assert payload["lock_retained"] is locked
    assert payload["restore"] == ("MANUAL_REQUIRED" if locked else "PASS")


@pytest.mark.parametrize("change,expected", [
    ("partial", "BLOCKED"), ("case_failed", "FAIL"), ("restore", "ERROR"),
    ("wrong_package", "ERROR"), ("wrong_target", "ERROR"), ("close", "ERROR"),
    ("fail", "FAIL"), ("case_error", "ERROR"), ("case_blocked", "BLOCKED"),
    ("case_skipped", "BLOCKED"), ("empty_cases", "BLOCKED"),
    ("error", "ERROR"), ("blocked", "BLOCKED"), ("skipped", "SKIPPED"),
])
def test_generated_result_never_hides_partial_coverage_or_lifecycle_failures(generated_test, change, expected):
    payload = generated_test.payload
    if change == "partial":
        payload["full_acceptance"] = False
    elif change == "case_failed":
        payload["cases"][0]["status"] = "FAIL"
    elif change.startswith("case_"):
        payload["cases"][0]["status"] = change.removeprefix("case_").upper()
    elif change == "empty_cases":
        payload["cases"] = []
    elif change == "restore":
        payload["restore"] = "MANUAL_REQUIRED"
    elif change == "wrong_package":
        payload["package_hash"] = "0" * 64
    elif change == "wrong_target":
        payload["target_sha256"] = "0" * 64
    elif change == "close":
        payload["checks"]["connection_close"] = "ERROR"
    elif change in {"error", "blocked", "skipped"}:
        payload["status"] = change.upper()
    else:
        payload["status"] = "FAIL"
        payload["cases"][0]["status"] = "FAIL"
    result = generated_test.runtime(generated_test.package)
    assert result.status == expected
    assert result.metadata["full_acceptance"] is False
    saved = json.loads(Path(result.metadata["evidence_directory"], "validation-result.json").read_bytes())
    assert saved["status"] == expected
    assert saved["metadata"]["full_acceptance"] is False


def test_generated_required_case_ids_enforces_independent_coverage(generated_test):
    payload = generated_test.payload
    payload["cases"] = [{"id": "AC1", "status": "PASS"}, {"id": "AC2", "status": "PASS"}]
    payload["required_case_ids"] = ["AC1", "AC2", "AC3"]
    result = generated_test.runtime(generated_test.package)
    assert result.status == "BLOCKED"
    assert result.metadata["full_acceptance"] is False
    finding = next(item for item in result.findings if item.rule_id == "RUNTIME_COVERAGE")
    assert "AC3" in finding.message


def test_generated_required_case_ids_passes_when_fully_covered(generated_test):
    generated_test.payload["required_case_ids"] = ["AC1"]
    result = generated_test.runtime(generated_test.package)
    assert result.status == "PASS" and result.metadata["full_acceptance"] is True
    assert result.metadata["required_case_ids"] == ["AC1"]


@pytest.mark.parametrize("value", [[], ["dup", "dup"], [1], "AC1", ["x" * 129]])
def test_generated_rejects_invalid_required_case_ids(generated_test, value):
    generated_test.payload["required_case_ids"] = value
    result = generated_test.runtime(generated_test.package)
    assert result.status == "ERROR"
    assert any(finding.rule_id == "RUNTIME_TEST_RESULT" for finding in result.findings)


def test_generated_script_needs_project_permissions_before_process_start(generated_test):
    generated_test.runtime.allow_readonly_connect = False
    assert generated_test.runtime(generated_test.package).status == "BLOCKED"
    generated_test.process.assert_not_called()


@pytest.mark.parametrize("content", [None, "invalid JSON", '{"required_cases": []}'])
def test_generated_does_not_require_or_read_colocated_coverage(generated_test, content):
    runtime = generated_test.runtime
    colocated = runtime.test_file.with_suffix(".acceptance.json")
    if content is not None:
        colocated.write_text(content, encoding="utf-8")
    result = runtime(generated_test.package)
    assert result.status == "PASS" and result.metadata["full_acceptance"] is True
    assert runtime.plan is None
    assert "required_cases" not in result.metadata
    assert "required_criteria" not in result.metadata
    if content is not None:
        assert colocated.read_text(encoding="utf-8") == content
    generated_test.process.assert_called_once()


@pytest.mark.parametrize("changed", [False, True])
def test_generated_preserves_optional_plan_and_rejects_changes_after_process_start(generated_test, changed):
    generated_test.runtime.plan = generated_test.runtime.config.with_name("selected-plan.md")
    generated_test.runtime.plan.write_text("Approved application-specific test plan.", encoding="utf-8")
    launch = generated_test.process.side_effect

    def process(command, **options):
        completed = launch(command, **options)
        if changed:
            generated_test.runtime.plan.write_text("changed", encoding="utf-8")
        return completed

    generated_test.process.side_effect = process
    result = generated_test.runtime(generated_test.package)
    assert result.status == ("ERROR" if changed else "PASS")
    assert result.metadata["full_acceptance"] is not changed
    if changed:
        assert any(finding.rule_id == "RUNTIME_INPUT_CHANGED" for finding in result.findings)


def test_generated_script_timeout_reports_required_reconciliation(generated_test):
    generated_test.process.side_effect = generated_test.generated.subprocess.TimeoutExpired("redacted", 1)
    result = generated_test.runtime(generated_test.package)
    assert result.status == "ERROR"
    assert result.metadata["recovery_required"] is True


@pytest.mark.parametrize("mode", [
    "success", "rejected", "invalid_report", "incomplete_report", "failed_report",
    "changed_config", "changed_script", "changed_plan", "changed_package",
    "missing_manifest", "no_permission", "unapproved_writes",
])
def test_generated_timeout_uses_shared_recovery_without_certifying_business(generated_test, monkeypatch, mode):
    runtime = generated_test.runtime
    runtime.allow_deploy = mode != "no_permission"
    run_id = "a" * 32
    if mode == "changed_plan":
        runtime.plan = runtime.config.with_name("plan.json")
        runtime.plan.write_text("{}", encoding="utf-8")

    def launch(command, **options):
        directory = Path(command[command.index("--output") + 1])
        directory.mkdir(parents=True)
        if mode != "missing_manifest":
            (directory / "deployment-inputs.json").write_text(json.dumps({"run_id": run_id, "deploy": True}), encoding="utf-8")
        if mode == "changed_config":
            runtime.config.write_text("{}", encoding="utf-8")
        if mode == "changed_script":
            runtime.test_file.write_text("raise RuntimeError('private')", encoding="utf-8")
        if mode == "changed_plan":
            runtime.plan.write_text("[]", encoding="utf-8")
        if mode == "changed_package":
            artifact = next(generated_test.package.rglob("*.xml"))
            artifact.write_bytes(artifact.read_bytes() + b"\n")
        if mode == "unapproved_writes":
            (directory / "fixture-recovery.json").write_text(json.dumps({"writes_attempted": True}), encoding="utf-8")
        raise generated_test.generated.subprocess.TimeoutExpired(command, 1)

    def recover(arguments):
        def argument(name):
            return arguments[arguments.index(name) + 1]

        assert argument("--evidence").startswith(str(runtime.output.resolve()))
        assert argument("--approved-run-id") == run_id
        assert argument("--approved-target") == "test"
        assert "--allow-recovery" in arguments
        if mode == "rejected":
            raise ValueError("private credential details")
        output = Path(argument("--output"))
        output.mkdir()
        report = {
            "status": "PASS", "restore": "PASS", "lock_retained": False,
            "package_hash": argument("--approved-package-sha256"),
            "target_sha256": argument("--approved-target-sha256"),
            "approved_run_id": run_id, "approved_evidence_sha256": argument("--approved-evidence-sha256"),
            "checks": {key: "PASS" for key in ("baseline_restored", "deployment_close", "connection_close", "package_unchanged")},
        }
        if mode == "invalid_report":
            report["approved_run_id"] = "b" * 32
        if mode == "incomplete_report":
            report["checks"].pop("baseline_restored")
        if mode == "failed_report":
            report.update(status="ERROR", restore="MANUAL_REQUIRED", lock_retained=True, recovery_required=True)
            report["checks"]["baseline_restored"] = "ERROR"
        (output / "recovery-report.json").write_text(json.dumps(report), encoding="utf-8")
        return 1 if mode == "failed_report" else 0

    recovery = MagicMock(side_effect=recover)
    monkeypatch.setattr(generated_test.generated, "recovery_main", recovery)
    generated_test.process.side_effect = launch
    result = runtime(generated_test.package)
    assert result.status == "ERROR" and result.metadata["full_acceptance"] is False
    assert any(finding.rule_id == "RUNTIME_TEST_TIMEOUT" for finding in result.findings)
    assert result.metadata["recovery_required"] is (mode != "success")
    assert result.metadata["restore"] == ("PASS" if mode == "success" else "MANUAL_REQUIRED")
    assert result.metadata["automatic_recovery"]["status"] == ("PASS" if mode == "success" else "ERROR")
    assert recovery.call_count == (1 if mode in {"success", "rejected", "invalid_report", "incomplete_report", "failed_report"} else 0)
    generated_test.process.assert_called_once()
    assert "private" not in result.model_dump_json()
    saved = json.loads((Path(result.metadata["evidence_directory"]) / "validation-result.json").read_bytes())
    assert saved["metadata"]["automatic_recovery"] == result.metadata["automatic_recovery"]


@pytest.mark.parametrize("defect", [None, "uncertain", "foreign_owner", "changed_backup"])
def test_generated_timeout_runs_real_shared_recovery_and_preserves_unsafe_state(generated_test, acceptance, monkeypatch, defect, capsys):
    from oriana_codegen.validators.stage4_runtime_acceptance import connection, recovery_state

    runtime = generated_test.runtime
    runtime.allow_deploy = True
    state = {}

    def launch(command, **options):
        directory = Path(command[command.index("--output") + 1])
        directory.mkdir(parents=True)
        deployment, sftp, remote, adapter = _deployment(acceptance, directory, original=b"original",
                                                       sql=[(b"create a", b"drop a")])
        deployment.begin()
        if defect == "uncertain":
            deployment.sql_uncertain = True
            deployment.journal()
        elif defect == "foreign_owner":
            sftp.files[deployment.lock + "/owner.json"] = b"foreign run"
        elif defect == "changed_backup":
            (directory / "xml-backup-0.bin").write_bytes(b"changed")
        (directory / "report.json").write_bytes(b"original interrupted business report")
        state.update(deployment=deployment, sftp=sftp, remote=remote, adapter=adapter)
        raise generated_test.generated.subprocess.TimeoutExpired(command, 1)

    monkeypatch.setattr(connection, "prepare_readonly_connection", lambda path: (acceptance.environment, Path("hosts"), []))
    monkeypatch.setattr(connection, "ReadOnlyRuntimeAdapter", lambda *args: state["adapter"])
    monkeypatch.setattr(recovery_state, "_query_sql_json", lambda adapter, statement: _catalog_result(statement))
    generated_test.process.side_effect = launch
    result = runtime(generated_test.package)
    assert result.status == "ERROR" and result.metadata["full_acceptance"] is False
    assert result.metadata["recovery_required"] is (defect is not None)
    assert result.metadata["restore"] == ("PASS" if defect is None else "MANUAL_REQUIRED")
    if defect in {None, "uncertain"}:
        assert result.metadata["lock_retained"] is (defect is not None)
    else:
        assert "lock_retained" not in result.metadata
    deployment, sftp, adapter = state["deployment"], state["sftp"], state["adapter"]
    assert adapter._command.call_count == (2 if defect is None else 1)
    inverses = [call.kwargs["input_text"] for call in adapter._command.call_args_list if call.kwargs.get("input_text")]
    assert inverses == ([] if defect else ["drop a"])
    assert (deployment.lock in sftp.folders) is (defect is not None)
    if defect is None:
        assert sftp.files[state["remote"]] == b"original"
        assert result.metadata["checks"]["baseline_restored"] == "PASS"
    else:
        assert sftp.files[state["remote"]] != b"original"
    if defect == "foreign_owner":
        assert sftp.files[deployment.lock + "/owner.json"] == b"foreign run"
    adapter.close.assert_called_once()
    generated_test.process.assert_called_once()
    assert (deployment.directory / "report.json").read_bytes() == b"original interrupted business report"
    report = json.loads(Path(result.metadata["automatic_recovery"]["report"]).read_bytes())
    assert report["approved_run_id"] == deployment.run_id
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("command", [["run", "--json"], ["validate", "--stage", "runtime_acceptance", "--json"]])
def test_env_selected_test_needs_no_runtime_cli_options(generated_test, monkeypatch, capsys, command):
    from dataclasses import replace
    runtime = generated_test.runtime
    settings = replace(
        cli.load_settings(), package_dir=generated_test.package, report_file=None,
        runtime_config=runtime.config, runtime_test_file=runtime.test_file,
        runtime_output=runtime.output, runtime_plan=None, runtime_test_args=(),
        runtime_approved_target="test", runtime_allow_connect=True,
    )
    monkeypatch.setattr(cli, "load_settings", lambda: settings)

    class Chain:
        def __init__(self, config, runtime_runner=None):
            assert config.run_runtime_acceptance
            assert isinstance(runtime_runner, generated_test.generated.GeneratedRuntimeRunner)
            self.runtime = runtime_runner

        def run(self, package):
            return [self.runtime(package)]

        def passed(self, results):
            return all(result.passed for result in results)

    monkeypatch.setattr(cli, "ValidationChain", Chain)
    assert cli.main(command) == 0
    payload = json.loads(capsys.readouterr().out)
    result = payload["results"][0] if "results" in payload else payload
    assert result["status"] == "PASS"
    assert result["metadata"]["test_file"] == str(runtime.test_file)
    generated_test.process.assert_called_once()


class MemorySftp:
    def __init__(self):
        self.files = {}
        self.folders = {"C:/Oriana/Test/XML/BusinessObject"}

    def mkdir(self, path):
        if path in self.folders:
            raise FileExistsError(path)
        self.folders.add(path)

    def lstat(self, path):
        if path in self.folders:
            return SimpleNamespace(st_mode=stat.S_IFDIR, st_size=0)
        if path in self.files:
            return SimpleNamespace(st_mode=stat.S_IFREG, st_size=len(self.files[path]))
        raise FileNotFoundError(path)

    def open(self, path, mode):
        if mode == "rb":
            return io.BytesIO(self.files[path])
        target = self

        class Writer(io.BytesIO):
            def close(self):
                target.files[path] = self.getvalue()
                super().close()

        return Writer()

    def remove(self, path):
        del self.files[path]

    def rmdir(self, path):
        assert not any(name.startswith(path + "/") for name in self.files)
        self.folders.remove(path)

    def close(self):
        pass


def _deployment(acceptance, tmp_path, *, original=None, deploy=True, sql=None):
    adapter = MagicMock()
    adapter.environment = acceptance.environment
    adapter.close.return_value = []
    sftp = MemorySftp()
    remote = "C:/Oriana/Test/XML/BusinessObject/BusinessObject_Test.xml"
    if original is not None:
        sftp.files[remote] = original
    adapter.ssh.open_sftp.return_value = sftp
    adapter._command.return_value = "ORIANA_SQL_APPLIED"
    deployment = RuntimeDeployment(
        adapter, build_inventory(acceptance.package), tmp_path, sql or [], deploy=deploy,
    )
    deployment.baselines._query = MagicMock(side_effect=_catalog_result)
    return deployment, sftp, remote, adapter


@pytest.mark.parametrize("key_type", ["int", "uniqueidentifier"])
@pytest.mark.parametrize("resume", [False, True])
def test_begin_and_restore_discover_and_clean_an_unconfigured_application(acceptance, tmp_path, monkeypatch, key_type, resume):
    from uuid import uuid4

    from oriana_codegen.validators.stage4_runtime_acceptance.recovery import (
        FixtureRecovery,
        recovery_evidence_sha256,
        runtime_fixture_prefix,
    )

    name = "Generated" + uuid4().hex
    identity = str(uuid4()) if key_type == "uniqueidentifier" else 91
    (acceptance.package / "BusinessObject_Test.xml").write_text(
        '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject">'
        f"<DataTable>{name}</DataTable><UniqueIDColumn>Id</UniqueIDColumn></BusinessObject>",
        encoding="utf-8",
    )
    deployment, sftp, remote, adapter = _deployment(
        acceptance, tmp_path, sql=[(b"CREATE TABLE reviewed_forward", b"DROP TABLE reviewed_inverse")],
    )
    events = []

    def command(statement, **options):
        events.append("inverse" if options.get("input_text") else "forward")
        return "ORIANA_SQL_APPLIED"

    def metadata(self, statement):
        installed = deployment.sql_attempts == 1 and not deployment.sql_restored
        if "AS primary_key" in statement:
            return {"primary_key": [{"name": "Id", "type_name": key_type}],
                    "markers": [{"name": "Title"}], "parents": []}
        if "DELETE FROM" in statement:
            expected = f"CONVERT(uniqueidentifier,N'{identity}')" if key_type == "uniqueidentifier" else "91"
            assert f"[Id] IN ({expected})" in statement and deployment.locked
            events.append("cleanup")
            return {"remaining": 0}
        if "AS present" in statement:
            return {"present": int(installed)}
        return {"sha256": ("B" if installed else "A") * 64}

    adapter._command.side_effect = command
    monkeypatch.setattr(FixtureRecovery, "_query", metadata)
    context = adapter.context
    original_deployment = deployment
    try:
        with pytest.raises(TimeoutError, match="deliberate"):
            try:
                deployment.begin()
                assert deployment.business_recovery is not None
                assert runtime_fixture_prefix() == deployment.business_recovery.prefix
                handler = adapter.page.on.call_args.args[1]
                response = MagicMock(status=200, url="https://application.invalid/CreateFormData")
                response.request.url = response.url
                response.request.method = "POST"
                response.request.post_data_json = {"requestJson": json.dumps({"BusinessObjectType": "BusinessObject_Test"})}
                response.json.return_value = {"d": json.dumps({
                    "BusinessObject": {"UniqueID": "Id", "AllFields": {"Id": identity}},
                })}
                handler(response)
                raise TimeoutError("deliberate native draft failure")
            finally:
                if resume:
                    deployment = RuntimeDeployment.resume(adapter, deployment.inventory, tmp_path,
                                                          approved_run_id=deployment.run_id,
                                                          approved_evidence_sha256=recovery_evidence_sha256(tmp_path))
                    deployment.baselines._query = original_deployment.baselines._query
                deployment.restore()
        assert events == ["forward", "cleanup", "inverse"]
        assert deployment.business_recovery.cleaned
        assert not deployment.locked and deployment.lock not in sftp.folders
        assert remote not in sftp.files
        context.close.assert_called_once()
    finally:
        deployment.close()
        if deployment is not original_deployment:
            original_deployment.close()


@pytest.mark.parametrize("original", [None, b"old XML"])
def test_xml_deploy_and_restore_exact_original_bytes(acceptance, tmp_path, original):
    deployment, sftp, remote, _ = _deployment(acceptance, tmp_path, original=original)
    deployment.begin()
    assert sftp.files[remote] == (acceptance.package / "BusinessObject_Test.xml").read_bytes()
    deployment.restore()
    assert sftp.files.get(remote) == original
    assert not deployment.locked
    assert deployment.lock not in sftp.folders


@pytest.mark.parametrize("mismatch", [False, True])
def test_restored_baseline_is_verified_before_unlock(acceptance, tmp_path, mismatch):
    deployment, sftp, remote, _ = _deployment(acceptance, tmp_path, original=b"original")
    deployment.begin()

    def verify():
        assert deployment.locked and deployment.lock in sftp.folders
        assert sftp.files[remote] == b"original"
        if mismatch:
            raise ValueError("Baseline mismatch")

    deployment.baselines._query.side_effect = lambda statement: (
        verify() if sftp.files[remote] == b"original" else None
    ) or _catalog_result(statement)
    if mismatch:
        with pytest.raises(ValueError, match="Baseline mismatch"):
            deployment.restore()
        assert deployment.locked and deployment.recovery_required
        assert deployment.lock in sftp.folders
        assert json.loads((tmp_path / "deployment-journal.json").read_bytes())["recovery_required"]
    else:
        deployment.restore()
        assert not deployment.locked and deployment.lock not in sftp.folders


def test_existing_target_lock_is_never_removed(acceptance, tmp_path):
    deployment, sftp, _, _ = _deployment(acceptance, tmp_path)
    sftp.folders.add(deployment.lock)
    with pytest.raises(FileExistsError):
        deployment.begin()
    deployment.restore()
    assert deployment.lock in sftp.folders
    assert not sftp.files


@pytest.mark.parametrize("defect", [None, "foreign_lock", "xml_drift", "sql_drift"])
def test_completed_shared_resume_verifies_target_without_replaying_sql(acceptance, tmp_path, monkeypatch, defect):
    from oriana_codegen.validators.stage4_runtime_acceptance import recovery as shared

    deployment, sftp, remote, adapter = _deployment(acceptance, tmp_path, original=b"original",
                                                  sql=[(b"create a", b"drop a")])
    deployment.begin()
    deployment.restore()
    monkeypatch.setattr(shared.RecoveryBaselines, "_query", deployment.baselines._query)
    if defect == "foreign_lock":
        sftp.mkdir(deployment.lock)
        sftp.files[deployment.lock + "/owner.json"] = b"another run"
    elif defect == "xml_drift":
        sftp.files[remote] = b"foreign XML"
    elif defect == "sql_drift":
        deployment.baselines._query.side_effect = None
        deployment.baselines._query.return_value = {"sha256": "B" * 64}
    approval = shared.recovery_evidence_sha256(tmp_path)
    if defect:
        with pytest.raises(_ProbeFailure):
            RuntimeDeployment.resume(adapter, deployment.inventory, tmp_path, approved_run_id=deployment.run_id,
                                     approved_evidence_sha256=approval)
        if defect == "foreign_lock":
            assert sftp.files[deployment.lock + "/owner.json"] == b"another run"
        elif defect == "xml_drift":
            assert sftp.files[remote] == b"foreign XML"
    else:
        resumed = RuntimeDeployment.resume(adapter, deployment.inventory, tmp_path, approved_run_id=deployment.run_id,
                                           approved_evidence_sha256=approval)
        resumed.restore()
        assert not resumed.locked and sftp.files[remote] == b"original"
    assert adapter._command.call_count == 2


def test_shared_resume_finishes_partial_inverse_without_replaying_completed_sql(acceptance, tmp_path, monkeypatch):
    from oriana_codegen.validators.stage4_runtime_acceptance import recovery as shared

    deployment, sftp, remote, adapter = _deployment(acceptance, tmp_path, original=b"original",
                                                  sql=[(b"create a", b"drop a"), (b"create b", b"drop b")])

    def catalog(self, statement):
        state = self.deployment
        digest = "A" if not state.sql_attempts or len(state.sql_restored) == 2 else "C" if state.sql_restored else "B"
        return _catalog_result(statement, digest)

    monkeypatch.setattr(shared.RecoveryBaselines, "_query", catalog)
    del deployment.baselines._query
    deployment.begin()
    execute = deployment._sql

    def interrupted(content, name):
        if name == "restore-0":
            raise OSError("Interrupted before sending the remaining inverse")
        execute(content, name)

    monkeypatch.setattr(deployment, "_sql", interrupted)
    result = {"status": "FAIL", "cases": [], "checks": {}}
    shared.finalize_runtime(adapter, deployment, deployment.inventory, result, tmp_path)
    assert result["restore"] == "MANUAL_REQUIRED" and deployment.sql_restored == [1]
    assert deployment.recovery_reason == "restore_failure" and deployment.locked
    resumed = RuntimeDeployment.resume(adapter, deployment.inventory, tmp_path, approved_run_id=deployment.run_id,
                                       approved_evidence_sha256=shared.recovery_evidence_sha256(tmp_path))
    resumed.restore()
    assert not resumed.locked and sftp.files[remote] == b"original"
    inverses = [call.kwargs["input_text"] for call in adapter._command.call_args_list if call.kwargs.get("input_text")]
    assert inverses == ["drop b", "drop a"]


@pytest.mark.parametrize("defect", ["rollback", "foreign_xml", "manifest", "backup", "second_begin"])
def test_managed_restore_rejects_changed_inputs_before_any_inverse(acceptance, tmp_path, defect):
    deployment, sftp, remote, adapter = _deployment(acceptance, tmp_path, original=b"original",
                                                  sql=[(b"create a", b"drop a")])
    deployment.begin()
    if defect == "rollback":
        (tmp_path / "sql-rollback-0.sql").write_bytes(b"changed")
    elif defect == "foreign_xml":
        sftp.files[remote] = b"foreign change"
    elif defect == "manifest":
        (tmp_path / "deployment-inputs.json").write_bytes(b"changed")
    elif defect == "backup":
        (tmp_path / "xml-backup-0.bin").write_bytes(b"changed")
    else:
        previous = (tmp_path / "deployment-inputs.json").read_bytes()
        with pytest.raises(_ProbeFailure, match="overwrite"):
            deployment.begin()
        assert (tmp_path / "deployment-inputs.json").read_bytes() == previous
        return
    with pytest.raises(_ProbeFailure):
        deployment.restore()
    assert deployment.lock in sftp.folders and deployment.locked
    assert adapter._command.call_count == 1
    if defect == "foreign_xml":
        assert sftp.files[remote] == b"foreign change"


@pytest.mark.parametrize("approved", [False, True])
def test_common_recovery_cli_needs_approval_and_preserves_original_report(acceptance, tmp_path, monkeypatch, approved):
    from oriana_codegen.validators.stage4_runtime_acceptance import connection, recovery_state
    from oriana_codegen.validators.stage4_runtime_acceptance import recovery as shared

    evidence = tmp_path / "evidence"
    evidence.mkdir()
    deployment, sftp, remote, adapter = _deployment(acceptance, evidence, original=b"original",
                                                  sql=[(b"create a", b"drop a")])
    deployment.begin()
    (evidence / "report.json").write_bytes(b"original business report")
    config = tmp_path / "runtime.json"
    config.write_text(acceptance.environment.config.model_dump_json())
    monkeypatch.setattr(connection, "prepare_readonly_connection", lambda path: (acceptance.environment, Path("hosts"), []))
    monkeypatch.setattr(connection, "ReadOnlyRuntimeAdapter", lambda *args: adapter)
    monkeypatch.setattr(recovery_state, "_query_sql_json", lambda adapter, statement: _catalog_result(statement))
    arguments = ["runtime-recover", "--package", str(acceptance.package), "--config", str(config),
                 "--evidence", str(evidence), "--output", str(tmp_path / "recovered"),
                 "--approved-target", "test", "--approved-target-sha256",
                 hashlib.sha256(acceptance.environment.config.target.model_dump_json().encode()).hexdigest(),
                 "--approved-package-sha256", deployment.inventory.package_hash,
                 "--approved-run-id", deployment.run_id,
                 "--approved-evidence-sha256", shared.recovery_evidence_sha256(evidence)]
    if approved:
        assert cli.main([*arguments, "--allow-recovery"]) == 0
        assert sftp.files[remote] == b"original" and deployment.lock not in sftp.folders
        result = json.loads((tmp_path / "recovered/recovery-report.json").read_bytes())
        assert result["restore"] == "PASS" and not result["full_acceptance"]
    else:
        with pytest.raises(SystemExit):
            cli.main(arguments)
        assert adapter._command.call_count == 1 and deployment.lock in sftp.folders
    assert (evidence / "report.json").read_bytes() == b"original business report"


@pytest.mark.parametrize("defect", [None, "foreign_owner", "sql_changed", "backup_changed", "wrong_approval", "uncertain"])
def test_shared_resume_requires_frozen_inputs_and_owned_lock(acceptance, tmp_path, defect):
    from oriana_codegen.validators.stage4_runtime_acceptance.recovery import recovery_evidence_sha256

    deployment, sftp, remote, adapter = _deployment(acceptance, tmp_path, original=b"original",
                                                  sql=[(b"create a", b"drop a")])
    deployment.begin()
    if defect == "uncertain":
        deployment.sql_uncertain = True
        deployment.journal()
    approval = recovery_evidence_sha256(tmp_path)
    if defect == "foreign_owner":
        sftp.files[deployment.lock + "/owner.json"] = b"foreign run"
    elif defect == "sql_changed":
        (tmp_path / "sql-rollback-0.sql").write_bytes(b"changed")
    elif defect == "backup_changed":
        (tmp_path / "xml-backup-0.bin").write_bytes(b"changed")
    elif defect == "wrong_approval":
        approval = "0" * 64
    if defect not in {None, "uncertain"}:
        with pytest.raises(_ProbeFailure):
            RuntimeDeployment.resume(adapter, deployment.inventory, tmp_path, approved_run_id=deployment.run_id,
                                     approved_evidence_sha256=approval)
        assert deployment.lock in sftp.folders and sftp.files[remote] != b"original"
        assert adapter._command.call_count == 1
        return
    resumed = RuntimeDeployment.resume(adapter, deployment.inventory, tmp_path, approved_run_id=deployment.run_id,
                                       approved_evidence_sha256=approval)
    resumed.baselines._query = deployment.baselines._query
    if defect == "uncertain":
        with pytest.raises(_ProbeFailure, match="uncertain"):
            resumed.restore()
        assert resumed.locked and adapter._command.call_count == 1
    else:
        resumed.restore()
        assert not resumed.locked and sftp.files[remote] == b"original"
        assert adapter._command.call_count == 2


def test_deploy_and_restore_keep_separate_safe_journal_errors(acceptance, tmp_path, monkeypatch):
    deployment, _, _, _ = _deployment(acceptance, tmp_path)
    replace = Path.replace

    def denied(path, target):
        if path.name == "deployment-journal.tmp":
            raise PermissionError(13, "private password=secret", str(path))
        return replace(path, target)

    monkeypatch.setattr(Path, "replace", denied)
    with pytest.raises(PermissionError):
        deployment.begin()
    deployment.restore()
    diagnostics = json.loads((tmp_path / "deployment-diagnostics.json").read_bytes())
    assert {item["phase"] for item in diagnostics} == {"deploy", "restore"}
    assert all(item["operation"] == "replace_local_journal" for item in diagnostics)
    assert all(item["path"] == str(tmp_path / "deployment-journal.json") for item in diagnostics)
    assert all(item["errno"] == 13 for item in diagnostics)
    assert "private" not in json.dumps(diagnostics) and "secret" not in json.dumps(diagnostics)
    assert not deployment.locked
    assert deployment.lock not in deployment.sftp.folders
    journal_path = deployment_journal_path(tmp_path)
    assert journal_path.name == "restoration-journal.json"
    assert json.loads(journal_path.read_bytes())["locked"] is False


def test_remote_write_failure_identifies_sql_step_without_exposing_exception(acceptance, tmp_path, monkeypatch):
    deployment, sftp, _, _ = _deployment(acceptance, tmp_path, sql=[(b"create a", b"drop a")])
    open_file = sftp.open

    def denied(path, mode):
        if path.endswith("apply-0.sql"):
            raise PermissionError(13, "private credentials")
        return open_file(path, mode)

    monkeypatch.setattr(sftp, "open", denied)
    with pytest.raises(PermissionError):
        deployment.begin()
    diagnostic = json.loads((tmp_path / "deployment-diagnostics.json").read_bytes())[0]
    assert diagnostic["operation"] == "write_remote_file"
    assert diagnostic["path"].endswith("apply-0.sql")
    assert diagnostic["sql_index"] == 0
    assert "private" not in json.dumps(diagnostic)
    assert not deployment.sql_uncertain


def test_diagnostics_write_failure_preserves_original_error_in_memory(acceptance, tmp_path, monkeypatch):
    deployment, _, _, _ = _deployment(acceptance, tmp_path)
    replace = Path.replace

    def denied(path, target):
        if path.name in {"deployment-journal.tmp", "deployment-diagnostics.tmp"}:
            raise PermissionError(13, "private credentials")
        return replace(path, target)

    monkeypatch.setattr(Path, "replace", denied)
    with pytest.raises(PermissionError):
        deployment.begin()
    assert [item.operation for item in deployment.diagnostics] == ["replace_local_journal", "write_diagnostics"]
    assert all("private" not in item.model_dump_json() for item in deployment.diagnostics)


def test_business_cleanup_sql_names_remain_supported(acceptance, tmp_path):
    deployment, _, _, adapter = _deployment(acceptance, tmp_path)
    deployment.begin()
    deployment._sql(b"DELETE owned fixture", "business-cleanup")
    assert "business-cleanup.sql" in adapter._command.call_args.args[0]
    deployment.restore()
    assert not deployment.locked


def test_preinstalled_mode_rejects_stale_xml_without_changing_it(acceptance, tmp_path):
    deployment, sftp, remote, _ = _deployment(acceptance, tmp_path, original=b"old", deploy=False)
    with pytest.raises(_ProbeFailure, match="Installed XML"):
        deployment.begin()
    deployment.restore()
    assert sftp.files[remote] == b"old"


@pytest.mark.parametrize("sql_auth", ["windows", "sql"])
def test_sql_is_executed_with_exit_code_check_and_restored_in_reverse_order(acceptance, tmp_path, sql_auth):
    acceptance.environment.config.target.sql_auth = sql_auth
    deployment, _, _, adapter = _deployment(
        acceptance, tmp_path, sql=[(b"create a", b"drop a"), (b"create b", b"drop b")],
    )
    deployment.begin()
    deployment.restore()
    commands = [call.args[0] for call in adapter._command.call_args_list]
    assert len(commands) == 4
    assert "apply-0.sql" in commands[0] and "apply-1.sql" in commands[1]
    assert [call.kwargs["input_text"] for call in adapter._command.call_args_list[2:]] == ["drop b", "drop a"]
    assert all("[Console]::In.ReadToEnd() | & sqlcmd" in command for command in commands[2:])
    assert all(" -i " not in command for command in commands[2:])
    assert "-i 'C:\\Oriana\\Test\\XML\\.oriana-codegen-lock\\apply-0.sql'" in commands[0]
    assert all("-i 'C:/" not in command for command in commands)
    assert all("-I -f 65001" in command for command in commands)
    assert all("-b -r 1" in command and "$LASTEXITCODE" in command for command in commands)
    assert all(call.kwargs["use_sql_auth"] == (sql_auth == "sql")
               for call in adapter._command.call_args_list)
    assert all(("-U $sqlCredentials.user" if sql_auth == "sql" else " -E ") in command
               for command in commands)
    assert all(" -P " not in command for command in commands)


def test_native_sql_error_waits_for_process_exit_before_confirming_failure(acceptance, tmp_path):
    executable = shutil.which("powershell.exe")
    if executable is None:
        pytest.skip("Windows PowerShell is required for the native exit-code control")
    from oriana_codegen.validators.stage4_runtime_acceptance.connection import _ps_literal

    deployment, _, _, adapter = _deployment(acceptance, tmp_path, sql=[(b"create a", b"drop a")])
    deployment.begin()
    command = adapter._command.call_args.args[0]
    program = "import sys; sys.stderr.write('synthetic SQL error\\n'); sys.exit(7)"
    command = command.replace("& sqlcmd", f"& {_ps_literal(sys.executable)} -c {_ps_literal(program)}")
    encoded = base64.b64encode(command.encode("utf-16-le")).decode("ascii")
    outcome = subprocess.run(
        [executable, "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
        capture_output=True, text=True, timeout=15,
    )
    assert outcome.returncode == 7
    assert "ORIANA_SQL_EXIT=7" in outcome.stdout
    assert "ORIANA_SQL_APPLIED" not in outcome.stdout


def test_restore_retry_does_not_repeat_completed_sql(acceptance, tmp_path, monkeypatch):
    deployment, sftp, _, adapter = _deployment(
        acceptance, tmp_path, sql=[(b"create a", b"drop a"), (b"create b", b"drop b")],
    )
    deployment.begin()
    remove = sftp.remove
    failures = 0

    def interrupted_remove(path):
        nonlocal failures
        if path == deployment.lock + "/apply-0.sql" and failures < 2:
            failures += 1
            raise OSError("temporary transport failure")
        remove(path)

    monkeypatch.setattr(sftp, "remove", interrupted_remove)
    with pytest.raises(OSError):
        deployment.restore()
    journal = json.loads((tmp_path / "deployment-journal.json").read_bytes())
    assert journal["sql_restored"] == [1, 0]
    assert journal["sql_restore_order"] == []
    assert deployment.locked
    deployment.restore()
    assert adapter._command.call_count == 4
    assert not deployment.locked
    assert deployment.lock not in sftp.folders


@pytest.mark.parametrize("finalize", [False, True])
def test_restore_confirms_delete_after_permission_error_and_releases_lock(acceptance, tmp_path, monkeypatch, finalize):
    deployment, sftp, remote, adapter = _deployment(acceptance, tmp_path)
    deployment.begin()
    remove = sftp.remove

    def delete_then_error(path):
        remove(path)
        if path == remote:
            raise PermissionError("delete acknowledgement failed")

    monkeypatch.setattr(sftp, "remove", delete_then_error)
    if finalize:
        from oriana_codegen.validators.stage4_runtime_acceptance.recovery import finalize_runtime

        result = {"status": "PASS", "cases": [{"id": "AC1", "status": "PASS"}], "checks": {}}
        finalize_runtime(adapter, deployment, deployment.inventory, result, tmp_path)
        assert result["status"] == "PASS" and result["full_acceptance"] is True
        assert result["restore"] == "PASS"
        assert result["checks"]["baseline_restored"] == "PASS"
        assert result["diagnostics"][0]["phase"] == "restore"
    else:
        deployment.restore()
    assert deployment.restore_attempts == 2
    assert remote not in sftp.files
    assert not deployment.locked
    assert deployment.lock not in sftp.folders


def test_restore_confirms_lock_removal_after_permission_error(acceptance, tmp_path, monkeypatch):
    deployment, sftp, _, _ = _deployment(acceptance, tmp_path)
    deployment.begin()
    rmdir = sftp.rmdir

    def remove_then_error(path):
        rmdir(path)
        raise PermissionError("directory acknowledgement failed")

    monkeypatch.setattr(sftp, "rmdir", remove_then_error)
    deployment.restore()
    assert not deployment.locked
    assert deployment.lock not in sftp.folders
    assert json.loads((tmp_path / "deployment-journal.json").read_bytes())["locked"] is False


def test_restore_retry_does_not_overwrite_changed_restored_xml(acceptance, tmp_path, monkeypatch):
    deployment, sftp, remote, _ = _deployment(acceptance, tmp_path, original=b"original")
    deployment.begin()
    monkeypatch.setattr(sftp, "rmdir", MagicMock(side_effect=OSError("temporary transport failure")))
    with pytest.raises(OSError):
        deployment.restore()
    sftp.files[remote] = b"external change"
    with pytest.raises(_ProbeFailure, match="Previously restored XML changed"):
        deployment.restore()
    assert sftp.files[remote] == b"external change"
    assert deployment.locked


def test_uncertain_sql_keeps_lock_and_does_not_blindly_run_rollback(acceptance, tmp_path):
    deployment, sftp, _, adapter = _deployment(acceptance, tmp_path, sql=[(b"create", b"drop")])
    adapter._command.side_effect = TimeoutError()
    with pytest.raises(TimeoutError):
        deployment.begin()
    with pytest.raises(_ProbeFailure, match="uncertain"):
        deployment.restore()
    assert deployment.lock in sftp.folders
    assert adapter._command.call_count == 1


@pytest.mark.parametrize("failure", ["journal", "xml", "rollback_file", "sql_error"])
def test_partial_deploy_rolls_back_sql_despite_file_failures(acceptance, tmp_path, monkeypatch, failure):
    deployment, sftp, remote, adapter = _deployment(
        acceptance, tmp_path, sql=[(b"create a", b"drop a")],
    )
    database = set()

    def execute(command, **kwargs):
        if "apply-0.sql" in command:
            database.add("a")
            if failure == "sql_error":
                raise _ProbeFailure("RUNTIME_REMOTE_COMMAND", "SQL command failed.", remote_exit_code=1, sql_exit_code=1)
        else:
            assert kwargs["input_text"] == "drop a"
            database.remove("a")
        return "ORIANA_SQL_APPLIED"

    adapter._command.side_effect = execute
    replace = Path.replace
    open_file = sftp.open
    remove_file = sftp.remove

    def replace_journal(path, target):
        if failure == "journal" and database and path.name == "deployment-journal.tmp":
            raise PermissionError("private journal failure")
        return replace(path, target)

    def open_remote(path, mode):
        if failure == "rollback_file" and path.endswith("restore-0.sql"):
            raise PermissionError("private rollback upload failure")
        return open_file(path, mode)

    def remove_remote(path):
        if failure == "xml" and path == remote:
            raise PermissionError("private XML failure")
        remove_file(path)

    monkeypatch.setattr(Path, "replace", replace_journal)
    monkeypatch.setattr(sftp, "open", open_remote)
    monkeypatch.setattr(sftp, "remove", remove_remote)
    if failure in {"journal", "sql_error"}:
        with pytest.raises((PermissionError, _ProbeFailure)):
            deployment.begin()
    else:
        deployment.begin()
    assert database == {"a"}
    if failure == "xml":
        with pytest.raises(PermissionError):
            deployment.restore()
        assert deployment.locked
    else:
        deployment.restore()
        assert not deployment.locked
    assert database == set()
    assert deployment.sql_restored == [0]
    assert not deployment.sql_uncertain
    assert adapter._command.call_count == 2


@pytest.mark.parametrize("failure", ["rollback_backup", "before_send", "completed_sql_error"])
def test_only_attempted_sql_is_rolled_back_in_reverse_order(acceptance, tmp_path, monkeypatch, failure):
    deployment, _, _, adapter = _deployment(
        acceptance, tmp_path, sql=[(b"create a", b"drop a"), (b"create b", b"drop b")],
    )
    database = set()
    rollbacks = []

    def execute(command, **kwargs):
        if "apply-" in command:
            name = "b" if "apply-1.sql" in command else "a"
            database.add(name)
            if name == "b":
                raise _ProbeFailure("RUNTIME_REMOTE_COMMAND", "Synthetic SQL error.", sql_exit_code=1)
        else:
            name = kwargs["input_text"].split()[-1]
            database.remove(name)
            rollbacks.append(name)
        return "ORIANA_SQL_APPLIED"

    adapter._command.side_effect = execute
    write_bytes = Path.write_bytes
    replace = Path.replace

    def backup(path, data):
        if failure == "rollback_backup" and path.name == "sql-rollback-1.sql":
            raise PermissionError("Synthetic backup failure")
        return write_bytes(path, data)

    def journal(path, target):
        if failure == "before_send" and path.name == "deployment-journal.tmp" and deployment.sql_attempts == 2:
            raise PermissionError("Synthetic journal failure")
        return replace(path, target)

    monkeypatch.setattr(Path, "write_bytes", backup)
    monkeypatch.setattr(Path, "replace", journal)
    with pytest.raises((PermissionError, _ProbeFailure)):
        deployment.begin()
    assert not deployment.sql_uncertain
    deployment.restore()
    assert not database and not deployment.locked
    assert rollbacks == ({"completed_sql_error": ["b", "a"], "before_send": ["a"], "rollback_backup": []}[failure])


def test_failed_rollback_write_ahead_journals_never_allow_unlogged_sql(acceptance, tmp_path, monkeypatch):
    deployment, _, _, adapter = _deployment(acceptance, tmp_path, sql=[(b"create a", b"drop a")])
    deployment.begin()
    replace = Path.replace

    def denied(path, target):
        if path.name in {"deployment-journal.tmp", "restoration-journal.tmp"}:
            raise PermissionError("Synthetic persistent journal failure")
        return replace(path, target)

    monkeypatch.setattr(Path, "replace", denied)
    with pytest.raises(PermissionError):
        deployment.restore()
    assert deployment.locked and not deployment.sql_uncertain
    assert deployment.sql_restored == []
    assert adapter._command.call_count == 1


@pytest.mark.parametrize("ack", ["", "ORIANA_SQL_APPL", "UNEXPECTED_ACK", "ORIANA_SQL_APPLIED\nUNEXPECTED_ACK"])
@pytest.mark.parametrize("restoring", [False, True])
def test_unexpected_sql_ack_keeps_lock_and_prevents_replay(acceptance, tmp_path, ack, restoring):
    deployment, _, _, adapter = _deployment(acceptance, tmp_path, sql=[(b"create a", b"drop a")])
    if restoring:
        deployment.begin()
    adapter._command.return_value = ack
    with pytest.raises(_ProbeFailure, match="not confirmed"):
        if restoring:
            deployment.restore()
        else:
            deployment.begin()
    assert deployment.locked and deployment.sql_uncertain
    assert deployment.sql_attempts == 1
    assert deployment.sql_restored == []
    journal = json.loads((tmp_path / "deployment-journal.json").read_bytes())
    assert journal["locked"] and journal["sql_uncertain"]
    calls = adapter._command.call_count
    with pytest.raises(_ProbeFailure, match="uncertain"):
        deployment.restore()
    assert adapter._command.call_count == calls == (2 if restoring else 1)


@pytest.mark.parametrize("error", [
    _ProbeFailure("RUNTIME_REMOTE_COMMAND", "Remote shell failed without a SQL exit marker.", remote_exit_code=1),
    TimeoutError(),
])
def test_unconfirmed_remote_failure_keeps_sql_uncertain(acceptance, tmp_path, error):
    deployment, _, _, adapter = _deployment(acceptance, tmp_path, sql=[(b"create a", b"drop a")])
    adapter._command.side_effect = error
    with pytest.raises(type(error)):
        deployment.begin()
    with pytest.raises(_ProbeFailure, match="uncertain"):
        deployment.restore()
    assert deployment.locked and deployment.sql_uncertain
    assert adapter._command.call_count == 1


@pytest.mark.parametrize("error", [
    TimeoutError(), _ProbeFailure("RUNTIME_REMOTE_COMMAND", "Synthetic rollback failure.", sql_exit_code=1),
])
def test_failed_rollback_is_not_blindly_repeated(acceptance, tmp_path, error):
    deployment, _, _, adapter = _deployment(acceptance, tmp_path, sql=[(b"create a", b"drop a")])
    deployment.begin()
    adapter._command.side_effect = error
    with pytest.raises(type(error)):
        deployment.restore()
    assert deployment.locked and deployment.sql_uncertain
    assert deployment.sql_restored == []
    assert adapter._command.call_count == 2
