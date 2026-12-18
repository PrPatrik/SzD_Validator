"""Regression tests for package inventory and static integrity validation.

The tests use small temporary packages and repository fixtures to verify both positive
and negative cases: malformed XML, namespace and reference failures, Deleted handling,
inventory metadata, duplicate artifacts, unsupported roots, and external references.
"""

import json
from pathlib import Path

import pytest

from oriana_codegen.domain.models import FindingCategory, Severity, ValidationStatus
from oriana_codegen.validators.inventory import build_inventory
from oriana_codegen.validators.stage1_static_integrity.static_integrity import validate_package, validate_stage
from oriana_codegen.validators.stage1_static_integrity.static_rules import validate_package as validate_static_rules

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.parametrize("source", ["", " \r\n", "-- only comments", "/* outer /* nested */ still comment */", "-- a\r/* b */"])
def test_sql_empty_or_comment_only_fails(tmp_path, source):
    (tmp_path / "test.sql").write_text(source, encoding="utf-8-sig")
    result = validate_stage(tmp_path)
    assert result.status == ValidationStatus.FAIL
    assert result.findings[0].rule_id == "STATIC_SQL_EMPTY"


@pytest.mark.parametrize("source,count", [
    ("DROP TABLE dbo.T; TRUNCATE TABLE dbo.U; DELETE FROM dbo.T; UPDATE dbo.U SET Value=1;", 4),
    ("-- DROP TABLE T\n/* UPDATE T /* DELETE T */ TRUNCATE TABLE T */ SELECT 'DROP TABLE T; ''DELETE T''', [DROP], \"UPDATE\";", 0),
    ("DELETE FROM T WHERE Id=1; UPDATE T SET Value='WHERE' WHERE Id=2;", 0),
    ("DELETE FROM T WHERE Id=1; DELETE FROM U;", 1),
    ("UPDATE T SET Value=(SELECT Id FROM U WHERE Id=1);", 1),
    ("UPDATE STATISTICS dbo.T; SELECT UPDATE(column_name);", 0),
    ("UPDATE TOP (1) dbo.T SET Value=1;", 1),
    ("CREATE TABLE T (Id int REFERENCES U(Id) ON DELETE CASCADE ON UPDATE NO ACTION);", 0),
    ("GRANT DELETE, UPDATE ON dbo.T TO Someone;", 0),
    ("UPDATE T SET Value=CASE WHEN Id=1 THEN 2 ELSE CASE WHEN Id=2 THEN 3 ELSE 4 END END WHERE Id=1;", 0),
    ("UPDATE T SET Value=CASE WHEN Id=1 THEN 2 ELSE 4 END;", 1),
])
def test_sql_risk_warnings_ignore_comments_literals_and_nested_where(tmp_path, source, count):
    (tmp_path / "test.sql").write_text(source, encoding="utf-8")
    result = validate_stage(tmp_path)
    warnings = [finding for finding in result.findings if finding.rule_id == "STATIC_SQL_DANGEROUS_OPERATION"]
    assert len(warnings) == count
    assert result.status == ValidationStatus.PASS
    assert all(finding.severity == Severity.WARNING and finding.artifact_path == "test.sql" for finding in warnings)
    assert result.metadata["sql_syntax"] == {"mode": "basic_heuristic", "checked": 1, "full_tsql_parser": False}


@pytest.mark.parametrize("source", ["/* unfinished", "SELECT 'unfinished", "SELECT [unfinished", 'SELECT "unfinished'])
def test_sql_unterminated_tokens_fail(tmp_path, source):
    (tmp_path / "test.sql").write_text(source, encoding="utf-8")
    result = validate_stage(tmp_path)
    assert result.status == ValidationStatus.FAIL
    assert result.findings[0].rule_id == "STATIC_SQL_LEXICAL"


@pytest.mark.parametrize("source", ["SELECT (1;", "SELECT 1);", "SELECT FROM dbo.T;", "DELETE FROM T WHERE;", "SELECT"])
def test_basic_sql_syntax_errors_fail(tmp_path, source):
    (tmp_path / "test.sql").write_text(source, encoding="utf-8")
    result = validate_stage(tmp_path)
    assert result.status == ValidationStatus.FAIL
    assert any(finding.rule_id == "STATIC_SQL_SYNTAX" for finding in result.findings)
    assert result.metadata["sql_syntax"]["full_tsql_parser"] is False


@pytest.mark.parametrize("encoding", ["utf-8-sig", "utf-16"])
def test_sql_checks_use_inventory_snapshot_without_changing_sources(tmp_path, encoding):
    path = tmp_path / "test.sql"
    path.write_text("-- first line\nDROP TABLE [T];", encoding=encoding)
    inventory = build_inventory(tmp_path)
    path.write_text("SELECT 1;", encoding=encoding)
    result = validate_stage(tmp_path, inventory=inventory)
    assert result.findings[0].rule_id == "STATIC_SQL_DANGEROUS_OPERATION"
    assert result.findings[0].location == "line 2"
    assert path.read_text(encoding=encoding) == "SELECT 1;"


def test_basic_sql_syntax_error_blocks_later_stages(tmp_path):
    from oriana_codegen.validators.validation_chain import ValidationChain, ValidationChainConfig

    (tmp_path / "test.sql").write_text("SELECT FROM;", encoding="utf-8")
    results = ValidationChain(ValidationChainConfig()).run(tmp_path)
    assert results[0].status == ValidationStatus.FAIL
    assert all(result.status == ValidationStatus.SKIPPED for result in results[2:])


@pytest.mark.parametrize("source", [
    "SELECT 'unbalanced () ) -- /*', [a]]b], \"a\"\"b\";",
    "WITH T AS (SELECT 1 AS Id) SELECT * FROM T WHERE Id IN (SELECT 1);",
    "CREATE PROCEDURE dbo.Test AS BEGIN SELECT GETDATE(); END\nGO\nSELECT 1;",
    "REVOKE SELECT FROM Someone;",
])
def test_basic_sql_syntax_accepts_quoted_delimiters_ctes_and_batches(tmp_path, source):
    (tmp_path / "test.sql").write_text(source, encoding="utf-8")
    assert validate_stage(tmp_path).status == ValidationStatus.PASS


@pytest.mark.parametrize("encoding", ["unknown-encoding", "UTF-32"])
def test_unknown_xml_encoding_returns_a_finding_instead_of_crashing(tmp_path, encoding):
    from oriana_codegen.validators.validation_chain import ValidationChain, ValidationChainConfig

    (tmp_path / "BusinessObject_Test.xml").write_bytes(
        f'<?xml version="1.0" encoding="{encoding}"?><BusinessObject/>'.encode("ascii")
    )
    result = validate_stage(tmp_path)
    assert result.status == ValidationStatus.FAIL
    assert any(f.rule_id == "STATIC_XML_WELL_FORMED" for f in result.findings)
    results = ValidationChain(ValidationChainConfig()).run(tmp_path)
    assert results[0].status == ValidationStatus.FAIL
    assert results[-1].status == ValidationStatus.SKIPPED


@pytest.mark.parametrize("filename,warning", [
    ("EditForm_Test.xml", True), ("Form_Test.xml", False),
])
def test_research_form_filename_convention_is_only_a_warning(tmp_path, filename, warning):
    folder = tmp_path / "EditForm"
    folder.mkdir()
    (folder / filename).write_text(
        '<Form xmlns="http://effector.hu/schema/ns/form"/>', encoding="utf-8")
    result = validate_stage(tmp_path)
    assert result.status == ValidationStatus.PASS
    findings = [f for f in result.findings if f.rule_id == "STATIC_FORM_FILENAME_CONVENTION"]
    assert len(findings) == int(warning)
    assert all(f.severity == Severity.WARNING for f in findings)


def test_valid_package_passes_static_integrity():
    result = validate_package(FIXTURES / "valid")
    assert result.passed
    assert result.findings == []


def test_invalid_package_reports_structured_findings():
    result = validate_package(FIXTURES / "invalid")
    assert not result.passed
    rules = {finding.rule_id for finding in result.findings}
    assert {"STATIC_XML_WELL_FORMED", "STATIC_NAMESPACE", "STATIC_REFERENCE"} <= rules
    assert all(finding.suggested_fix for finding in result.findings)


def test_business_object_does_not_list_system_managed_deleted_field(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "BusinessObject_OEXP_Client.xml").write_text(
        """<BusinessObject xmlns=\"http://effector.hu/schema/ns/businessobject\">
  <DataTable>OEXP_Client</DataTable>
  <UniqueIDColumn>ClientID</UniqueIDColumn>
  <Fields>
    <Field name=\"ClientID\" />
    <Field name=\"Deleted\" />
  </Fields>
</BusinessObject>
""",
        encoding="utf-8",
    )

    result = validate_static_rules(package)

    assert not result.passed
    finding = next(item for item in result.findings
                   if item.rule_id == "STATIC_DELETED_FIELD_LISTED")
    assert finding.location == "BusinessObject/Fields/Field[@name='Deleted']"


def test_business_object_without_deleted_xml_field_passes_static_rules(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "BusinessObject_OEXP_Client.xml").write_text(
        """<BusinessObject xmlns=\"http://effector.hu/schema/ns/businessobject\">
  <DataTable>OEXP_Client</DataTable>
  <UniqueIDColumn>ClientID</UniqueIDColumn>
  <Fields><Field name=\"ClientID\" /></Fields>
</BusinessObject>
""",
        encoding="utf-8",
    )

    result = validate_static_rules(package)

    assert result.passed


def test_inventory_records_platform_folder_and_artifact_metadata(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "Form_Test.xml").write_text(
        '<Form xmlns="http://effector.hu/schema/ns/form" />',
        encoding="utf-8",
    )
    (package / "create_test.sql").write_text("CREATE TABLE Test (Id int);", encoding="utf-8")

    inventory = build_inventory(package)

    form = next(item for item in inventory.artifacts if item.name == "Form_Test")
    sql = next(item for item in inventory.artifacts if item.name == "create_test")
    assert form.root_type == "Form"
    assert form.platform_folder == "EditForm"
    assert form.namespace == "http://effector.hu/schema/ns/form"
    assert sql.platform_folder == "SQL"
    assert form.relative_path == "Form_Test.xml"
    assert form.size_bytes > 0
    assert form.content_hash
    assert inventory.package_hash
    assert form.resource_name == "Form_Test"


def test_inventory_is_a_content_snapshot_and_detects_package_changes(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    artifact_path = package / "BusinessObject_Test.xml"
    artifact_path.write_text(
        '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject" />',
        encoding="utf-8",
    )

    inventory = build_inventory(package)
    original_hash = inventory.package_hash
    original_content = inventory.artifacts[0].content
    artifact_path.write_text(
        '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject"><Guid>1</Guid></BusinessObject>',
        encoding="utf-8",
    )

    assert inventory.artifacts[0].content == original_content
    assert not inventory.matches_current()
    assert build_inventory(package).package_hash != original_hash


def test_duplicate_artifact_names_are_reported(tmp_path):
    package = tmp_path / "package"
    (package / "one").mkdir(parents=True)
    (package / "two").mkdir()
    xml = '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject" />'
    (package / "one" / "BusinessObject_Test.xml").write_text(xml, encoding="utf-8")
    (package / "two" / "BusinessObject_Test.xml").write_text(xml, encoding="utf-8")

    result = validate_package(package)

    assert not result.passed
    assert any(item.rule_id == "STATIC_DUPLICATE_ARTIFACT" for item in result.findings)


def test_unknown_xml_root_is_reported(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "Unknown_Test.xml").write_text(
        '<Unknown xmlns="urn:test" />', encoding="utf-8"
    )

    result = validate_package(package)

    assert not result.passed
    assert any(item.rule_id == "STATIC_UNKNOWN_ROOT" for item in result.findings)


def test_known_external_reference_can_be_allowed(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "Form_Test.xml").write_text(
        """<Form xmlns="http://effector.hu/schema/ns/form">
  <BusinessObject>BusinessObject_Shared</BusinessObject>
</Form>
""",
        encoding="utf-8",
    )

    result = validate_package(package, allowed_external_references={"BusinessObject_Shared"})

    assert result.passed


@pytest.mark.parametrize("kind,rule", [
    ("missing", "INPUT_PACKAGE_NOT_FOUND"),
    ("file", "INPUT_PACKAGE_NOT_DIRECTORY"),
    ("empty", "INPUT_PACKAGE_EMPTY"),
    ("unrelated", "INPUT_PACKAGE_EMPTY"),
])
def test_invalid_package_input_is_rejected(tmp_path, kind, rule):
    package = tmp_path / "package"
    if kind == "file":
        package.write_text("not a directory")
    elif kind != "missing":
        package.mkdir()
        if kind == "unrelated":
            (package / "readme.txt").write_text("no artifacts")
    for validator in (validate_stage, validate_package, validate_static_rules):
        result = validator(package)
        assert result.status == ValidationStatus.FAIL
        assert result.findings[0].rule_id == rule


def test_inventory_from_another_package_is_rejected(tmp_path):
    inventory = build_inventory(FIXTURES / "valid")
    for validator in (validate_package, validate_static_rules):
        result = validator(tmp_path, inventory=inventory)
        assert not result.passed
        assert result.findings[0].rule_id == "INPUT_INVENTORY_MISMATCH"


def test_workflows_and_registry_values_are_not_resource_references(tmp_path):
    (tmp_path / "Workflows.xml").write_text(
        '<Workflows xmlns="http://effector.hu/schema/ns/workflows" />')
    (tmp_path / "ResourceHandler.xml").write_text(
        '<LastVersions xmlns="http://effector.hu/schema/ns/resourcehandler">'
        '<BusinessObject>1</BusinessObject></LastVersions>')
    assert validate_stage(tmp_path).findings == []


@pytest.mark.parametrize("source_type,source,passed", [
    ("XML", "FixedValues", True),
    ("Database", "Database", True),
    ("XML", "Database", False),
    ("Database", "FixedValues", False),
])
def test_combo_source_matches_declared_type(tmp_path, source_type, source, passed):
    (tmp_path / "ComboDefinition_Test.xml").write_text(
        '<ComboDefinition xmlns="http://effector.hu/schema/ns/combodefinition">'
        f'<SourceType>{source_type}</SourceType><Source><{source}/></Source>'
        '</ComboDefinition>')
    assert validate_stage(tmp_path).passed == passed


@pytest.mark.parametrize("target,rule", [
    ("BusinessObject_External", "STATIC_REFERENCE"),
    ("[##Session.Resource##]", "STATIC_REFERENCE_DYNAMIC"),
    ("http_bad_resource", "STATIC_REFERENCE"),
])
def test_unverified_references_warn_without_blocking(tmp_path, target, rule):
    (tmp_path / "Form_Test.xml").write_text(
        '<Form xmlns="http://effector.hu/schema/ns/form">'
        f'<BusinessObject>{target}</BusinessObject></Form>')
    result = validate_stage(tmp_path)
    assert result.passed
    assert result.findings[0].rule_id == rule
    assert result.findings[0].severity == Severity.WARNING


def test_existing_reference_with_wrong_type_blocks_even_if_allowed(tmp_path):
    (tmp_path / "Target.xml").write_text(
        '<Screen xmlns="http://effector.hu/schema/ns/screen"/>')
    (tmp_path / "Form_Test.xml").write_text(
        '<Form xmlns="http://effector.hu/schema/ns/form">'
        '<BusinessObject>Target</BusinessObject></Form>')
    result = validate_stage(tmp_path, allowed_external_references={"Target"})
    assert not result.passed
    assert result.findings[0].rule_id == "STATIC_REFERENCE_TYPE"


def test_screen_and_component_tab_references_are_checked(tmp_path):
    (tmp_path / "Screen_Test.xml").write_text(
        '<Screen xmlns="http://effector.hu/schema/ns/screen">'
        '<Component>Component_Test</Component></Screen>')
    (tmp_path / "Component_Test.xml").write_text(
        '<Component xmlns="http://effector.hu/schema/ns/component">'
        '<Tabs><Tab><ResourceName>Form_External</ResourceName></Tab></Tabs></Component>')
    result = validate_stage(tmp_path)
    assert result.passed
    assert len(result.findings) == 1
    assert result.findings[0].artifact == "Component_Test"
    assert result.findings[0].location == "Tab/ResourceName"


@pytest.mark.parametrize("control_type,warning", [
    ("Button", False), ("Time", False), ("SignaturePad", False),
    ("NewPlatformControl", True),
])
def test_controls_do_not_fail_due_to_incomplete_local_list(tmp_path, control_type, warning):
    (tmp_path / "Form_Test.xml").write_text(
        '<Form xmlns="http://effector.hu/schema/ns/form">'
        f'<Control><Type>{control_type}</Type></Control></Form>')
    result = validate_stage(tmp_path)
    assert result.passed
    assert bool(result.findings) == warning
    assert all(f.severity == Severity.WARNING for f in result.findings)


def test_deleted_rule_only_checks_business_object_fields(tmp_path):
    (tmp_path / "BusinessObject_Test.xml").write_text(
        '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject">'
        '<Other><Field name="Deleted"/></Other></BusinessObject>')
    assert validate_stage(tmp_path).passed


def test_standalone_cli_runs_domain_rules_too(tmp_path, monkeypatch, capsys):
    from dataclasses import replace

    from oriana_codegen import cli
    from oriana_codegen.config import load_settings

    monkeypatch.setattr(cli, "load_settings", lambda: replace(load_settings(), report_file=None))
    (tmp_path / "BusinessObject_Test.xml").write_text(
        '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject">'
        '<Fields><Field name="Deleted"/></Fields></BusinessObject>')
    assert cli.main(["validate", str(tmp_path), "--stage", "static_integrity", "--json"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert any(f["rule_id"] == "STATIC_DELETED_FIELD_LISTED" for f in payload["findings"])


def test_unreadable_artifact_is_environment_block(tmp_path, monkeypatch):
    path = tmp_path / "BusinessObject_Test.xml"
    path.write_text('<BusinessObject/>')
    original = Path.read_bytes

    def read_bytes(self):
        if self == path:
            raise PermissionError("access denied")
        return original(self)

    monkeypatch.setattr(Path, "read_bytes", read_bytes)
    result = validate_stage(tmp_path)
    assert result.status == ValidationStatus.BLOCKED
    assert result.findings[0].category == FindingCategory.ENVIRONMENT
