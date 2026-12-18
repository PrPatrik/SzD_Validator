"""Build evidence gate controls; no SQL build or remote environment is started."""

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from zipfile import ZipFile

import pytest

from oriana_codegen import cli
from oriana_codegen.config import load_settings
from oriana_codegen.validators.dacpac import (
    BuildEvidenceError,
    file_sha256,
    verify_build_manifest,
    write_build_manifest,
)
from oriana_codegen.validators.gate_policy import stage_accepted
from oriana_codegen.validators.inventory import build_inventory
from oriana_codegen.validators.stage3_corporate_validator.corporate_validator import CorporateValidator


@pytest.fixture
def built(tmp_path, monkeypatch):
    package = tmp_path / "package"
    package.mkdir()
    sql = package / "Table_Test.sql"
    sql.write_text("CREATE TABLE dbo.Test (Id int NOT NULL);", encoding="utf-8")
    (package / "BusinessObject_Test.xml").write_text(
        '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject"/>', encoding="utf-8",
    )
    project = tmp_path / "Test.sqlproj"
    project.write_text("<Project/>", encoding="utf-8")
    reference = tmp_path / "platform-reference.bin"
    reference.write_bytes(b"versioned platform reference")
    outputs = tmp_path / "artifacts"
    outputs.mkdir()
    dacpac = outputs / "Test.dacpac"
    with ZipFile(dacpac, "w") as archive:
        archive.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        archive.writestr("DacMetadata.xml", "<DacType/>")
        archive.writestr("model.xml", '<DataSchemaModel xmlns="http://schemas.microsoft.com/sqlserver/dac/Serialization/2012/02"/>')
    manifest_path = tmp_path / "build-result.json"
    inventory = build_inventory(package)
    write_build_manifest(
        manifest_path, inventory, project, [reference], [dacpac],
        ["dotnet", "build", str(project)], 0,
    )
    executable = tmp_path / "Validator.exe"
    executable.write_bytes(b"stub; never executed")
    process = Mock(return_value=SimpleNamespace(
        returncode=0, stdout=b"0 Warning(s)\n0 Error(s)\n", stderr=b"",
    ))
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        process,
    )
    validator = CorporateValidator(
        executable, dacpac_dir=outputs, build_manifest=manifest_path,
        run_root=tmp_path / "runs",
    )
    return SimpleNamespace(
        package=package, sql=sql, project=project, reference=reference, outputs=outputs,
        dacpac=dacpac, manifest=manifest_path, inventory=inventory,
        process=process, validator=validator,
    )


def test_current_successful_build_launches_validator_with_exact_dacpac_directory(built):
    result = built.validator.validate_package(built.package)
    assert result.status == "PASS", result.model_dump_json()
    assert result.metadata["build_evidence"]["verified"]
    assert not result.metadata["coverage_limited"]
    assert stage_accepted(result)
    command = built.process.call_args.args[0]
    assert command[command.index("--dacpac") + 1] == str(built.outputs.resolve())
    report = json.loads((Path(result.metadata["run_dir"]) / "report.json").read_text())
    assert report["result"]["metadata"]["build_evidence"]["build_manifest_sha256"] == file_sha256(built.manifest)


@pytest.mark.parametrize("stage", ["corporate_validator", "evaluation", "full_chain"])
@pytest.mark.parametrize("enabled", [True, False])
def test_cli_runs_dacpac_profile(built, tmp_path, monkeypatch, capsys, stage, enabled):
    settings = replace(
        load_settings(), validator_exe=built.validator.executable, validator_config=None,
        validator_output_file=None, report_file=None, run_runtime_acceptance=False,
        dacpac_enabled=not enabled,
    )
    monkeypatch.setattr(cli, "load_settings", lambda: settings)
    monkeypatch.chdir(tmp_path)
    xsd = tmp_path / "xsd"
    xsd.mkdir()
    (xsd / "BusinessObject.xsd").write_text(
        '<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema" '
        'targetNamespace="http://effector.hu/schema/ns/businessobject">'
        '<xs:element name="BusinessObject"/></xs:schema>', encoding="utf-8",
    )
    if not enabled:
        built.dacpac.write_bytes(b"invalid but ignored")
        built.manifest.write_bytes(b"invalid but ignored")
    exit_code = cli.main([
        "validate", str(built.package), "--stage", stage, "--require-dacpac",
        "--dacpac", str(built.outputs), "--build-manifest", str(built.manifest),
        "--validator-log-root", str(tmp_path / "cli-runs"), "--xsd-dir", str(xsd), "--json",
        "--enable-dacpac" if enabled else "--disable-dacpac",
    ])
    passed = enabled or stage == "corporate_validator"
    assert exit_code == (0 if passed else 1)
    result = json.loads(capsys.readouterr().out)
    assert result["passed"] == passed
    if stage == "corporate_validator":
        assert result["metadata"]["coverage_limited"] != enabled
    built.process.assert_called_once()
    assert ("--dacpac" in built.process.call_args.args[0]) == enabled


@pytest.mark.parametrize("change", [
    "missing_manifest", "no_manifest", "malformed_manifest", "failed_build", "nonzero_exit",
    "missing_dacpac", "corrupt_dacpac", "modified_dacpac", "modified_sql", "extra_sql",
    "modified_project", "missing_project", "modified_reference", "missing_reference",
    "extra_dacpac", "wrong_hash", "duplicate_source", "wrong_project_type",
])
def test_missing_or_changed_build_evidence_blocks_without_process(built, change):
    manifest = json.loads(built.manifest.read_text(encoding="utf-8"))
    if change == "missing_manifest":
        built.manifest.unlink()
    elif change == "no_manifest":
        built.validator.build_manifest = None
    elif change == "malformed_manifest":
        built.manifest.write_text("{", encoding="utf-8")
    elif change == "failed_build":
        manifest["status"] = "FAIL"
    elif change == "nonzero_exit":
        manifest["returncode"] = 1
    elif change == "missing_dacpac":
        built.dacpac.unlink()
    elif change == "corrupt_dacpac":
        built.dacpac.write_bytes(b"not a dacpac")
    elif change == "modified_dacpac":
        with ZipFile(built.dacpac, "a") as archive:
            archive.writestr("new-entry", "modified")
    elif change == "modified_sql":
        built.sql.write_text("CREATE TABLE dbo.Different (Id int);", encoding="utf-8")
    elif change == "extra_sql":
        (built.package / "extra.sql").write_text("SELECT 1;", encoding="utf-8")
    elif change == "modified_project":
        built.project.write_text("<Project Changed='true'/>", encoding="utf-8")
    elif change == "missing_project":
        built.project.unlink()
    elif change == "modified_reference":
        built.reference.write_bytes(b"new platform version")
    elif change == "missing_reference":
        built.reference.unlink()
    elif change == "extra_dacpac":
        (built.outputs / "old.dacpac").write_bytes(built.dacpac.read_bytes())
    elif change == "wrong_hash":
        manifest["dacpacs"][0]["sha256"] = "0" * 64
    elif change == "duplicate_source":
        manifest["sources"].append(manifest["sources"][0])
    else:
        manifest["project"]["file"] = str(built.sql)
        manifest["project"]["sha256"] = file_sha256(built.sql)
    if change in {"failed_build", "nonzero_exit", "wrong_hash", "duplicate_source", "wrong_project_type"}:
        built.manifest.write_text(json.dumps(manifest), encoding="utf-8")
    result = built.validator.validate_package(built.package)
    assert result.status == "BLOCKED", result.model_dump_json()
    assert any(f.rule_id in {
        "CORPORATE_DACPAC_REQUIRED", "CORPORATE_DACPAC_INVALID", "CORPORATE_BUILD_EVIDENCE",
    } for f in result.findings)
    assert not any(f.repairable for f in result.findings)
    built.process.assert_not_called()


def test_build_output_mutation_during_process_invalidates_success(built):
    def run(*args, **kwargs):
        built.project.write_text("modified during validation", encoding="utf-8")
        return SimpleNamespace(returncode=0, stdout=b"0 Error(s)\n", stderr=b"")

    built.process.side_effect = run
    result = built.validator.validate_package(built.package)
    assert result.status == "ERROR"
    assert any(f.rule_id == "CORPORATE_BUILD_CHANGED" for f in result.findings)


def test_structurally_invalid_dacpac_blocks_even_when_manifest_hash_matches(built):
    with ZipFile(built.dacpac, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("DacMetadata.xml", "<DacType/>")
        archive.writestr("model.xml", "<NotADatabaseModel/>")
    data = json.loads(built.manifest.read_text(encoding="utf-8"))
    data["dacpacs"][0]["sha256"] = file_sha256(built.dacpac)
    built.manifest.write_text(json.dumps(data), encoding="utf-8")
    result = built.validator.validate_package(built.package)
    assert result.status == "BLOCKED"
    assert any(f.rule_id == "CORPORATE_DACPAC_INVALID" for f in result.findings)
    built.process.assert_not_called()


def test_limited_corporate_result_skips_runtime_and_never_passes_chain(built, monkeypatch):
    from oriana_codegen.domain.models import ValidationLayer, ValidationResult
    from oriana_codegen.validators import validation_chain
    from oriana_codegen.validators.validation_chain import ValidationChain, ValidationChainConfig

    limited = ValidationResult(
        layer=ValidationLayer.CORPORATE_VALIDATOR, status="PASS",
        metadata={"coverage_limited": True},
    )
    class Schema:
        def __init__(self, *args, **kwargs):
            pass

        def validate_package(self, *args, **kwargs):
            return ValidationResult(layer=ValidationLayer.SCHEMA_CONFORMANCE, status="PASS")

    monkeypatch.setattr(validation_chain, "SchemaConformanceValidator", Schema)
    monkeypatch.setattr(CorporateValidator, "validate_package", lambda *args, **kwargs: limited)
    runtime = Mock()
    chain = ValidationChain(ValidationChainConfig(
        validator_exe=built.validator.executable, run_runtime_acceptance=True,
    ), runtime_runner=runtime)
    results = chain.run(built.package)
    assert results[-1].status == "SKIPPED"
    assert not chain.passed(results)
    runtime.assert_not_called()


def test_manifest_can_use_relative_paths(built):
    data = json.loads(built.manifest.read_text(encoding="utf-8"))
    for item in [data["project"], *data["sources"], *data["references"], *data["dacpacs"]]:
        item["file"] = str(Path(item["file"]).relative_to(built.manifest.parent.resolve()))
    built.manifest.write_text(json.dumps(data), encoding="utf-8")
    assert verify_build_manifest(built.manifest, built.inventory, built.outputs).status == "PASS"


def test_failed_build_cannot_publish_success_evidence(built):
    destination = built.manifest.parent / "failed-result.json"
    with pytest.raises(BuildEvidenceError, match="unsuccessful"):
        write_build_manifest(
            destination, built.inventory, built.project, [], [built.dacpac], ["dotnet", "build"], 1,
        )
    assert not destination.exists()


def test_producer_does_not_replace_an_existing_manifest(built):
    original = built.manifest.read_bytes()
    with pytest.raises(FileExistsError):
        write_build_manifest(
            built.manifest, built.inventory, built.project, [], [built.dacpac], ["dotnet", "build"], 0,
        )
    assert built.manifest.read_bytes() == original
    assert not list(built.manifest.parent.glob("*.tmp"))


def test_explicit_diagnostic_profile_cannot_claim_full_acceptance(built):
    built.validator.dacpac_required = False
    built.validator.build_manifest = None
    result = built.validator.validate_package(built.package)
    assert result.status == "PASS"
    assert result.metadata["coverage_limited"]
    assert not stage_accepted(result)


def test_explicit_manifest_is_verified_even_in_diagnostic_mode(built):
    built.validator.dacpac_required = False
    built.reference.write_bytes(b"changed")
    result = built.validator.validate_package(built.package)
    assert result.status == "BLOCKED"
    built.process.assert_not_called()


@pytest.mark.parametrize("inputs", ["valid", "corrupt", "missing"])
def test_disabled_dacpac_ignores_all_build_inputs(built, inputs, monkeypatch):
    from oriana_codegen.validators.stage3_corporate_validator import corporate_execution

    if inputs == "corrupt":
        built.dacpac.write_bytes(b"not a DACPAC")
        built.manifest.write_bytes(b"not JSON")
    elif inputs == "missing":
        built.dacpac.unlink()
        built.manifest.unlink()
    checks = [
        Mock(side_effect=AssertionError("Disabled DACPAC inputs must not be read"))
        for _ in range(3)
    ]
    for name, check in zip(("_dacpac_hash", "check_dacpac", "verify_build_manifest"), checks, strict=True):
        monkeypatch.setattr(corporate_execution, name, check)
    built.validator.dacpac_enabled = False
    result = built.validator.validate_package(built.package)
    assert result.status == "PASS", result.model_dump_json()
    assert result.metadata["coverage_limited"]
    assert result.metadata["build_evidence"] == {}
    assert result.metadata["dacpac_sha256"] is None
    assert not result.metadata["effective_config"]["dacpac_enabled"]
    assert result.metadata["effective_config"]["dacpac_dir"] is None
    assert not stage_accepted(result)
    built.process.assert_called_once()
    assert "--dacpac" not in built.process.call_args.args[0]
    for check in checks:
        check.assert_not_called()


@pytest.mark.parametrize("enabled", [True, False])
def test_settings_load_dacpac_switch(tmp_path, monkeypatch, enabled):
    monkeypatch.delenv("ORIANA_DACPAC_ENABLED", raising=False)
    env = tmp_path / "local.env"
    env.write_text(f"ORIANA_DACPAC_ENABLED={str(enabled).lower()}\n", encoding="utf-8")
    assert load_settings(env).dacpac_enabled == enabled
    monkeypatch.setenv("ORIANA_DACPAC_ENABLED", str(not enabled).lower())
    assert load_settings(env).dacpac_enabled != enabled


def test_settings_load_build_manifest_and_require_evidence_by_default(tmp_path, monkeypatch):
    monkeypatch.delenv("ORIANA_DACPAC_REQUIRED", raising=False)
    monkeypatch.delenv("ORIANA_SQL_BUILD_MANIFEST", raising=False)
    monkeypatch.delenv("ORIANA_DACPAC_ENABLED", raising=False)
    env = tmp_path / "local.env"
    env.write_text("ORIANA_SQL_BUILD_MANIFEST=build-result.json\n", encoding="utf-8")
    settings = load_settings(env)
    assert settings.dacpac_required
    assert settings.dacpac_enabled
    assert settings.build_manifest.name == "build-result.json"
