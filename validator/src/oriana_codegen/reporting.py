"""Render validation results as a file-by-file evaluation report.

The report combines the package inventory with findings from the requested validation
stages. It is intended for human review: every artifact appears in the report, even
when it has no finding, and every finding keeps its stage, rule, location, message,
and suggested fix.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import re

from oriana_codegen.domain.models import ValidationLayer, ValidationResult
from oriana_codegen.validators.inventory import build_inventory
from oriana_codegen.validators.stage4_runtime_acceptance.application_errors import render_application_diagnostics


def _markdown_cell(value: object) -> str:
    return str(value if value is not None else "-").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def allocate_run_paths(package: Path, report_dir: Path, data_root: Path) -> tuple[Path, Path]:
    for root in (report_dir, data_root):
        if root.resolve() == package.resolve() or package.resolve() in root.resolve().parents:
            raise ValueError("Reports and run evidence must stay outside the validated package.")
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", package.name).strip(" .") or "package"
    stem = f"{name}-{datetime.now():%Y%m%d-%H%M}"
    report_dir.mkdir(parents=True, exist_ok=True)
    data_root.mkdir(parents=True, exist_ok=True)
    sequence = 1
    while True:
        run_name = stem if sequence == 1 else f"{stem}-{sequence:02d}"
        directory = data_root / run_name
        report = report_dir / f"{run_name}.md"
        try:
            directory.mkdir()
        except FileExistsError:
            sequence += 1
            continue
        try:
            with report.open("x", encoding="utf-8"):
                pass
        except FileExistsError:
            directory.rmdir()
            sequence += 1
            continue
        except OSError:
            directory.rmdir()
            raise
        return report, directory


def render_markdown_report(
    package_dir: str | Path,
    results: list[ValidationResult],
) -> str:
    """Return a Markdown evaluation report grouped by artifact file."""
    package = Path(package_dir)
    inventory = build_inventory(package)
    validated_hashes = {
        result.run_context.package_hash
        for result in results
        if result.run_context is not None
    }
    validated_hash = next(iter(validated_hashes)) if len(validated_hashes) == 1 else None
    findings_by_artifact: dict[str, list] = defaultdict(list)
    for result in results:
        for finding in result.findings:
            findings_by_artifact[finding.artifact or "(package configuration)"].append(finding)

    lines = [
        "# Oriana Validation Evaluation",
        "",
        f"- Package: `{package}`",
        f"- Validated package SHA-256: `{validated_hash or 'unavailable or inconsistent'}`",
        f"- Current package SHA-256: `{inventory.package_hash}`",
        f"- Artifacts: {len(inventory.artifacts)}",
        f"- XML files: {len(inventory.xml_artifacts)}",
        f"- SQL files: {len(inventory.sql_artifacts)}",
        "",
        "## Stage summary",
        "",
        "| Stage | Result | Findings |",
        "|---|---:|---:|",
    ]
    for result in results:
        lines.append(
            f"| `{result.layer.value}` | **{result.status.value}** | {len(result.findings)} |"
        )

    schema_results = [
        result for result in results
        if result.layer.value == "schema_conformance"
    ]
    if schema_results:
        lines.extend(["", "## Schema coverage", ""])
        for result in schema_results:
            metadata = result.metadata
            lines.extend([
                f"- Mode: `{metadata.get('mode', 'unknown')}`",
                f"- Strictly XSD-conformant: **{'yes' if metadata.get('strict_xsd_conformant') else 'no'}**",
                f"- XSD anchor-pattern warnings: {metadata.get('compatibility_warning_count', 0)}",
                f"- Not checkable: **{'yes' if metadata.get('not_checkable') else 'no'}**",
                f"- XML checked / total: {metadata.get('xml_checked', 0)} / {metadata.get('xml_total', 0)}",
                f"- XML invalid / unprocessed: {metadata.get('xml_invalid', 0)} / {metadata.get('xml_unprocessed', 0)}",
            ])
            if metadata.get("message"):
                lines.append(f"- Note: {metadata['message']}")

    for result in results:
        if result.layer != ValidationLayer.RUNTIME_ACCEPTANCE:
            continue
        metadata = result.metadata
        lines.extend(["", "## Runtime acceptance results", "", f"- Result: **{result.status.value}**"])
        if "full_acceptance" in metadata:
            lines.append(f"- Full acceptance: **{'yes' if metadata['full_acceptance'] else 'no'}**")
        if "restore" in metadata:
            lines.append(f"- Restoration: **{_markdown_cell(metadata['restore'])}**")
        checks = metadata.get("checks", {})
        close = checks.get("connection_close", metadata.get("close"))
        if close is not None:
            lines.append(f"- Connection closure: **{_markdown_cell(close)}**")
        for key in ("recovery_required", "lock_retained"):
            if key in metadata:
                lines.append(f"- {key}: **{'yes' if metadata[key] else 'no'}**")
        if metadata.get("generated_report") or metadata.get("report_file"):
            lines.append(f"- Detailed report: `{metadata.get('generated_report') or metadata['report_file']}`")
        lines.extend(render_application_diagnostics(metadata, _markdown_cell))
        if metadata.get("diagnostics"):
            lines.extend(["", "### Runtime and restoration diagnostics", "",
                          "| Phase | Operation | Exception | Message |", "|---|---|---|---|"])
            for diagnostic in metadata["diagnostics"]:
                lines.append("| " + " | ".join(_markdown_cell(diagnostic.get(key)) for key in
                                              ("phase", "operation", "exception_type", "message")) + " |")
        cases = [
            child for case in metadata.get("cases", []) for child in case.get("cases", [case])
        ]
        if not cases:
            lines.extend(["", "No runtime test cases were reported.", ""])
            continue
        cases = [{
            **case, "status": "PASS" if case.get("status") in {"SMOKE_PASS", "FORM_PASS"}
            else case.get("status", "UNKNOWN"),
        } for case in cases]
        counts = Counter(case.get("status", "UNKNOWN") for case in cases)
        lines.extend([
            "- Cases: " + ", ".join(f"{status}: {count}" for status, count in counts.items()),
            "", "| Criterion | Case | Result | Message |", "|---|---|---|---|",
        ])
        for case in cases:
            message = case.get("message") or "; ".join(
                finding.get("message", "") for finding in case.get("findings", [])
            )
            extra = [
                value["message"] for value in (case.get("evidence_error"), case.get("screenshot_error"))
                if isinstance(value, dict) and value.get("message")
            ]
            if extra:
                message = "; ".join(filter(None, [message, *extra]))
            lines.append("| " + " | ".join(_markdown_cell(value) for value in (
                case.get("criterion_id", "-"), case.get("id", "-"), case.get("status", "-"), message or "-",
            )) + " |")

    lines.extend(["", "## Findings by artifact", ""])
    for artifact in inventory.artifacts:
        findings = findings_by_artifact.get(artifact.name, [])
        lines.extend([
            f"### `{artifact.name}{artifact.extension}`",
            "",
            f"- Path: `{artifact.path}`",
            f"- Root: `{artifact.root_type or '-'}`",
            f"- Namespace: `{artifact.namespace or '-'}`",
            f"- Platform folder: `{artifact.platform_folder or '-'}`",
        ])
        if artifact.parse_error:
            lines.append(f"- Parse error: `{artifact.parse_error}`")
        severities = {finding.severity.value for finding in findings}
        severity = next((level.upper() for level in ("error", "warning") if level in severities), "NONE")
        lines.append(f"- Severity: **{severity}**")
        if not findings:
            lines.extend(["- Result: **no findings**", ""])
            continue
        lines.extend([
            f"- Result: **{len(findings)} finding{'s' if len(findings) != 1 else ''}**",
            "",
            "| Stage | Category | Rule | Location | Message | Suggested fix |",
            "|---|---|---|---|---|---|",
        ])
        for finding in findings:
            location = finding.location or "-"
            fix = finding.suggested_fix or "-"
            message = finding.message.replace("|", "\\|")
            lines.append(
                f"| `{finding.layer.value}` | `{finding.category.value}` "
                f"| `{finding.rule_id}` | `{location}` "
                f"| {message} | {fix} |"
            )
        lines.append("")

    package_findings = findings_by_artifact.get("(package configuration)", [])
    if package_findings:
        lines.extend(["### Package configuration", ""])
        for finding in package_findings:
            lines.append(
                f"- `{finding.layer.value}` / `{finding.rule_id}`: {finding.message} "
                f"Fix: {finding.suggested_fix or '-'}"
            )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
