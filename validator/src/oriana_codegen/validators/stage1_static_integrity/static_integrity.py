"""Stage 1: validate parsing, roots, namespaces, references, and empty files.

This is the fast preflight stage that can run without XSD files, Validator.exe, or a
live Oriana instance. It checks whether the generated package is readable, internally
identifiable, and safe to pass to the later schema and platform validation stages.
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
from oriana_codegen.validators.inventory import (
    PackageInventory,
    ROOT_TO_NAMESPACE,
    build_inventory,
    expected_root_from_name,
)
from oriana_codegen.validators.stage1_static_integrity.sql_checks import (
    check_syntax, dangerous_operations, tokenize_sql,
)

# Only interpret resource references at known XML locations, not registry counters
# or arbitrary elements with the same name.
REFERENCE_PARENTS = {
    "Form": {"BusinessObject", "DataDefinition"},
    "Component": {"BusinessObject", "DataDefinition", "DisplayDefinition", "Form"},
    "DisplayDefinition": {"DataDefinition"},
    "Screen": {"Component"},
    "Tab": {"ResourceName"},
    "Control": {"BusinessObject", "ComboDefinition", "Screen"},
    "Panel": {"Component"},
    "SubTypeList": {"Screen"},
}


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _finding(rule_id: str, artifact: str, message: str, fix: str,
             location: str | None = None,
             artifact_path: str | None = None,
             category: FindingCategory = FindingCategory.ARTIFACT,
             severity: Severity = Severity.ERROR) -> ValidationFinding:
    return ValidationFinding(
        layer=ValidationLayer.STATIC_INTEGRITY,
        rule_id=rule_id,
        severity=severity,
        category=category,
        artifact=artifact,
        artifact_path=artifact_path,
        location=location,
        message=message,
        suggested_fix=fix,
    )


def prepare_inventory(
    package: Path, inventory: PackageInventory | None = None,
) -> tuple[PackageInventory | None, ValidationResult | None]:
    """Shared input preflight for both static check groups."""
    rule = None
    category = FindingCategory.INPUT
    try:
        if not package.exists():
            rule, message = "INPUT_PACKAGE_NOT_FOUND", "Package directory does not exist."
        elif not package.is_dir():
            rule, message = "INPUT_PACKAGE_NOT_DIRECTORY", "Package path is not a directory."
        elif inventory is not None and inventory.package.resolve() != package.resolve():
            rule, message = "INPUT_INVENTORY_MISMATCH", "Inventory belongs to a different package."
        else:
            inventory = inventory or build_inventory(package)
            if not inventory.artifacts:
                rule, message = "INPUT_PACKAGE_EMPTY", "Package contains no XML or SQL artifacts."
    except OSError as exc:
        rule, message = "INPUT_PACKAGE_UNREADABLE", f"Package could not be read: {exc}"
        category = FindingCategory.ENVIRONMENT
    if rule is None:
        return inventory, None
    return inventory, ValidationResult(
        layer=ValidationLayer.STATIC_INTEGRITY,
        status=(ValidationStatus.BLOCKED if category == FindingCategory.ENVIRONMENT
                else ValidationStatus.FAIL),
        findings=[_finding(rule, "", message, "Provide a readable, non-empty package directory.",
                           category=category)],
        metadata={"package": str(package)},
    )


def validate_stage(
    package_dir: str | Path,
    allowed_external_references: set[str] | frozenset[str] | None = None,
    inventory: PackageInventory | None = None,
) -> ValidationResult:
    """Run both static groups for the standalone CLI, using one snapshot."""
    from oriana_codegen.validators.stage1_static_integrity.static_rules import validate_package as validate_rules

    inventory, error = prepare_inventory(Path(package_dir), inventory)
    if error is not None:
        return error
    structural = validate_package(package_dir, allowed_external_references, inventory)
    rules = validate_rules(package_dir, inventory)
    findings = structural.findings + rules.findings
    return ValidationResult(
        layer=ValidationLayer.STATIC_INTEGRITY,
        status=(ValidationStatus.BLOCKED if any(
            result.status == ValidationStatus.BLOCKED for result in (structural, rules)
        ) else ValidationStatus.FAIL if any(f.severity == Severity.ERROR for f in findings)
        else ValidationStatus.PASS),
        findings=findings,
        duration_ms=structural.duration_ms + rules.duration_ms,
        metadata={**structural.metadata, "check_groups": ["structure", "domain_rules"]},
    )


def validate_package(
    package_dir: str | Path,
    allowed_external_references: set[str] | frozenset[str] | None = None,
    inventory: PackageInventory | None = None,
) -> ValidationResult:
    started = time.perf_counter()
    package = Path(package_dir)
    findings: list[ValidationFinding] = []
    sql_syntax = {"mode": "basic_heuristic", "checked": 0, "full_tsql_parser": False}
    inventory, error = prepare_inventory(package, inventory)
    if error is not None:
        return error
    allowed_external = set(allowed_external_references or ())
    artifacts = {
        item.name: item
        for item in inventory.xml_artifacts
        if item.root is not None
    }

    for item in inventory.artifacts:
        name = item.name
        if item.read_error:
            findings.append(_finding(
                "STATIC_ARTIFACT_UNREADABLE", name,
                f"Artifact could not be read: {item.read_error}",
                "Check file permissions and retry validation.",
                artifact_path=item.relative_path,
                category=FindingCategory.ENVIRONMENT,
            ))
            continue
        if item.parse_error:
            findings.append(_finding(
                "STATIC_XML_WELL_FORMED", name,
                f"XML is not well-formed: {item.parse_error}",
                "Fix the XML syntax before continuing.",
                artifact_path=item.relative_path,
                category=FindingCategory.INPUT,
            ))
            continue

        if item.extension == ".sql":
            encoding = "utf-16" if item.content.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
            try:
                source = item.content.decode(encoding)
                tokens = tokenize_sql(source)
            except (UnicodeError, ValueError) as exc:
                findings.append(_finding(
                    "STATIC_SQL_LEXICAL", name, str(exc),
                    "Fix SQL encoding, unterminated comments or quoted text.",
                    artifact_path=item.relative_path,
                ))
                continue
            if not tokens:
                findings.append(_finding(
                    "STATIC_SQL_EMPTY", name, "SQL artifact is empty or contains only comments.",
                    "Provide executable SQL content or remove the artifact.",
                    artifact_path=item.relative_path,
                ))
                continue
            for operation, position in dangerous_operations(tokens):
                findings.append(_finding(
                    "STATIC_SQL_DANGEROUS_OPERATION", name,
                    f"Potentially destructive SQL operation: {operation}.",
                    "Review the operation and its scope before building or deploying; no SQL was executed.",
                    location=f"line {source.count(chr(10), 0, position) + 1}",
                    artifact_path=item.relative_path, severity=Severity.WARNING,
                ))
            syntax_errors = check_syntax(source)
            sql_syntax["checked"] += 1
            for line, column, message in syntax_errors:
                findings.append(_finding(
                    "STATIC_SQL_SYNTAX", name, message,
                    "Fix this basic SQL syntax error; full T-SQL validation still requires the SQL build.",
                    location=f"line {line}, column {column}", artifact_path=item.relative_path,
                ))
            continue

        local_root = item.root_type
        if local_root not in ROOT_TO_NAMESPACE:
            findings.append(_finding(
                "STATIC_UNKNOWN_ROOT", name,
                f"Unsupported XML root element <{local_root}>.",
                "Use a supported Oriana artifact root.",
                artifact_path=item.relative_path,
            ))
            continue
        expected_namespace = ROOT_TO_NAMESPACE.get(local_root)
        if expected_namespace and item.namespace != expected_namespace:
            findings.append(_finding(
                "STATIC_NAMESPACE", name,
                f"Root <{local_root}> uses namespace '{item.namespace}'; "
                f"expected '{expected_namespace}'.",
                "Use the platform namespace for the artifact root.",
                artifact_path=item.relative_path,
            ))

        expected_root = expected_root_from_name(name)
        if local_root == "Form" and name.startswith("EditForm_"):
            findings.append(_finding(
                "STATIC_FORM_FILENAME_CONVENTION", name,
                "The research runtime target rejected the EditForm_ filename prefix; "
                "its Form resources use the Form_ prefix.",
                "Verify the target convention; if renaming to Form_, update resource references too. "
                "The XML/EditForm directory name can remain unchanged.",
                artifact_path=item.relative_path,
                severity=Severity.WARNING,
            ))
        if expected_root and local_root != expected_root:
            findings.append(_finding(
                "STATIC_ROOT_FILENAME", name,
                f"Filename implies <{expected_root}> but XML root is <{local_root}>.",
                "Align the filename prefix and XML root element.",
                artifact_path=item.relative_path,
            ))

    for name, items in inventory.by_name.items():
        if len(items) > 1:
            findings.append(_finding(
                "STATIC_DUPLICATE_ARTIFACT", name,
                f"Artifact name '{name}' occurs {len(items)} times in the package.",
                "Keep exactly one XML or SQL artifact for each artifact name.",
                artifact_path=items[0].relative_path,
            ))

    for name, item in artifacts.items():
        if item.root_type in {"LastVersions", "Workflows"}:
            continue
        for parent in item.root.iter():
            reference_tags = REFERENCE_PARENTS.get(_local(parent.tag), set())
            for element in parent:
                reference_tag = _local(element.tag)
                if reference_tag not in reference_tags or len(element):
                    continue
                target = (element.text or "").strip()
                if not target:
                    continue  # Required/empty elements are checked by XSD.
                # Tabs can host several display types; infer only an attested filename prefix.
                expected_type = (expected_root_from_name(target)
                                 if reference_tag == "ResourceName" else reference_tag)
                location = f"{_local(parent.tag)}/{reference_tag}"
                if "[##" in target:
                    findings.append(_finding(
                        "STATIC_REFERENCE_DYNAMIC", name,
                        f"Dynamic reference '{target}' cannot be resolved statically.",
                        "Verify the resolved resource during platform validation.",
                        location, item.relative_path, severity=Severity.WARNING,
                    ))
                elif target in artifacts:
                    if expected_type and artifacts[target].root_type != expected_type:
                        findings.append(_finding(
                            "STATIC_REFERENCE_TYPE", name,
                            f"Reference '{target}' expects {expected_type}, but points to "
                            f"{artifacts[target].root_type}.",
                            "Use a resource of the expected artifact type.", location, item.relative_path,
                        ))
                else:
                    allowed = target in allowed_external
                    findings.append(_finding(
                        "STATIC_REFERENCE_ALLOWED" if allowed else "STATIC_REFERENCE", name,
                        f"External reference '{target}' is "
                        + ("allowed by configuration but not verified." if allowed
                           else "not present in this package; target availability is unverified."),
                        "Verify the resource in the target environment or correct the reference.",
                        location, item.relative_path, severity=Severity.WARNING,
                    ))

    return ValidationResult(
        layer=ValidationLayer.STATIC_INTEGRITY,
            status=(ValidationStatus.BLOCKED
                if any(f.category == FindingCategory.ENVIRONMENT for f in findings)
                else ValidationStatus.FAIL
                if any(f.severity == Severity.ERROR for f in findings)
                else ValidationStatus.PASS),
        findings=findings,
        duration_ms=(time.perf_counter() - started) * 1000,
        metadata={
            "package": str(package),
            "package_hash": inventory.package_hash,
            "xml_count": len(inventory.xml_artifacts),
            "sql_count": len(inventory.sql_artifacts),
            "sql_scope": "content, heuristic risk and basic syntax checks only; no full T-SQL parsing, execution or XML-SQL contracts",
            "sql_syntax": sql_syntax,
            "artifact_names": sorted(item.name for item in inventory.artifacts),
            "artifacts": [
                {
                    "name": item.name,
                    "resource_name": item.resource_name,
                    "path": item.relative_path,
                    "size_bytes": item.size_bytes,
                    "content_hash": item.content_hash,
                    "artifact_type": item.artifact_type,
                    "extension": item.extension,
                    "root_type": item.root_type,
                    "namespace": item.namespace,
                    "platform_folder": item.platform_folder,
                    "parse_error": item.parse_error,
                    "read_error": item.read_error,
                }
                for item in inventory.artifacts
            ],
        },
    )
