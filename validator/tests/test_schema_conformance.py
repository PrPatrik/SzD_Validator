"""Tests for validation against the real Oriana XSD files.

These tests exercise the schema stage independently from static integrity and prove
that both valid and structurally invalid XML are evaluated by the platform schemas.
"""

from dataclasses import replace
from pathlib import Path

import pytest
from lxml import etree

from oriana_codegen.config import load_settings
from oriana_codegen.domain.models import (
    FindingCategory,
    SchemaConformanceMode,
    ValidationLayer,
    ValidationStatus,
)
from oriana_codegen.validators.inventory import build_inventory
from oriana_codegen.validators.stage2_schema_conformance.schema_conformance import (
    SchemaConformanceValidator,
)

XSD_DIR = Path(r"C:\Oriana\szakdoga\xsd")
BASELINE_DIR = Path(r"C:\Oriana\szakdoga\baseline")


def test_schema_rejects_inventory_from_another_package(tmp_path):
    package = tmp_path / "package"
    other = tmp_path / "other"
    package.mkdir()
    other.mkdir()
    (other / "Form_Test.xml").write_text("<Form/>", encoding="utf-8")
    result = SchemaConformanceValidator(XSD_DIR).validate_package(
        package, inventory=build_inventory(other),
    )
    assert result.status == ValidationStatus.BLOCKED
    assert result.findings[0].rule_id == "SCHEMA_INVENTORY_MISMATCH"
    assert result.metadata["xml_checked"] == 0


def test_schema_rejects_stale_inventory_before_validation(tmp_path):
    artifact = tmp_path / "Form_Test.xml"
    artifact.write_text("<Form/>", encoding="utf-8")
    inventory = build_inventory(tmp_path)
    artifact.write_text("<broken", encoding="utf-8")
    result = SchemaConformanceValidator(XSD_DIR).validate_package(tmp_path, inventory=inventory)
    assert result.status == ValidationStatus.BLOCKED
    assert result.findings[0].rule_id == "SCHEMA_PACKAGE_CHANGED"
    assert result.metadata["xml_checked"] == 0

FORM_PATTERN = (
        r"^BusinessObject([a-zA-Z0-9_])+"
        r"(\.([a-zA-Z0-9_])+)?$"
)
def _pattern_validator(tmp_path, data_definition_pattern=None):
        xsd_dir = tmp_path / "xsd"
        xsd_dir.mkdir()
        baseline_dir = tmp_path / "baseline"
        baseline_dir.mkdir()
        definition = (
                f'<xs:pattern value="{data_definition_pattern}" />'
                if data_definition_pattern
                else ""
        )
        xsd = f'''<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"
        targetNamespace="http://effector.hu/schema/ns/form"
        xmlns="http://effector.hu/schema/ns/form" elementFormDefault="qualified">
    <xs:element name="Form">
        <xs:complexType><xs:sequence>
            <xs:element name="BusinessObject">
                <xs:simpleType><xs:restriction base="xs:string">
                    <xs:pattern value="{FORM_PATTERN}" />
                </xs:restriction></xs:simpleType>
            </xs:element>
            <xs:element name="DataDefinition">
                <xs:simpleType><xs:restriction base="xs:string">
                    {definition}
                </xs:restriction></xs:simpleType>
            </xs:element>
        </xs:sequence></xs:complexType>
    </xs:element>
</xs:schema>'''
        xsd_path = xsd_dir / "Form.xsd"
        xsd_path.write_text(xsd, encoding="utf-8")
        evidence = (
                b'<Form xmlns="http://effector.hu/schema/ns/form">'
                b'<BusinessObject>BusinessObjectProject</BusinessObject>'
                b'<DataDefinition>DataDefinitionProject</DataDefinition>'
                b'</Form>'
        )
        evidence_path = baseline_dir / "FormProject.xml"
        evidence_path.write_bytes(evidence)
        return xsd_dir, baseline_dir


def _write_form(package, business_object="BusinessObjectProject",
                                data_definition="DataDefinitionProject"):
        package.mkdir(parents=True, exist_ok=True)
        (package / "Form_Test.xml").write_text(
                f'''<Form xmlns="http://effector.hu/schema/ns/form">
    <BusinessObject>{business_object}</BusinessObject>
    <DataDefinition>{data_definition}</DataDefinition>
</Form>''',
                encoding="utf-8",
        )


def test_local_oriana_xsd_classifies_known_pattern_violation(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "Form_Test.xml").write_text(
        """<Form xmlns=\"http://effector.hu/schema/ns/form\">
  <Caption>Test form</Caption>
    <BusinessObject>BusinessObjectProject</BusinessObject>
    <DataDefinition>DataDefinitionProject</DataDefinition>
</Form>
""",
        encoding="utf-8",
    )

    result = SchemaConformanceValidator(XSD_DIR, BASELINE_DIR).validate_package(package)

    assert result.passed
    assert result.status == ValidationStatus.PASS
    assert [item.rule_id for item in result.findings] == [
        "SCHEMA_XSD_PATTERN_ANCHORS"
    ]
    assert result.metadata["compatibility_accepted"]
    assert not result.metadata["strict_xsd_conformant"]
    finding = result.findings[0]
    assert finding.artifact_path == "Form_Test.xml"
    assert finding.element_path == "/Form/BusinessObject"
    assert finding.error_type == "SCHEMAV_CVC_PATTERN_VALID"
    assert finding.line == 3


def test_missing_required_form_element_fails_real_oriana_xsd(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "Form_Test.xml").write_text(
        """<Form xmlns=\"http://effector.hu/schema/ns/form\">
  <Caption>Test form</Caption>
    <BusinessObject>BusinessObjectProject</BusinessObject>
</Form>
""",
        encoding="utf-8",
    )

    result = SchemaConformanceValidator(XSD_DIR, BASELINE_DIR).validate_package(package)

    assert not result.passed
    assert any(item.rule_id == "SCHEMA_STRUCTURE" for item in result.findings)
    assert any("DataDefinition" in item.message for item in result.findings)


def test_missing_xsd_directory_is_configuration_failure(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "Form_Test.xml").write_text(
        '<Form xmlns="http://effector.hu/schema/ns/form" />', encoding="utf-8"
    )
    baseline = tmp_path / "baseline"
    baseline.mkdir()
    (baseline / "FormProject.xml").write_text(
        '<Form xmlns="http://effector.hu/schema/ns/form">'
        '<BusinessObject>BusinessObjectProject</BusinessObject>'
        '<DataDefinition>DataDefinitionProject</DataDefinition></Form>',
        encoding="utf-8",
    )
    result = SchemaConformanceValidator(
        tmp_path / "missing-xsd", baseline
    ).validate_package(package)

    assert not result.passed
    assert result.status == ValidationStatus.BLOCKED
    assert result.findings[0].rule_id == "SCHEMA_CONFIGURATION"
    assert result.findings[0].category == FindingCategory.CONFIGURATION
    assert "XSD directory" in result.findings[0].message


def test_malformed_xml_is_input_failure_distinct_from_missing_xsd(tmp_path):
    xsd_dir = tmp_path / "xsd"
    xsd_dir.mkdir()
    package = tmp_path / "package"
    package.mkdir()
    (package / "Form_Broken.xml").write_text("<Form>", encoding="utf-8")

    result = SchemaConformanceValidator(xsd_dir).validate_package(package)

    assert result.status == ValidationStatus.FAIL
    assert result.findings[0].category == FindingCategory.INPUT
    assert result.findings[0].rule_id == "SCHEMA_XML_NOT_WELL_FORMED"


def test_malformed_xsd_bundle_is_blocked_configuration(tmp_path):
    xsd_dir = tmp_path / "xsd"
    xsd_dir.mkdir()
    (xsd_dir / "Form.xsd").write_text("<xs:schema", encoding="utf-8")
    package = tmp_path / "package"
    package.mkdir()
    (package / "Form_Test.xml").write_text(
        '<Form xmlns="http://effector.hu/schema/ns/form" />', encoding="utf-8"
    )

    result = SchemaConformanceValidator(xsd_dir).validate_package(package)

    assert result.status == ValidationStatus.BLOCKED
    assert result.findings[0].category == FindingCategory.CONFIGURATION
    assert result.findings[0].rule_id == "SCHEMA_LOAD_ERROR"


@pytest.mark.parametrize("name,expected", [
    ("BusinessObjectProject", ValidationStatus.PASS),
    ("BusinessObject_OEXP_Employee", ValidationStatus.PASS),
    ("BusinessObject_OEXP_Employee.Name", ValidationStatus.PASS),
    ("Wrong_OEXP_Employee", ValidationStatus.FAIL),
    ("BusinessObject_OEXP-Employee", ValidationStatus.FAIL),
    ("BusinessObject", ValidationStatus.FAIL),
])
def test_anchor_defect_without_legacy_exceptions(tmp_path, name, expected):
    xsd_dir, _ = _pattern_validator(tmp_path)
    package = tmp_path / "package"
    _write_form(package, business_object=name)
    result = SchemaConformanceValidator(xsd_dir).validate_package(package)
    assert result.status == expected
    finding = result.findings[0]
    assert finding.rule_id == ("SCHEMA_XSD_PATTERN_ANCHORS" if expected == ValidationStatus.PASS else "SCHEMA_PATTERN")
    if expected == ValidationStatus.FAIL:
        assert "independently of the XSD ^/$ pattern defect" in finding.message


@pytest.mark.parametrize("pattern,value,expected", [
    (r"(^$)|(^Screen[A-Z]+$)", "", True),
    (r"([0-9]+)|(^Component[A-Za-z0-9_]+$)", "Component_Test", True),
    (r"^[^0-9][A-Za-z_]+$", "_Name", True),
    (r"^[^0-9][A-Za-z_]+$", "7Name", False),
    (r"^Name\^\$[A-Z]+$", "Name^$ABC", True),
    (r"^[\^$]+$", "^$", True),
    (r"^\p{L}+$", "Name", True),
    (r"Na^me$", "Name", None),
    (r"Name[A-Z]+", "NameABC", None),
    (r"Name\^\$", "Name^$", None),
])
def test_anchor_pattern_preserves_xsd_regex_semantics(pattern, value, expected):
    from oriana_codegen.validators.stage2_schema_conformance.schema_conformance import (
        SchemaDiagnostic,
        _anchor_pattern_matches,
    )

    diagnostic = SchemaDiagnostic(
        "SCHEMAV_CVC_PATTERN_VALID", "Test pattern", value=value, pattern=pattern,
    )
    assert _anchor_pattern_matches(diagnostic) is expected


def test_anchor_defect_warns_in_compatible_mode_and_fails_in_strict(tmp_path):
    xsd_dir, baseline_dir = _pattern_validator(tmp_path)
    package = tmp_path / "package"
    _write_form(package)

    compatible = SchemaConformanceValidator(
        xsd_dir, baseline_dir
    ).validate_package(package)
    strict = SchemaConformanceValidator(
        xsd_dir,
        baseline_dir,
        mode=SchemaConformanceMode.STRICT,
    ).validate_package(package)

    assert compatible.status == ValidationStatus.PASS
    assert compatible.metadata["compatibility_warning_count"] == 1
    assert compatible.metadata["compatibility_accepted"]
    assert not compatible.metadata["strict_xsd_conformant"]
    assert strict.status == ValidationStatus.FAIL
    assert strict.findings[0].rule_id == "SCHEMA_PATTERN"


def test_anchor_defect_does_not_hide_an_error_on_another_element(tmp_path):
    xsd_dir, baseline_dir = _pattern_validator(
        tmp_path, data_definition_pattern="DataDefinition([a-zA-Z0-9_])+"
    )
    package = tmp_path / "package"
    _write_form(package, data_definition="WrongName")

    result = SchemaConformanceValidator(
        xsd_dir, baseline_dir
    ).validate_package(package)

    assert result.status == ValidationStatus.FAIL
    assert result.metadata["compatibility_warning_count"] == 1
    finding = next(item for item in result.findings if item.severity.value == "error")
    assert finding.element_path == "/Form/DataDefinition"
    assert finding.rule_id == "SCHEMA_PATTERN"


def test_known_anchor_defect_warns_independently_of_baseline_content(tmp_path):
    xsd_dir, baseline_dir = _pattern_validator(tmp_path)
    (baseline_dir / "FormProject.xml").write_text("replaced evidence", encoding="utf-8")
    package = tmp_path / "package"
    _write_form(package)

    result = SchemaConformanceValidator(
        xsd_dir, baseline_dir
    ).validate_package(package)

    assert result.status == ValidationStatus.PASS
    assert result.findings[0].rule_id == "SCHEMA_XSD_PATTERN_ANCHORS"
    assert "Source: Form.xsd" in result.findings[0].message
    assert not result.metadata["strict_xsd_conformant"]


def test_unrelated_bundle_change_does_not_affect_pattern_classification(tmp_path):
    xsd_dir, baseline_dir = _pattern_validator(tmp_path)
    package = tmp_path / "package"
    _write_form(package)
    (xsd_dir / "Dependency.xsd").write_text(
        '<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"/>', encoding="utf-8")
    result = SchemaConformanceValidator(
        xsd_dir, baseline_dir
    ).validate_package(package)
    assert result.status == ValidationStatus.PASS
    assert result.metadata["compatibility_warning_count"] == 1
    assert result.findings[0].rule_id == "SCHEMA_XSD_PATTERN_ANCHORS"


def test_reused_validator_rechecks_schema_without_baseline_dependency(tmp_path):
    xsd_dir, baseline_dir = _pattern_validator(tmp_path)
    package = tmp_path / "package"
    _write_form(package)
    validator = SchemaConformanceValidator(xsd_dir, baseline_dir)
    assert validator.validate_package(package).passed
    evidence = baseline_dir / "FormProject.xml"
    original = evidence.read_bytes()
    evidence.write_bytes(b"changed evidence")
    assert validator.validate_package(package).findings[0].rule_id == "SCHEMA_XSD_PATTERN_ANCHORS"
    evidence.write_bytes(original)
    assert validator.validate_package(package).passed
    (xsd_dir / "Form.xsd").write_text("<broken", encoding="utf-8")
    assert validator.validate_package(package).findings[0].rule_id == "SCHEMA_LOAD_ERROR"


def test_anchor_defect_requires_no_baseline(tmp_path):
    xsd_dir, _ = _pattern_validator(tmp_path)
    package = tmp_path / "package"
    _write_form(package)
    result = SchemaConformanceValidator(xsd_dir).validate_package(package)
    assert result.status == ValidationStatus.PASS
    assert result.findings[0].rule_id == "SCHEMA_XSD_PATTERN_ANCHORS"


def test_known_anchor_warning_allows_corporate_and_runtime_to_execute(tmp_path, monkeypatch):
    from unittest.mock import MagicMock

    from oriana_codegen.domain.models import ValidationResult
    from oriana_codegen.validators import validation_chain

    xsd_dir, baseline_dir = _pattern_validator(tmp_path)
    package = tmp_path / "package"
    _write_form(package)
    validator = SchemaConformanceValidator(xsd_dir)
    monkeypatch.setattr(validation_chain, "SchemaConformanceValidator", lambda *args, **kwargs: validator)
    corporate = MagicMock()
    corporate.validate_package.return_value = ValidationResult(
        layer=ValidationLayer.CORPORATE_VALIDATOR, status=ValidationStatus.PASS,
    )
    monkeypatch.setattr(validation_chain, "CorporateValidator", MagicMock(return_value=corporate))
    runtime = MagicMock(return_value=ValidationResult(
        layer=ValidationLayer.RUNTIME_ACCEPTANCE, status=ValidationStatus.PASS,
    ))
    chain = validation_chain.ValidationChain(validation_chain.ValidationChainConfig(
        xsd_dir=xsd_dir, baseline_dir=baseline_dir,
        validator_exe=tmp_path / "Validator.exe", run_runtime_acceptance=True,
    ), runtime_runner=runtime)
    results = chain.run(package)
    schema = next(result for result in results if result.layer == ValidationLayer.SCHEMA_CONFORMANCE)
    assert schema.status == ValidationStatus.PASS
    assert schema.findings[0].rule_id == "SCHEMA_XSD_PATTERN_ANCHORS"
    corporate.validate_package.assert_called_once()
    runtime.assert_called_once_with(package)


def _write_display_definition(package, business_object="BusinessObject_OEXP_Employee",
                              screen="Screen_OEXP_EmployeeEdit"):
    document = etree.parse(str(BASELINE_DIR / "DisplayDefinition_ODM_Company.xml"))
    namespace = {"d": "http://effector.hu/schema/ns/displaydefinition"}
    document.find("d:ControlPanel/d:Controls/d:Control/d:BusinessObject", namespace).text = business_object
    document.find("d:Links/d:Link/d:Screen", namespace).text = screen
    package.mkdir()
    artifact = package / "DisplayDefinition_Test.xml"
    artifact.write_bytes(etree.tostring(document, encoding="utf-8", xml_declaration=True))
    return artifact


def test_display_reference_compatibility_preserves_strict_validation(tmp_path):
    package = tmp_path / "package"
    _write_display_definition(package)
    compatible = SchemaConformanceValidator(XSD_DIR, BASELINE_DIR).validate_package(package)
    strict = SchemaConformanceValidator(
        XSD_DIR, BASELINE_DIR, mode=SchemaConformanceMode.STRICT,
    ).validate_package(package)

    assert compatible.status == ValidationStatus.PASS
    assert compatible.metadata["compatibility_warning_count"] == 2
    assert compatible.metadata["compatibility_accepted"]
    assert not compatible.metadata["strict_xsd_conformant"]
    assert {finding.element_path for finding in compatible.findings} == {
        "/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject",
        "/DisplayDefinition/Links/Link/Screen",
    }
    assert strict.status == ValidationStatus.FAIL
    assert all(finding.rule_id == "SCHEMA_PATTERN" for finding in strict.findings)


@pytest.mark.parametrize("business_object,screen", [
    ("WrongObject", "Screen_Test"),
    ("BusinessObject", "Screen_Test"),
    ("BusinessObject_Test-extra", "Screen_Test"),
    ("BusinessObject_Test.extra.more", "Screen_Test"),
    ("BusinessObject_Test\n", "Screen_Test"),
    ("BusinessObject_Test", "WrongScreen"),
    ("BusinessObject_Test", "Screen"),
    ("BusinessObject_Test", "Screen_Test-extra"),
    ("BusinessObject_Test", "Screen_Test\n"),
])
def test_display_reference_compatibility_rejects_invalid_names(tmp_path, business_object, screen):
    package = tmp_path / "package"
    _write_display_definition(package, business_object, screen)
    result = SchemaConformanceValidator(XSD_DIR, BASELINE_DIR).validate_package(package)
    assert result.status == ValidationStatus.FAIL
    assert any(finding.rule_id == "SCHEMA_PATTERN" for finding in result.findings)


def test_display_anchor_defect_warns_without_unchanged_evidence(tmp_path):
    package = tmp_path / "package"
    _write_display_definition(package)
    baseline = tmp_path / "baseline"
    baseline.mkdir()
    name = "DisplayDefinition_ODM_Company.xml"
    (baseline / name).write_bytes((BASELINE_DIR / name).read_bytes() + b"\n")
    result = SchemaConformanceValidator(XSD_DIR, baseline).validate_package(package)
    assert result.status == ValidationStatus.PASS
    assert result.metadata["compatibility_warning_count"] == 2
    assert all(finding.rule_id == "SCHEMA_XSD_PATTERN_ANCHORS" for finding in result.findings)


def test_display_reference_compatibility_does_not_hide_structure_errors(tmp_path):
    package = tmp_path / "package"
    artifact = _write_display_definition(package)
    document = etree.parse(str(artifact))
    root = document.getroot()
    root.remove(root.find("{http://effector.hu/schema/ns/displaydefinition}DataDefinition"))
    artifact.write_bytes(etree.tostring(document))
    result = SchemaConformanceValidator(XSD_DIR, BASELINE_DIR).validate_package(package)
    assert result.status == ValidationStatus.FAIL
    assert any(finding.severity.value == "error" for finding in result.findings)


def test_standalone_text_validation_is_independent_of_baseline(tmp_path):
    xsd_dir, baseline_dir = _pattern_validator(tmp_path)
    validator = SchemaConformanceValidator(xsd_dir, baseline_dir)
    evidence = baseline_dir / "FormProject.xml"
    content = evidence.read_bytes()
    assert validator.validate_text("Form_Test", content)[0].rule_id == "SCHEMA_XSD_PATTERN_ANCHORS"
    evidence.write_bytes(b"changed")
    assert validator.validate_text("Form_Test", content)[0].rule_id == "SCHEMA_XSD_PATTERN_ANCHORS"


def test_missing_required_element_is_a_structured_artifact_failure(tmp_path):
    xsd_dir, baseline_dir = _pattern_validator(tmp_path)
    package = tmp_path / "package"
    package.mkdir()
    (package / "Form_Missing.xml").write_text(
        '<Form xmlns="http://effector.hu/schema/ns/form">'
        '<BusinessObject>BusinessObjectProject</BusinessObject></Form>',
        encoding="utf-8",
    )

    result = SchemaConformanceValidator(
        xsd_dir, baseline_dir
    ).validate_package(package)

    assert result.status == ValidationStatus.FAIL
    finding = next(item for item in result.findings if "Missing child element" in item.message)
    assert finding.artifact_path == "Form_Missing.xml"
    assert finding.element_path == "/Form"
    assert finding.line is not None
    assert finding.error_type
    assert "grounded specification" in finding.suggested_fix


def test_non_utf8_xml_is_validated_using_original_declared_encoding(tmp_path):
    xsd_dir = tmp_path / "xsd"
    xsd_dir.mkdir()
    (xsd_dir / "Form.xsd").write_text('''<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"
    targetNamespace="urn:test" xmlns="urn:test" elementFormDefault="qualified">
  <xs:element name="Form"><xs:complexType><xs:sequence>
    <xs:element name="Caption" type="xs:string" />
  </xs:sequence></xs:complexType></xs:element>
</xs:schema>''', encoding="utf-8")
    package = tmp_path / "package"
    package.mkdir()
    (package / "Form_Encoding.xml").write_bytes(
        '<?xml version="1.0" encoding="ISO-8859-1"?>'
        '<Form xmlns="urn:test"><Caption>caf\xe9</Caption></Form>'.encode("iso-8859-1")
    )

    result = SchemaConformanceValidator(xsd_dir).validate_package(package)

    assert result.status == ValidationStatus.PASS
    assert result.metadata["xml_checked"] == 1


def test_every_xml_is_counted_as_checked(tmp_path):
    xsd_dir = tmp_path / "xsd"
    xsd_dir.mkdir()
    (xsd_dir / "Form.xsd").write_text('''<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"
    targetNamespace="urn:test" xmlns="urn:test" elementFormDefault="qualified">
  <xs:element name="Form" type="xs:string" />
</xs:schema>''', encoding="utf-8")
    package = tmp_path / "package"
    package.mkdir()
    for name in ("Form_One", "Form_Two", "Form_Three"):
        (package / f"{name}.xml").write_text('<Form xmlns="urn:test">ok</Form>', encoding="utf-8")

    result = SchemaConformanceValidator(xsd_dir).validate_package(package)

    assert result.status == ValidationStatus.PASS
    assert result.metadata["xml_total"] == 3
    assert result.metadata["xml_checked"] == 3
    assert result.metadata["xml_invalid"] == 0
    assert result.metadata["xml_unprocessed"] == 0


def test_sql_only_package_skips_stage_two_explicitly(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "table.sql").write_text("CREATE TABLE Example (Id int);", encoding="utf-8")

    result = SchemaConformanceValidator(tmp_path / "missing-xsd").validate_package(package)

    assert result.status == ValidationStatus.SKIPPED
    assert result.metadata["xml_total"] == 0
    assert result.metadata["sql_total"] == 1
    assert result.metadata["not_checkable"]


def test_platform_compatible_is_default_and_mode_is_configurable(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    monkeypatch.delenv("ORIANA_SCHEMA_MODE", raising=False)
    monkeypatch.delenv("ORIANA_ALLOW_SQL_ONLY", raising=False)
    env_file.write_text("", encoding="utf-8")

    defaults = load_settings(env_file)
    env_file.write_text(
        "ORIANA_SCHEMA_MODE=strict\nORIANA_ALLOW_SQL_ONLY=true\n",
        encoding="utf-8",
    )
    configured = load_settings(env_file)

    assert defaults.schema_mode == SchemaConformanceMode.PLATFORM_COMPATIBLE
    assert not defaults.allow_sql_only
    assert configured.schema_mode == SchemaConformanceMode.STRICT
    assert configured.allow_sql_only


def test_unexpected_validation_exception_is_error_not_artifact_failure(tmp_path, monkeypatch):
    xsd_dir = tmp_path / "xsd"
    xsd_dir.mkdir()
    (xsd_dir / "Form.xsd").write_text('''<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"
    targetNamespace="urn:test" xmlns="urn:test" elementFormDefault="qualified">
  <xs:element name="Form" type="xs:string" />
</xs:schema>''', encoding="utf-8")
    package = tmp_path / "package"
    package.mkdir()
    (package / "Form_Test.xml").write_text('<Form xmlns="urn:test">ok</Form>', encoding="utf-8")
    validator = SchemaConformanceValidator(xsd_dir)
    monkeypatch.setattr(validator, "_schema_for", lambda root: (_ for _ in ()).throw(RuntimeError("boom")))

    result = validator.validate_package(package)

    assert result.status == ValidationStatus.ERROR
    assert result.findings[0].category == FindingCategory.EXECUTION


def test_unreadable_artifact_is_blocked_without_xml_changes(tmp_path):
    xsd_dir = tmp_path / "xsd"
    xsd_dir.mkdir()
    (xsd_dir / "Form.xsd").write_text('''<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"
    targetNamespace="urn:test" xmlns="urn:test" elementFormDefault="qualified">
  <xs:element name="Form" type="xs:string" />
</xs:schema>''', encoding="utf-8")
    package = tmp_path / "package"
    package.mkdir()
    (package / "Form_Test.xml").write_text('<Form xmlns="urn:test">ok</Form>', encoding="utf-8")
    inventory = build_inventory(package)
    unreadable = replace(inventory.xml_artifacts[0], read_error="access denied")
    inventory = replace(inventory, artifacts=(unreadable,))

    result = SchemaConformanceValidator(xsd_dir).validate_package(package, inventory=inventory)

    assert result.status == ValidationStatus.BLOCKED
    assert result.findings[0].category == FindingCategory.ENVIRONMENT
    assert result.metadata["xml_unprocessed"] == 1


def test_validation_passed_flag_is_derived_from_status():
    from oriana_codegen.domain.models import ValidationLayer, ValidationResult

    result = ValidationResult(
        layer=ValidationLayer.SCHEMA_CONFORMANCE,
        status=ValidationStatus.BLOCKED,
    )

    assert result.passed is False
    assert result.model_dump(mode="json")["passed"] is False


def test_supported_additional_root_types_use_real_xsds(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "Workflows.xml").write_text(
        "<Workflows xmlns=\"http://effector.hu/schema/ns/workflows\" />",
        encoding="utf-8",
    )
    (package / "LastVersions.xml").write_text(
        """<LastVersions xmlns="http://effector.hu/schema/ns/resourcehandler">
  <BusinessObject>1</BusinessObject>
  <Workflow>1</Workflow>
</LastVersions>
""",
        encoding="utf-8",
    )

    result = SchemaConformanceValidator(XSD_DIR, BASELINE_DIR).validate_package(package)

    assert all(item.rule_id != "SCHEMA_UNKNOWN_ROOT" for item in result.findings)
