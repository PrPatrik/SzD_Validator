"""Local runtime preparation must not imply runtime acceptance or cause remote work."""

import hashlib
import json
import socket
import subprocess
from pathlib import Path

import pytest

from oriana_codegen import cli
from oriana_codegen.domain.models import ValidationLayer
from oriana_codegen.validators.gate_policy import results_accepted
from oriana_codegen.validators.inventory import build_inventory
from oriana_codegen.validators.stage4_runtime_acceptance import preflight


def _write_json(path, payload):
    path.write_text(json.dumps(payload), encoding="utf-8")


def _hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def inputs(tmp_path, monkeypatch):
    package = tmp_path / "package"
    package.mkdir()
    (package / "BusinessObject_Test.xml").write_text("<BusinessObject/>", encoding="utf-8")
    specification = tmp_path / "spec.md"
    specification.write_text("AC-1: Name is required.", encoding="utf-8")
    tests = tmp_path / "checks.py"
    tests.write_text("raise RuntimeError('This file must never be executed')", encoding="utf-8")
    browser = tmp_path / "chrome.exe"
    browser.write_bytes(b"browser-presence-test-fixture")
    credentials = tmp_path / "runtime.credentials"
    credentials.write_text(
        "os_user: test-os-user\nos_pass: secret-os-password\n"
        "app_user: test-app-user\napp_pass: secret-app-password\n",
        encoding="utf-8",
    )
    config = {
        "format_version": "1",
        "target": {
            "target_id": "isolated-test",
            "instance": "OrianaSandbox",
            "spa_url": "http://localhost:8090/OrianaSandbox/",
            "xml_root": r"C:\Oriana\OrianaSandbox\XML",
            "sql_database": "OrianaSandbox",
            "ssh_host": "127.0.0.1",
            "ssh_port": 2222,
            "sql_auth": "windows",
        },
        "credentials": {"mode": "file", "file": credentials.name},
        "browser": "chromium",
        "browser_executable": browser.name,
        "timeout_seconds": 120,
    }
    manifest = {
        "format_version": "1",
        "package_hash": build_inventory(package).package_hash,
        "specification": {
            "id": "SPEC-1", "version": "1", "file": specification.name, "sha256": _hash(specification),
        },
        "tests": [
            {"id": "T-1", "criterion_id": "AC-1", "file": tests.name, "sha256": _hash(tests)},
        ],
    }
    config_path, manifest_path = tmp_path / "runtime.json", tmp_path / "tests.json"
    _write_json(config_path, config)
    _write_json(manifest_path, manifest)
    original = preflight.importlib.util.find_spec
    monkeypatch.setattr(
        preflight.importlib.util,
        "find_spec",
        lambda name: object() if name in {"paramiko", "playwright"} else original(name),
    )
    return {
        "package": package,
        "config_path": config_path,
        "manifest_path": manifest_path,
        "config": config,
        "manifest": manifest,
        "credentials": credentials,
        "specification": specification,
        "tests": tests,
        "browser": browser,
    }


def _run(inputs):
    _write_json(inputs["config_path"], inputs["config"])
    _write_json(inputs["manifest_path"], inputs["manifest"])
    return preflight.run_local_preflight(
        inputs["package"], inputs["config_path"], inputs["manifest_path"],
    )


def _rules(result):
    return {finding.rule_id for finding in result.findings}


def test_ready_is_separate_from_runtime_pass_and_performs_no_execution(inputs, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Local preflight attempted network, process, deployment, or stage execution")

    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(subprocess, "run", forbidden)
    monkeypatch.setattr(cli, "ValidationChain", forbidden)
    monkeypatch.setattr(cli, "CorporateValidator", forbidden)
    monkeypatch.setattr(cli, "SchemaConformanceValidator", forbidden)
    monkeypatch.setattr(cli, "validate_static_integrity", forbidden)
    result = _run(inputs)
    assert result.ready
    assert result.status == "READY"
    assert result.scope == "local_runtime_preflight"
    assert not result.runtime_executed
    assert result.findings == []
    assert result.target_id == "isolated-test"
    assert result.tests_checked == 1
    assert result.package_hash == inputs["manifest"]["package_hash"]
    assert result.specification_hash == _hash(inputs["specification"])
    assert result.test_manifest_hash == _hash(inputs["manifest_path"])
    assert result.duration_ms >= 0
    assert not results_accepted([], require_runtime=True)
    assert "passed" not in result.model_dump()


@pytest.mark.parametrize("field,value", [
    ("spa_url", "http://localhost:8090/OtherInstance/"),
    ("spa_url", "http://user:secret@localhost/OrianaSandbox/"),
    ("spa_url", "http://localhost/OrianaSandbox/?token=secret"),
    ("spa_url", "http://localhost/OrianaSandbox/#secret"),
    ("spa_url", "ftp://localhost/OrianaSandbox/"),
    ("spa_url", "http://localhost:invalid/OrianaSandbox/"),
    ("spa_url", "http://localhost:0/OrianaSandbox/"),
    ("spa_url", "http://[invalid/OrianaSandbox/"),
    ("xml_root", r"C:\Oriana\OtherInstance\XML"),
    ("xml_root", r"OrianaSandbox\XML"),
    ("xml_root", r"\\server\share\OrianaSandbox\XML"),
    ("xml_root", r"C:\Oriana\Other\..\OrianaSandbox\XML"),
])
def test_target_mismatch_is_blocked_without_echoing_values(inputs, field, value):
    inputs["config"]["target"][field] = value
    result = _run(inputs)
    assert not result.ready
    assert "RUNTIME_TARGET_MISMATCH" in _rules(result)
    assert "secret" not in result.model_dump_json()


def test_application_and_database_names_can_differ(inputs):
    inputs["config"]["target"].update(
        instance="Betanulo", spa_url="http://localhost/Betanulo/",
        xml_root=r"C:\Oriana\2025.11.-2026.06\Effector\Betanulo\XML",
        sql_database="New",
    )
    result = _run(inputs)
    assert result.ready
    assert result.findings == []


@pytest.mark.parametrize("change", [
    lambda config: config.pop("target"),
    lambda config: config["target"].pop("ssh_host"),
    lambda config: config["target"].update(ssh_port=0),
    lambda config: config["target"].update(ssh_port="22"),
    lambda config: config["target"].update(sql_auth="sql_password"),
    lambda config: config["target"].update(sql_database="   "),
    lambda config: config.update(timeout_seconds=0),
    lambda config: config.update(timeout_seconds=True),
    lambda config: config.update(browser="firefox"),
    lambda config: config.update(format_version="2"),
    lambda config: config.update(unknown_secret_field="secret-value"),
    lambda config: config.update(credentials={"mode": "file"}),
    lambda config: config.update(credentials={"mode": "environment", "file": "ignored"}),
])
def test_invalid_configuration_is_explicit_and_sanitized(inputs, change):
    change(inputs["config"])
    result = _run(inputs)
    assert not result.ready
    assert "RUNTIME_CONFIGURATION" in _rules(result)
    assert "secret-value" not in result.model_dump_json()


@pytest.mark.parametrize("payload", ["{bad secret-json", "[]", '{"format_version":"1"}'])
def test_malformed_config_is_not_an_exception_or_secret_leak(inputs, payload):
    inputs["config_path"].write_text(payload, encoding="utf-8")
    result = preflight.run_local_preflight(
        inputs["package"], inputs["config_path"], inputs["manifest_path"],
    )
    assert "RUNTIME_CONFIGURATION" in _rules(result)
    assert "secret-json" not in result.model_dump_json()


@pytest.mark.parametrize("content", [
    "",
    "os_user: user\nos_pass: secret-password\n",
    "os_user: user\nos_pass: \napp_user: user\napp_pass: secret-password",
    "os_user: user\nos_user: other\nos_pass: secret-password\napp_user: u\napp_pass: p",
])
def test_incomplete_or_duplicate_file_credentials_are_blocked(inputs, content):
    inputs["credentials"].write_text(content, encoding="utf-8")
    result = _run(inputs)
    assert "RUNTIME_CREDENTIALS" in _rules(result)
    assert "secret-password" not in result.model_dump_json()


def test_missing_credentials_are_reported_without_values(inputs):
    inputs["credentials"].unlink()
    assert "RUNTIME_CREDENTIALS" in _rules(_run(inputs))


def test_environment_credentials_use_only_explicit_process_environment(inputs, monkeypatch):
    inputs["config"]["credentials"] = {"mode": "environment"}
    for variable in preflight.CREDENTIAL_VARIABLES.values():
        monkeypatch.delenv(variable, raising=False)
    assert "RUNTIME_CREDENTIALS" in _rules(_run(inputs))
    for variable in preflight.CREDENTIAL_VARIABLES.values():
        monkeypatch.setenv(variable, "secret-environment-value")
    result = _run(inputs)
    assert result.ready
    assert "secret-environment-value" not in result.model_dump_json()


@pytest.mark.parametrize("missing", ["paramiko", "playwright"])
def test_missing_dependency_blocks_without_import_or_install(inputs, monkeypatch, missing):
    monkeypatch.setattr(
        preflight.importlib.util, "find_spec", lambda name: None if name == missing else object(),
    )
    result = _run(inputs)
    assert "RUNTIME_DEPENDENCY" in _rules(result)
    assert any(missing in finding.message for finding in result.findings)


@pytest.mark.parametrize("browser_kind", ["missing", "empty", "directory"])
def test_missing_or_unusable_browser_is_blocked(inputs, browser_kind):
    inputs["browser"].unlink()
    if browser_kind == "empty":
        inputs["browser"].touch()
    elif browser_kind == "directory":
        inputs["browser"].mkdir()
    assert "RUNTIME_BROWSER" in _rules(_run(inputs))


@pytest.mark.parametrize("package_kind", ["missing", "empty", "file", "no-artifacts"])
def test_unusable_package_is_blocked(inputs, tmp_path, package_kind):
    package = tmp_path / "other"
    if package_kind == "file":
        package.write_text("not a directory")
    elif package_kind in {"empty", "no-artifacts"}:
        package.mkdir()
        if package_kind == "no-artifacts":
            (package / "readme.txt").write_text("not an application artifact")
    inputs["package"] = package
    assert "RUNTIME_PACKAGE" in _rules(_run(inputs))


def test_changed_package_specification_and_tests_have_separate_version_errors(inputs):
    (inputs["package"] / "extra.sql").write_text("SELECT 1;", encoding="utf-8")
    inputs["specification"].write_text("Changed spec", encoding="utf-8")
    inputs["tests"].write_text("Changed tests", encoding="utf-8")
    result = _run(inputs)
    assert {
        "RUNTIME_PACKAGE_VERSION", "RUNTIME_SPECIFICATION_VERSION", "RUNTIME_TEST_VERSION",
    } <= _rules(result)


@pytest.mark.parametrize("field", ["specification", "tests"])
def test_missing_referenced_file_is_blocked(inputs, field):
    inputs[field].unlink()
    expected = "RUNTIME_SPECIFICATION_VERSION" if field == "specification" else "RUNTIME_TEST_VERSION"
    assert expected in _rules(_run(inputs))


@pytest.mark.parametrize("change", [
    lambda manifest: manifest.update(tests=[]),
    lambda manifest: manifest.update(format_version="2"),
    lambda manifest: manifest.update(package_hash="not-a-hash"),
    lambda manifest: manifest["specification"].update(version=""),
    lambda manifest: manifest["tests"][0].update(criterion_id=""),
    lambda manifest: manifest["tests"].append(dict(manifest["tests"][0])),
])
def test_invalid_test_manifest_is_blocked(inputs, change):
    change(inputs["manifest"])
    assert "RUNTIME_TEST_MANIFEST" in _rules(_run(inputs))


def test_empty_test_file_is_blocked_even_if_hash_matches(inputs):
    inputs["tests"].write_text("", encoding="utf-8")
    inputs["manifest"]["tests"][0]["sha256"] = _hash(inputs["tests"])
    assert "RUNTIME_TEST_VERSION" in _rules(_run(inputs))


def test_read_errors_are_reported(inputs, monkeypatch):
    original = Path.read_bytes

    def read(path):
        if path == inputs["tests"]:
            raise PermissionError("secret path detail")
        return original(path)

    monkeypatch.setattr(Path, "read_bytes", read)
    result = _run(inputs)
    assert "RUNTIME_TEST_VERSION" in _rules(result)
    assert "secret path detail" not in result.model_dump_json()


def test_unc_input_is_rejected_before_reading(inputs, monkeypatch):
    original = Path.read_bytes

    def read(path):
        if str(path).startswith("\\\\"):
            pytest.fail("UNC file must not be read")
        return original(path)

    monkeypatch.setattr(Path, "read_bytes", read)
    result = preflight.run_local_preflight(
        r"\\server\share\package", r"\\server\share\runtime.json", inputs["manifest_path"],
    )
    assert {"RUNTIME_CONFIGURATION", "RUNTIME_PACKAGE"} <= _rules(result)


def test_cli_reports_local_readiness_without_loading_stage_settings(inputs, monkeypatch, capsys):
    def forbidden():
        pytest.fail("Runtime preflight must not depend on Stage 1–3 .env settings")

    monkeypatch.setattr(cli, "load_settings", forbidden)
    code = cli.main([
        "runtime-preflight", str(inputs["package"]),
        "--config", str(inputs["config_path"]),
        "--test-manifest", str(inputs["manifest_path"]), "--json",
    ])
    payload = json.loads(capsys.readouterr().out)
    assert code == 0
    assert payload["status"] == "READY"
    assert payload["runtime_executed"] is False
    assert "passed" not in payload


def test_cli_failure_is_nonzero_and_human_output_is_explicit(inputs, capsys):
    inputs["credentials"].unlink()
    code = cli.main([
        "runtime-preflight", str(inputs["package"]),
        "--config", str(inputs["config_path"]),
        "--test-manifest", str(inputs["manifest_path"]),
    ])
    output = capsys.readouterr().out
    assert code == 1
    assert "BLOCKED" in output
    assert "runtime not executed" in output
    assert "RUNTIME_CREDENTIALS" in output
    assert "secret-os-password" not in output


def test_cli_requires_explicit_config_and_test_manifest(inputs):
    with pytest.raises(SystemExit) as error:
        cli.main(["runtime-preflight", str(inputs["package"])])
    assert error.value.code == 2


def test_findings_keep_standard_layer_and_categories(inputs):
    inputs["credentials"].unlink()
    result = _run(inputs)
    assert all(finding.layer == ValidationLayer.RUNTIME_ACCEPTANCE for finding in result.findings)
