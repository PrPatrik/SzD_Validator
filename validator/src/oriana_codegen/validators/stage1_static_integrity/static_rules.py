"""Stage 1: run local static rules that complement the package integrity checks.

The module contains inexpensive checks that are specific to the local package shape,
such as the system-managed Deleted field, ComboDefinition source structure, and
supported form control types. It returns the same static-stage result model as the
general package-integrity validator.
"""

from __future__ import annotations

import time
from pathlib import Path

from oriana_codegen.domain.models import (
    Severity,
    FindingCategory,
    ValidationFinding,
    ValidationLayer,
    ValidationResult,
    ValidationStatus,
)
from oriana_codegen.validators.inventory import PackageInventory
from oriana_codegen.validators.stage1_static_integrity.static_integrity import (
    _finding,
    _local,
    prepare_inventory,
)


INPUT_TYPES = {"TextBox", "QueryTextBox", "ComboBox", "Date", "DateTime", "Calendar",
               "CheckBox", "DocumentTextBox", "Label", "SaveButton", "CancelButton",
               "NewObjectButton", "DeleteButton", "Button", "HorizontalRule",
               "InnerComponent", "IFrame", "SignaturePad", "ColorPicker", "Time",
               "DateTimeWithMilliSeconds", "ActionButtonChain", "ComboSearch", "BoolSearch",
               "DateSearch", "DateRange", "TextSearch", "ActionButton", "QuerySearch",
               "TagCloud", "DeleteObjectButton"}
# This is a local recognition list, not an exhaustive platform-version contract.
# Unknown types are warnings; XSD/corporate validation makes the authoritative decision.


def validate_package(
    package_dir: str | Path,
    inventory: PackageInventory | None = None,
) -> ValidationResult:
    started = time.perf_counter()
    package = Path(package_dir)
    findings: list[ValidationFinding] = []

    inventory, error = prepare_inventory(package, inventory)
    if error is not None:
        return error
    for item in inventory.xml_artifacts:
        if item.read_error:
            findings.append(ValidationFinding(
                layer=ValidationLayer.STATIC_INTEGRITY,
                rule_id="STATIC_ARTIFACT_UNREADABLE", severity=Severity.ERROR,
                category=FindingCategory.ENVIRONMENT, artifact=item.name,
                artifact_path=item.relative_path,
                message=f"Artifact could not be read: {item.read_error}",
                suggested_fix="Check file permissions and retry validation.",
            ))
            continue
        if item.root is None:
            continue
        artifact = item.name
        root = item.root
        root_type = item.root_type

        if root_type == "ComboDefinition":
            source_type = next((e.text or "" for e in root if _local(e.tag) == "SourceType"), "").strip()
            source = next((e for e in root if _local(e.tag) == "Source"), None)
            if source_type and source is None:
                findings.append(_finding(
                    "STATIC_COMBO_SOURCE", artifact,
                    "ComboDefinition declares SourceType but has no Source element.",
                    "Add a grounded Source element matching SourceType.",
                    artifact_path=item.relative_path,
                ))
            expected_source = {"Database": "Database", "XML": "FixedValues"}.get(source_type)
            if source is not None and expected_source and (
                len(source) != 1 or _local(source[0].tag) != expected_source
            ):
                findings.append(_finding(
                    "STATIC_COMBO_SOURCE", artifact,
                    f"ComboDefinition SourceType '{source_type}' requires a {expected_source} source.",
                    "Align Source and SourceType.",
                    artifact_path=item.relative_path,
                ))

        if root_type == "BusinessObject":
            deleted_fields = [
                field for fields in root if _local(fields.tag) == "Fields"
                for field in fields if _local(field.tag) == "Field" and field.get("name") == "Deleted"
            ]
            if deleted_fields:
                findings.append(_finding(
                    "STATIC_DELETED_FIELD_LISTED", artifact,
                    "BusinessObject must not list the system-managed Deleted field in Fields.",
                    "Remove the Deleted field from the XML Fields list; require it on the backing database table instead.",
                    "BusinessObject/Fields/Field[@name='Deleted']",
                    item.relative_path,
                ))

        if root_type in {"Form", "Component"}:
            for control in root.iter():
                if _local(control.tag) != "Control":
                    continue
                control_type = next((e.text or "" for e in control if _local(e.tag) == "Type"), "").strip()
                if control_type and control_type not in INPUT_TYPES:
                    findings.append(_finding(
                        "STATIC_CONTROL_TYPE", artifact,
                        f"Control type '{control_type}' is not recognized by the local static rules.",
                        "Verify support against the target platform XSD and corporate validator.",
                        "Control/Type",
                        item.relative_path,
                        severity=Severity.WARNING,
                    ))

    return ValidationResult(
        layer=ValidationLayer.STATIC_INTEGRITY,
        status=ValidationStatus.BLOCKED if any(f.category == FindingCategory.ENVIRONMENT for f in findings)
        else ValidationStatus.FAIL if any(f.severity == Severity.ERROR for f in findings)
        else ValidationStatus.PASS,
        findings=findings,
        duration_ms=(time.perf_counter() - started) * 1000,
        metadata={"package": str(package), "package_hash": inventory.package_hash},
    )
