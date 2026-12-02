"""Stage 2: validate original XML bytes against the selected Oriana XSD profile."""

from __future__ import annotations

import hashlib
import re
import time
from dataclasses import dataclass
from pathlib import Path

from lxml import etree

from oriana_codegen.domain.models import (
    FindingCategory,
    SchemaConformanceMode,
    Severity,
    ValidationFinding,
    ValidationLayer,
    ValidationResult,
    ValidationStatus,

)
from oriana_codegen.validators.inventory import ArtifactInfo, PackageInventory, build_inventory


ROOT_TO_XSD = {
    "Form": "Form.xsd",
    "BusinessObject": "BusinessObject.xsd",
    "DataDefinition": "DataDefinition.xsd",
    "ComboDefinition": "ComboDefinition.xsd",
    "DisplayDefinition": "DisplayDefinition.xsd",
    "Screen": "Screen.xsd",
    "Component": "Component.xsd",
    "Workflow": "Workflow.xsd",
    "Fragment": "Fragment.xsd",
    "FragmentList": "FragmentList.xsd",
    "Profile": "Profile.xsd",
    "Chart": "Chart.xsd",
    "DocumentStoreSettings": "DocumentStoreSettings.xsd",
    "MinorMenu": "MinorMenu.xsd",
    "LastVersions": "ResourceHandler.xsd",
    "Workflows": "Workflows.xsd",
}


@dataclass(frozen=True)
class SchemaDiagnostic:
    error_type: str
    message: str
    element_path: str | None = None
    line: int | None = None
    column: int | None = None
    value: str | None = None
    pattern: str | None = None


def schema_bundle_hash(xsd_dir: str | Path | None) -> str | None:
    if xsd_dir is None:
        return None
    directory = Path(xsd_dir)
    if not directory.is_dir():
        return None
    digest = hashlib.sha256()
    try:
        for path in sorted(directory.rglob("*.xsd")):
            digest.update(path.relative_to(directory).as_posix().encode("utf-8"))
            digest.update(b"\0")
            digest.update(hashlib.sha256(path.read_bytes()).digest())
            digest.update(b"\n")
    except OSError:
        return None
    return digest.hexdigest()


def _parser() -> etree.XMLParser:
    return etree.XMLParser(recover=False, resolve_entities=False, no_network=True)


def _local(tag: str) -> str:
    return etree.QName(tag).localname


def _element_path(document: etree._Element, error_path: str | None) -> str | None:
    if not error_path:
        return None
    try:
        nodes = document.xpath(error_path)
    except etree.XPathError:
        return None
    if not nodes or not isinstance(nodes[0], etree._Element):
        return None
    names = [_local(node.tag) for node in nodes[0].iterancestors()]
    names.reverse()
    names.append(_local(nodes[0].tag))
    return "/" + "/".join(names)


def _diagnostic(document: etree._Element, entry: etree._LogEntry) -> SchemaDiagnostic:
    value_match = re.search(
        r"The value '(?P<value>.*)' is not accepted by the pattern '(?P<pattern>.*)'\.$",
        entry.message,
    )
    return SchemaDiagnostic(
        error_type=entry.type_name,
        message=entry.message,
        element_path=_element_path(document, entry.path),
        line=entry.line or None,
        column=entry.column or None,
        value=value_match.group("value") if value_match else None,
        pattern=value_match.group("pattern") if value_match else None,
    )


def _anchor_pattern_matches(diagnostic: SchemaDiagnostic) -> bool | None:
    if (diagnostic.error_type != "SCHEMAV_CVC_PATTERN_VALID"
            or diagnostic.pattern is None or diagnostic.value is None):
        return None
    pattern = []
    removed = set()
    escaped = False
    class_depth = 0
    for index, character in enumerate(diagnostic.pattern):
        if escaped:
            pattern.append(character)
            escaped = False
        elif character == "\\":
            pattern.append(character)
            escaped = True
        elif character == "[":
            class_depth += 1
            pattern.append(character)
        elif character == "]" and class_depth:
            class_depth -= 1
            pattern.append(character)
        elif not class_depth and character in "^$":
            if character == "^" and index and diagnostic.pattern[index - 1] not in "(|":
                return None
            if character == "$" and index + 1 < len(diagnostic.pattern) and diagnostic.pattern[index + 1] not in ")|":
                return None
            removed.add(character)
        else:
            pattern.append(character)
    if removed != {"^", "$"}:
        return None
    namespace = "http://www.w3.org/2001/XMLSchema"
    definition = etree.Element(f"{{{namespace}}}schema", nsmap={"xs": namespace})
    element = etree.SubElement(definition, f"{{{namespace}}}element", name="Value")
    simple_type = etree.SubElement(element, f"{{{namespace}}}simpleType")
    restriction = etree.SubElement(simple_type, f"{{{namespace}}}restriction", base="xs:string")
    etree.SubElement(restriction, f"{{{namespace}}}pattern", value="".join(pattern))
    value = etree.Element("Value")
    value.text = diagnostic.value
    try:
        return etree.XMLSchema(definition).validate(value)
    except etree.XMLSchemaError:
        return None


def _rule_id(error_type: str, message: str) -> str:
    if error_type.startswith("XML_SYNTAX"):
        return "SCHEMA_XML_NOT_WELL_FORMED"
    if error_type == "SCHEMAV_CVC_PATTERN_VALID":
        return "SCHEMA_PATTERN"
    if "no matching global declaration" in message.lower() or "namespace" in message.lower():
        return "SCHEMA_NAMESPACE"
    return "SCHEMA_STRUCTURE"


def _syntax_diagnostic(exc: etree.XMLSyntaxError) -> SchemaDiagnostic:
    entry = exc.error_log.last_error
    return SchemaDiagnostic(
        error_type=entry.type_name if entry else "XML_SYNTAX_ERROR",
        message=entry.message if entry else str(exc),
        line=entry.line if entry and entry.line else None,
        column=entry.column if entry and entry.column else None,
    )


class SchemaConformanceValidator:
    """Validate original XML and classify literal XSD anchor defects by mode."""

    def __init__(
        self,
        xsd_dir: str | Path | None,
        baseline_dir: str | Path | None = None,
        mode: SchemaConformanceMode = SchemaConformanceMode.PLATFORM_COMPATIBLE,
    ):
        self.xsd_dir = Path(xsd_dir) if xsd_dir is not None else None
        self.baseline_dir = Path(baseline_dir) if baseline_dir else None
        self.mode = SchemaConformanceMode(mode)
        self._schemas: dict[str, etree.XMLSchema] = {}
        self._bundle_hash: str | None = None

    def _begin_run(self) -> None:
        """Schemas belong to one run, including standalone validate_text calls."""
        self._schemas.clear()
        self._bundle_hash = schema_bundle_hash(self.xsd_dir)

    def _schema_for(self, root: str) -> etree.XMLSchema:
        filename = ROOT_TO_XSD.get(root)
        if filename is None:
            raise KeyError(f"no XSD mapped for root <{root}>")
        if self.xsd_dir is None:
            raise FileNotFoundError("XSD directory is not configured.")
        if filename not in self._schemas:
            path = self.xsd_dir / filename
            if not path.is_file():
                raise FileNotFoundError(f"XSD not found: {path}")
            self._schemas[filename] = etree.XMLSchema(etree.parse(str(path), _parser()))
        return self._schemas[filename]

    def _parse_xml(self, content: bytes) -> etree._Element:
        return etree.fromstring(content, _parser())

    @staticmethod
    def _finding(
        artifact_name: str,
        artifact_path: str,
        diagnostic: SchemaDiagnostic,
        severity: Severity,
        category: FindingCategory,
        rule_id: str,
        message: str | None = None,
        suggested_fix: str | None = None,
    ) -> ValidationFinding:
        return ValidationFinding(
            layer=ValidationLayer.SCHEMA_CONFORMANCE,
            rule_id=rule_id,
            severity=severity,
            category=category,
            artifact=artifact_name,
            artifact_path=artifact_path,
            location=diagnostic.element_path,
            element_path=diagnostic.element_path,
            error_type=diagnostic.error_type,
            line=diagnostic.line,
            column=diagnostic.column,
            message=message or diagnostic.message,
            suggested_fix=suggested_fix,
        )

    def _diagnostic_findings(
        self,
        name: str,
        artifact_path: str,
        root: str,
        document: etree._Element,
        schema: etree.XMLSchema,
    ) -> list[ValidationFinding]:
        findings: list[ValidationFinding] = []
        for entry in list(schema.error_log):
            diagnostic = _diagnostic(document, entry)
            anchor_match = _anchor_pattern_matches(diagnostic)
            if anchor_match is True and self.mode == SchemaConformanceMode.PLATFORM_COMPATIBLE:
                findings.append(self._finding(
                    name, artifact_path, diagnostic, Severity.WARNING,
                    FindingCategory.ARTIFACT, "SCHEMA_XSD_PATTERN_ANCHORS",
                    message=(f"Known XSD resource-name pattern defect: {diagnostic.message} "
                             f"Source: {ROOT_TO_XSD.get(root, root)}, element {diagnostic.element_path}, "
                             f"pattern {diagnostic.pattern!r}. XSD treats ^ and $ as literal characters; "
                             "the value matches the intended resource-name pattern. "
                             "This warning does not mean strict XSD conformance."),
                    suggested_fix="Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation.",
                ))
                continue
            rule_id = _rule_id(diagnostic.error_type, diagnostic.message)
            category = FindingCategory.ARTIFACT
            if "Missing child element" in diagnostic.message:
                fix = "Check the grounded specification before adding the schema-required child; do not invent its business value."
            elif rule_id == "SCHEMA_PATTERN":
                fix = "Correct the value only after confirming the intended value in the grounded specification."
                if anchor_match is True:
                    fix = "Strict mode preserves the original XSD pattern; review its literal ^/$ characters or use platform-compatible mode."
                elif anchor_match is False:
                    diagnostic = SchemaDiagnostic(
                        error_type=diagnostic.error_type,
                        message=(diagnostic.message + " The name also fails the intended format "
                                 "independently of the XSD ^/$ pattern defect."),
                        element_path=diagnostic.element_path, line=diagnostic.line,
                        column=diagnostic.column, value=diagnostic.value, pattern=diagnostic.pattern,
                    )
            else:
                fix = "Inspect the element path and XSD diagnostic; change XML only when the intended structure is grounded."
            findings.append(self._finding(
                name,
                artifact_path,
                diagnostic,
                Severity.ERROR,
                category,
                rule_id,
                suggested_fix=fix,
            ))
        return findings

    def validate_text(
        self,
        name: str,
        text: str | bytes,
        artifact_path: str | None = None,
    ) -> list[ValidationFinding]:
        """Validate XML text/bytes; bytes preserve the declared XML encoding."""
        self._begin_run()
        content = text if isinstance(text, bytes) else text.encode("utf-8")
        location = artifact_path or name
        try:
            document = self._parse_xml(content)
        except etree.XMLSyntaxError as exc:
            return [self._finding(
                name, location, _syntax_diagnostic(exc), Severity.ERROR,
                FindingCategory.INPUT, "SCHEMA_XML_NOT_WELL_FORMED",
                suggested_fix="Correct the XML syntax at the reported location; do not add business content based on this parser error.",
            )]
        root = _local(document.tag)
        if root not in ROOT_TO_XSD:
            diagnostic = SchemaDiagnostic(
                "SCHEMA_ROOT_UNMAPPED", f"No XSD mapped for root <{root}>.", f"/{root}"
            )
            return [self._finding(
                name, location, diagnostic, Severity.ERROR,
                FindingCategory.ARTIFACT, "SCHEMA_UNKNOWN_ROOT",
                suggested_fix="Use a supported root or explicitly map its platform schema.",
            )]
        try:
            schema = self._schema_for(root)
        except (OSError, etree.XMLSyntaxError, etree.XMLSchemaParseError) as exc:
            entry = getattr(getattr(exc, "error_log", None), "last_error", None)
            diagnostic = SchemaDiagnostic(
                entry.type_name if entry else type(exc).__name__,
                f"Required XSD could not be loaded: {exc}",
                line=entry.line if entry and entry.line else None,
                column=entry.column if entry and entry.column else None,
            )
            return [self._finding(
                name, location, diagnostic, Severity.ERROR,
                FindingCategory.CONFIGURATION,
                "SCHEMA_FILE_MISSING" if isinstance(exc, FileNotFoundError) else "SCHEMA_LOAD_ERROR",
                suggested_fix="Restore or configure the matching XSD bundle; do not edit candidate XML.",
            )]
        schema.validate(document)
        return self._diagnostic_findings(
            name, location, root, document, schema
        )

    def validate_package(
        self,
        package_dir: str | Path,
        inventory: PackageInventory | None = None,
    ) -> ValidationResult:
        started = time.perf_counter()
        self._begin_run()
        package = Path(package_dir)
        inventory = inventory or build_inventory(package)
        xml_artifacts = inventory.xml_artifacts
        metadata: dict[str, object] = {
            "package": str(package),
            "package_hash": inventory.package_hash,
            "xsd_dir": str(self.xsd_dir) if self.xsd_dir else None,
            "schema_bundle_hash": self._bundle_hash,
            "baseline_dir": str(self.baseline_dir) if self.baseline_dir else None,
            "mode": self.mode.value,
            "xml_total": len(xml_artifacts),
            "xml_checked": 0,
            "xml_invalid": 0,
            "compatibility_warning_count": 0,
            "xml_unprocessed": 0,
            "sql_total": len(inventory.sql_artifacts),
            "strict_xsd_conformant": False,
            "compatibility_accepted": False,
            "not_checkable": False,
        }
        try:
            if inventory.package.resolve() != package.resolve():
                rule, message = "SCHEMA_INVENTORY_MISMATCH", "Inventory belongs to a different package."
            elif not inventory.matches_current():
                rule, message = "SCHEMA_PACKAGE_CHANGED", "Package differs from the inventory snapshot."
            else:
                rule, message = None, ""
        except OSError as exc:
            rule, message = "SCHEMA_PACKAGE_UNREADABLE", f"Package identity could not be checked: {exc}"
        if rule is not None:
            metadata["not_checkable"] = True
            metadata["xml_unprocessed"] = len(xml_artifacts)
            return ValidationResult(
                layer=ValidationLayer.SCHEMA_CONFORMANCE,
                status=ValidationStatus.BLOCKED,
                findings=[ValidationFinding(
                    layer=ValidationLayer.SCHEMA_CONFORMANCE,
                    rule_id=rule, severity=Severity.ERROR, category=FindingCategory.INPUT,
                    message=message, suggested_fix="Rebuild the inventory and rerun validation for the exact package.",
                )],
                metadata=metadata,
                duration_ms=(time.perf_counter() - started) * 1000,
            )
        if not xml_artifacts:
            metadata["reason_code"] = "NO_XML_ARTIFACTS"
            metadata["not_checkable"] = True
            metadata["message"] = "Stage 2 skipped: package contains no XML artifacts."
            return ValidationResult(
                layer=ValidationLayer.SCHEMA_CONFORMANCE,
                status=ValidationStatus.SKIPPED,
                duration_ms=(time.perf_counter() - started) * 1000,
                metadata=metadata,
            )

        try:
            return self._validate_inventory(xml_artifacts, metadata, started)
        except Exception as exc:
            finding = ValidationFinding(
                layer=ValidationLayer.SCHEMA_CONFORMANCE,
                rule_id="SCHEMA_EXECUTION_ERROR",
                severity=Severity.ERROR,
                category=FindingCategory.EXECUTION,
                error_type=type(exc).__name__,
                message=f"Unexpected Stage 2 execution error: {exc}",
                suggested_fix="Diagnose the validator or schema runtime; do not modify XML based on an incomplete run.",
            )
            metadata["xml_unprocessed"] = len(xml_artifacts)
            metadata["not_checkable"] = True
            return ValidationResult(
                layer=ValidationLayer.SCHEMA_CONFORMANCE,
                status=ValidationStatus.ERROR,
                findings=[finding],
                duration_ms=(time.perf_counter() - started) * 1000,
                metadata=metadata,
            )

    def _validate_inventory(
        self,
        xml_artifacts: tuple[ArtifactInfo, ...],
        metadata: dict[str, object],
        started: float,
    ) -> ValidationResult:
        findings: list[ValidationFinding] = []
        invalid_paths: set[str] = set()
        unprocessed_paths: set[str] = set()
        parsed: list[tuple[ArtifactInfo, str, etree._Element]] = []

        for item in xml_artifacts:
            if item.read_error:
                findings.append(ValidationFinding(
                    layer=ValidationLayer.SCHEMA_CONFORMANCE,
                    rule_id="SCHEMA_ARTIFACT_UNREADABLE",
                    severity=Severity.ERROR,
                    category=FindingCategory.ENVIRONMENT,
                    artifact=item.name,
                    artifact_path=item.relative_path,
                    error_type="ARTIFACT_READ_ERROR",
                    message=f"XML artifact could not be read: {item.read_error}",
                    suggested_fix="Resolve the file access problem and rerun Stage 2; do not edit XML content.",
                ))
                unprocessed_paths.add(item.relative_path)
                continue
            try:
                document = self._parse_xml(item.content)
            except etree.XMLSyntaxError as exc:
                findings.append(self._finding(
                    item.name, item.relative_path, _syntax_diagnostic(exc),
                    Severity.ERROR, FindingCategory.INPUT,
                    "SCHEMA_XML_NOT_WELL_FORMED",
                    suggested_fix="Correct the XML syntax at the reported location; do not add business content based on this parser error.",
                ))
                invalid_paths.add(item.relative_path)
                unprocessed_paths.add(item.relative_path)
                continue
            root = _local(document.tag)
            if root not in ROOT_TO_XSD:
                diagnostic = SchemaDiagnostic(
                    "SCHEMA_ROOT_UNMAPPED",
                    f"No XSD mapped for root <{root}>.",
                    f"/{root}",
                )
                findings.append(self._finding(
                    item.name, item.relative_path, diagnostic,
                    Severity.ERROR, FindingCategory.ARTIFACT,
                    "SCHEMA_UNKNOWN_ROOT",
                    suggested_fix="Use a supported root or explicitly map its platform schema.",
                ))
                invalid_paths.add(item.relative_path)
                unprocessed_paths.add(item.relative_path)
                continue
            parsed.append((item, root, document))

        roots = sorted({root for _, root, _ in parsed})
        schemas: dict[str, etree.XMLSchema] = {}
        blocked_roots: set[str] = set()
        if self.xsd_dir is None or not self.xsd_dir.is_dir():
            findings.append(ValidationFinding(
                layer=ValidationLayer.SCHEMA_CONFORMANCE,
                rule_id="SCHEMA_CONFIGURATION",
                severity=Severity.ERROR,
                category=FindingCategory.CONFIGURATION,
                error_type="SCHEMA_DIRECTORY_MISSING",
                message=("Oriana XSD directory is not configured."
                         if self.xsd_dir is None
                         else f"Oriana XSD directory was not found: {self.xsd_dir}"),
                suggested_fix="Configure the matching platform XSD bundle; do not edit XML while the schema is unavailable.",
            ))
            blocked_roots.update(roots)
        else:
            for root in roots:
                try:
                    schemas[root] = self._schema_for(root)
                except (OSError, etree.XMLSyntaxError, etree.XMLSchemaParseError) as exc:
                    filename = ROOT_TO_XSD[root]
                    entry = getattr(getattr(exc, "error_log", None), "last_error", None)
                    error_type = entry.type_name if entry else type(exc).__name__
                    findings.append(ValidationFinding(
                        layer=ValidationLayer.SCHEMA_CONFORMANCE,
                        rule_id="SCHEMA_FILE_MISSING" if isinstance(exc, FileNotFoundError) else "SCHEMA_LOAD_ERROR",
                        severity=Severity.ERROR,
                        category=FindingCategory.CONFIGURATION,
                        artifact=filename,
                        artifact_path=filename,
                        error_type=error_type,
                        line=entry.line if entry and entry.line else None,
                        column=entry.column if entry and entry.column else None,
                        message=f"Required XSD could not be loaded: {exc}",
                        suggested_fix="Restore or configure the matching XSD bundle; do not edit candidate XML.",
                    ))
                    blocked_roots.add(root)

        for item, root, document in parsed:
            if root in blocked_roots:
                unprocessed_paths.add(item.relative_path)
                continue
            schema = schemas[root]
            try:
                is_valid = schema.validate(document)
            except Exception as exc:
                findings.append(ValidationFinding(
                    layer=ValidationLayer.SCHEMA_CONFORMANCE,
                    rule_id="SCHEMA_EXECUTION_ERROR",
                    severity=Severity.ERROR,
                    category=FindingCategory.EXECUTION,
                    artifact=item.name,
                    artifact_path=item.relative_path,
                    error_type=type(exc).__name__,
                    message=f"XSD validation execution failed: {exc}",
                    suggested_fix="Diagnose the schema runtime; do not make speculative XML changes.",
                ))
                unprocessed_paths.add(item.relative_path)
                continue
            metadata["xml_checked"] = int(metadata["xml_checked"]) + 1
            if is_valid:
                continue
            file_invalid = False
            for finding in self._diagnostic_findings(
                item.name, item.relative_path, root, document, schema
            ):
                findings.append(finding)
                if finding.severity == Severity.ERROR:
                    file_invalid = True
            if file_invalid:
                invalid_paths.add(item.relative_path)

        metadata["xml_invalid"] = len(invalid_paths)
        metadata["compatibility_warning_count"] = sum(
            finding.rule_id == "SCHEMA_XSD_PATTERN_ANCHORS"
            for finding in findings
        )
        metadata["xml_unprocessed"] = len(unprocessed_paths)
        has_blocker = any(finding.category in {
            FindingCategory.CONFIGURATION, FindingCategory.ENVIRONMENT
        } for finding in findings)
        has_execution_error = any(
            finding.category == FindingCategory.EXECUTION for finding in findings
        )
        has_validation_error = any(finding.severity == Severity.ERROR for finding in findings)
        if has_execution_error:
            status = ValidationStatus.ERROR
        elif has_blocker:
            status = ValidationStatus.BLOCKED
        elif has_validation_error:
            status = ValidationStatus.FAIL
        else:
            status = ValidationStatus.PASS
        metadata["strict_xsd_conformant"] = (
            status == ValidationStatus.PASS
            and metadata["compatibility_warning_count"] == 0
            and metadata["xml_checked"] == metadata["xml_total"]
        )
        metadata["compatibility_accepted"] = (
            status == ValidationStatus.PASS
            and metadata["compatibility_warning_count"] > 0
        )
        metadata["not_checkable"] = status in {
            ValidationStatus.BLOCKED, ValidationStatus.ERROR
        }
        return ValidationResult(
            layer=ValidationLayer.SCHEMA_CONFORMANCE,
            status=status,
            findings=findings,
            duration_ms=(time.perf_counter() - started) * 1000,
            metadata=metadata,
        )
