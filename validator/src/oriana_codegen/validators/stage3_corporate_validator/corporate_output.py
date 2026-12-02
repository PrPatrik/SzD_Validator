"""Stage 3: parse the observed corporate Validator output and decide its stage status."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from oriana_codegen.domain.models import (
    FindingCategory,
    Severity,
    ValidationFinding,
    ValidationLayer,
    ValidationStatus,
)
from oriana_codegen.validators.inventory import PackageInventory


_SEVERITY_LINE = re.compile(
    r"^\s*(?:##\[(?P<bracket>error|warning)\]|"
    r"(?P<prefix>ERR(?:OR)?|WARN(?:ING)?)\s*:)\s*(?P<body>.*)$",
    re.IGNORECASE,
)
_SUMMARY_LINE = re.compile(r"^\s*(?P<count>\d+)\s+(?P<kind>warning|error)\(s\)\s*$", re.I)
_VERSION_LINE = re.compile(
    r"validator version\s*\((?P<current>[\w.+-]+)\)\s*is not the latest version\s*\((?P<latest>[\w.+-]+)\)",
    re.I,
)
_VERSION_STARTED = re.compile(r"^\s*Validator\s+(?P<version>[\w.+-]+)\s+star(?:t|e)d\.?\s*$", re.I)
_NATIVE_RULE = re.compile(r"^(?P<rule>[A-Za-z][\w.-]*)\s*::\s*(?P<message>.*)$")
_VALIDATION_TERMINATION = re.compile(
    r"\AUnhandled exception\. System\.Exception: Application failed\. See logs for details\.\n"
    r"[ \t]+---> System\.Exception: Validation error\(s\) have been detected\.\n"
    r"[ \t]+at Validator\.Initializer\.Initialize\([^\n]+\n"
    r"(?:[ \t]+at [^\n]+\n)+"
    r"[ \t]+--- End of inner exception stack trace ---\n"
    r"[ \t]+at Program\.<Main>\$\([^\n]+\Z"
)
_MISSING_STORED_PROCEDURE_DACPAC = (
    "Validate method failed on type 'Validator.CommonRules.StoredProcedureExistenceRule'. "
    "NullReferenceException: Dac packages has not been loaded."
)

_INFERRED_RULES = (
    (
        "deleted field must not be listed",
        "BusinessObjectDeletedFieldMustNotBeListedValidatorRule",
        "/BusinessObject/Fields/Field[@name='Deleted']",
        "Remove the system-managed Deleted field from the BusinessObject XML Fields list; keep the backing table contract intact.",
        True,
    ),
    (
        "the 'caption' node is empty",
        "CaptionRequiredRule",
        None,
        "Supply the required caption from the approved specification; do not invent business wording.",
        True,
    ),
    (
        "the 'caption' node is missing",
        "CaptionRequiredRule",
        None,
        "Supply the required caption from the approved specification; do not invent business wording.",
        True,
    ),
    (
        "caption' element is missing",
        "CaptionRequiredRule",
        None,
        "Supply the required caption from the approved specification; do not invent business wording.",
        True,
    ),
    (
        "caption element is missing",
        "CaptionRequiredRule",
        None,
        "Supply the required caption from the approved specification; do not invent business wording.",
        True,
    ),
    (
        "guid' element is missing",
        "GuidRequiredRule",
        None,
        "Add the required identifier using the platform's established GUID convention.",
        True,
    ),
    (
        "guid element is missing",
        "GuidRequiredRule",
        None,
        "Add the required identifier using the platform's established GUID convention.",
        True,
    ),
)


@dataclass
class ParsedValidatorOutput:
    findings: list[ValidationFinding] = field(default_factory=list)
    summary_warning_count: int | None = None
    summary_error_count: int | None = None
    validator_version: str | None = None
    latest_version: str | None = None
    coverage_limited: bool = False
    validation_failure_termination: bool = False
    coverage_reasons: list[str] = field(default_factory=list)
    unclassified_lines: list[str] = field(default_factory=list)


def _artifact_lookup(body: str, inventory: PackageInventory) -> tuple[str | None, str | None, str]:
    candidates = [item for item in inventory.artifacts if body.startswith(f"{item.name}:")]
    if len(candidates) != 1:
        return None, None, body
    artifact = candidates[0]
    return artifact.name, artifact.relative_path, body[len(artifact.name) + 1:].lstrip()


def _location(rule_id: str, root: str | None, message: str) -> str | None:
    if rule_id == "BusinessObjectDeletedFieldMustNotBeListedValidatorRule":
        return "/BusinessObject/Fields/Field[@name='Deleted']"
    if rule_id == "CaptionRequiredRule" and root:
        return f"/{root}/Caption"
    if rule_id == "GuidRequiredRule" and root:
        return f"/{root}/Guid"
    path = re.search(r"(?P<path>/[A-Za-z0-9_./@\[\]='-]+)", message)
    return path.group("path") if path else None


def _parse_finding(body: str, severity: Severity, inventory: PackageInventory) -> ValidationFinding:
    artifact, artifact_path, remaining = _artifact_lookup(body, inventory)
    native_match = _NATIVE_RULE.match(remaining)
    native_rule = native_match.group("rule") if native_match else None
    if native_match:
        classification_message = native_match.group("message")
    else:
        classification_message = remaining

    lower = classification_message.lower()
    inferred = False
    repairable = False
    location = None
    rule_id = native_rule or ""
    suggested_fix: str | None = None
    for marker, inferred_id, inferred_location, fix, can_repair in _INFERRED_RULES:
        if marker in lower:
            rule_id = native_rule or inferred_id
            location = inferred_location
            suggested_fix = fix
            inferred = native_rule is None
            repairable = can_repair and severity == Severity.ERROR and artifact is not None
            break
    if not rule_id:
        rule_id = ("CORPORATE_VALIDATOR_ERROR"
                   if severity == Severity.ERROR else "CORPORATE_VALIDATOR_WARNING")
        inferred = True

    if classification_message == _MISSING_STORED_PROCEDURE_DACPAC:
        rule_id = "StoredProcedureExistenceRule"
        inferred = True
        category = FindingCategory.CONFIGURATION
        repairable = False
        suggested_fix = "Load the DACPAC required by StoredProcedureExistenceRule; do not modify XML."
    elif rule_id == "DatabaseSchemaDacFx":
        category = FindingCategory.CONFIGURATION
        repairable = False
        suggested_fix = "Resolve DACPAC coverage for this validation profile; do not modify XML."
    elif artifact is not None:
        category = FindingCategory.ARTIFACT
    else:
        category = FindingCategory.EXECUTION
        repairable = False

    if location is None:
        root = next((item.root_type for item in inventory.artifacts
                     if item.relative_path == artifact_path), None)
        location = _location(rule_id, root, classification_message)
    if suggested_fix is None:
        if category == FindingCategory.ARTIFACT and severity == Severity.ERROR:
            suggested_fix = "Review this rule against the approved platform requirement before changing the identified artifact."
        elif category == FindingCategory.EXECUTION:
            suggested_fix = "Review the validator diagnostic; no artifact repair is implied without a uniquely identified artifact rule."

    return ValidationFinding(
        layer=ValidationLayer.CORPORATE_VALIDATOR,
        rule_id=rule_id,
        rule_id_inferred=inferred,
        repairable=repairable,
        severity=severity,
        category=category,
        artifact=artifact,
        artifact_path=artifact_path,
        location=location,
        message=body,
        suggested_fix=suggested_fix,
    )


def parse_output(
    stdout: str,
    stderr: str,
    inventory: PackageInventory,
) -> ParsedValidatorOutput:
    """Parse only recognized severity lines; retain unknown output separately."""
    parsed = ParsedValidatorOutput()
    for stream in (stdout, stderr):
        current_severity: Severity | None = None
        current_body: list[str] = []

        def flush() -> None:
            nonlocal current_severity, current_body
            if current_severity is not None and current_body:
                finding = _parse_finding("\n".join(current_body), current_severity, inventory)
                parsed.findings.append(finding)
                if finding.rule_id in {"DatabaseSchemaDacFx", "StoredProcedureExistenceRule"}:
                    parsed.coverage_limited = True
                    parsed.coverage_reasons.append(finding.message)
            current_severity = None
            current_body = []

        for raw_line in stream.splitlines():
            line = raw_line.rstrip("\r")
            summary = _SUMMARY_LINE.match(line)
            if summary:
                flush()
                count = int(summary.group("count"))
                if summary.group("kind").lower() == "warning":
                    parsed.summary_warning_count = count
                else:
                    parsed.summary_error_count = count
                continue

            severity_match = _SEVERITY_LINE.match(line)
            body = severity_match.group("body") if severity_match else line
            version_match = _VERSION_LINE.search(body)
            if version_match:
                flush()
                parsed.validator_version = version_match.group("current")
                parsed.latest_version = version_match.group("latest")
                parsed.findings.append(ValidationFinding(
                    layer=ValidationLayer.CORPORATE_VALIDATOR,
                    rule_id="CORPORATE_VALIDATOR_VERSION_OUTDATED",
                    rule_id_inferred=True,
                    severity=Severity.WARNING,
                    category=FindingCategory.ENVIRONMENT,
                    message=line,
                    suggested_fix="Review validator/XSD version alignment; this warning does not imply an XML repair.",
                ))
                continue

            if severity_match:
                flush()
                severity_text = severity_match.group("bracket") or severity_match.group("prefix")
                current_severity = (
                    Severity.ERROR if severity_text.lower().startswith("err")
                    else Severity.WARNING
                )
                current_body = [body]
                continue

            started_match = _VERSION_STARTED.match(line)
            if started_match:
                flush()
                parsed.validator_version = started_match.group("version")
                continue

            native_match = _NATIVE_RULE.match(line.strip())
            if native_match and native_match.group("rule") == "DatabaseSchemaDacFx":
                flush()
                detail = native_match.group("message")
                if any(marker in detail.lower() for marker in (
                    "loading is disabled", "folder not found", "no dacpac files found"
                )):
                    parsed.coverage_limited = True
                    parsed.coverage_reasons.append(detail)
                if "folder not found" in detail.lower() or "no dacpac files found" in detail.lower():
                    parsed.findings.append(_parse_finding(line.strip(), Severity.WARNING, inventory))
                continue

            stripped = line.strip()
            if stripped.startswith(("INFO:", "DEBUG:")):
                flush()
                continue
            if stripped.startswith("Unhandled exception"):
                flush()
                parsed.findings.append(ValidationFinding(
                    layer=ValidationLayer.CORPORATE_VALIDATOR,
                    rule_id="CORPORATE_VALIDATOR_UNHANDLED_EXCEPTION",
                    severity=Severity.ERROR, category=FindingCategory.EXECUTION,
                    message=line,
                    suggested_fix="Diagnose the validator crash; artifact findings do not prove a complete run.",
                ))
                continue
            if stripped in {"Started", "Finished.", "Validator finished."} or stripped.startswith((
                "Validator ", "Time elapsed ", "at Validator.",
                "at CommandLine.", "at Program.", "--- End of inner exception stack trace ---",
            )):
                flush()
                continue
            if current_severity is not None and stripped:
                current_body.append(line)
            elif stripped:
                parsed.unclassified_lines.append(line)
        flush()
    normalized_stderr = "\n".join(line for line in stderr.splitlines() if line.strip()).strip()
    artifact_error_count = sum(
        finding.severity == Severity.ERROR and finding.category == FindingCategory.ARTIFACT
        for finding in parsed.findings
    )
    if (
        parsed.validator_version == "1.0.0.1"
        and _VALIDATION_TERMINATION.fullmatch(normalized_stderr)
        and "Validator finished." in {line.strip() for line in stdout.splitlines()}
        and artifact_error_count > 0
        and parsed.summary_error_count == artifact_error_count
    ):
        parsed.validation_failure_termination = True
        parsed.findings = [
            finding for finding in parsed.findings
            if finding.rule_id != "CORPORATE_VALIDATOR_UNHANDLED_EXCEPTION"
        ]
    return parsed


def decide_status(
    returncode: int | None,
    findings: list[ValidationFinding],
    *,
    execution_error: bool = False,
    required_coverage_missing: bool = False,
    package_changed: bool = False,
    summary_error_count: int | None = None,
    parsed_error_count: int | None = None,
) -> ValidationStatus:
    """Use process outcome and findings independently; warning-only is never enough for failure."""
    if package_changed or execution_error:
        return ValidationStatus.ERROR
    if required_coverage_missing:
        return ValidationStatus.BLOCKED
    if any(
        finding.severity == Severity.ERROR
        and finding.category in {FindingCategory.CONFIGURATION, FindingCategory.ENVIRONMENT}
        for finding in findings
    ):
        return ValidationStatus.BLOCKED
    if any(
        finding.severity == Severity.ERROR and finding.category == FindingCategory.EXECUTION
        for finding in findings
    ):
        return ValidationStatus.ERROR
    if (summary_error_count is not None and parsed_error_count is not None
            and summary_error_count > parsed_error_count):
        return ValidationStatus.ERROR
    if any(
        finding.severity == Severity.ERROR and finding.category == FindingCategory.ARTIFACT
        for finding in findings
    ):
        return ValidationStatus.FAIL
    if returncode is None or returncode != 0:
        return ValidationStatus.ERROR
    return ValidationStatus.PASS
