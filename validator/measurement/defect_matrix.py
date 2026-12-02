"""Layer-wise detection-accuracy micro-benchmark for Stages 1-3.

Each probe builds a minimal "positive" package that must trigger one rule_id, and a
"negative" package that must not. Running the real validator against both yields a
TP/FN/TN/FP observation per rule; with one sample per class, per-row metrics are
0/1, not statistical estimates. Stage 3 only runs against a configured, local
Validator.exe (skipped otherwise). Stage 4 (live runtime acceptance) is out of
scope and needs a separate measurement.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from oriana_codegen.config import load_settings
from oriana_codegen.validators.inventory import build_inventory
from oriana_codegen.validators.stage1_static_integrity.static_integrity import validate_stage
from oriana_codegen.validators.stage2_schema_conformance.schema_conformance import SchemaConformanceValidator
from oriana_codegen.validators.stage3_corporate_validator.corporate_validator import CorporateValidator

Files = dict[str, str]



@dataclass
class Probe:
    layer: str
    rule_id: str
    description: str
    positive: Files
    negative: Files
    blocking: bool
    extra_kwargs: dict = field(default_factory=dict)


def _write(root: Path, files: Files) -> None:
    for name, content in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


FORM_NS = "http://effector.hu/schema/ns/form"
BO_NS = "http://effector.hu/schema/ns/businessobject"
COMBO_NS = "http://effector.hu/schema/ns/combodefinition"
SCREEN_NS = "http://effector.hu/schema/ns/screen"

VALID_BO = (
    f'<BusinessObject xmlns="{BO_NS}"><DataTable>OEXP_Test</DataTable>'
    '<UniqueIDColumn>Id</UniqueIDColumn><Fields><Field name="Id" /></Fields></BusinessObject>'
)
VALID_FORM = (
    f'<Form xmlns="{FORM_NS}"><Caption>Test form</Caption>'
    "<DataDefinition>DataDefinition_Test</DataDefinition>"
    "<BusinessObject>BusinessObjectProject</BusinessObject></Form>"
)

STAGE1_PROBES: list[Probe] = [
    Probe("static_integrity", "STATIC_XML_WELL_FORMED", "Malformed XML is not well-formed",
          {"BusinessObject_Test.xml": "<BusinessObject"}, {"BusinessObject_Test.xml": VALID_BO}, True),
    Probe("static_integrity", "STATIC_UNKNOWN_ROOT", "Root element outside the supported set",
          {"Unknown_Test.xml": '<Unknown xmlns="urn:test" />'}, {"BusinessObject_Test.xml": VALID_BO}, True),
    Probe("static_integrity", "STATIC_NAMESPACE", "Known root element with the wrong namespace",
          {"BusinessObject_Test.xml": (
              '<BusinessObject xmlns="urn:wrong"><DataTable>OEXP_Test</DataTable>'
              '<UniqueIDColumn>Id</UniqueIDColumn><Fields><Field name="Id" /></Fields></BusinessObject>'
          )}, {"BusinessObject_Test.xml": VALID_BO}, True),
    Probe("static_integrity", "STATIC_ROOT_FILENAME", "Filename prefix implies a different root element",
          {"BusinessObject_Test.xml": f'<Form xmlns="{FORM_NS}"><Caption>x</Caption></Form>'},
          {"BusinessObject_Test.xml": VALID_BO}, True),
    Probe("static_integrity", "STATIC_DUPLICATE_ARTIFACT", "Same artifact name in two package locations",
          {"one/BusinessObject_Test.xml": VALID_BO, "two/BusinessObject_Test.xml": VALID_BO},
          {"BusinessObject_Test.xml": VALID_BO}, True),
    Probe("static_integrity", "STATIC_REFERENCE", "Unresolved external BusinessObject reference",
          {"Form_Test.xml": f'<Form xmlns="{FORM_NS}"><BusinessObject>BusinessObject_External</BusinessObject></Form>'},
          {"Form_Test.xml": f'<Form xmlns="{FORM_NS}"><BusinessObject>BusinessObject_Test</BusinessObject></Form>',
           "BusinessObject_Test.xml": VALID_BO}, False),
    Probe("static_integrity", "STATIC_REFERENCE_DYNAMIC", "Dynamic placeholder reference",
          {"Form_Test.xml": f'<Form xmlns="{FORM_NS}"><BusinessObject>[##Session.Resource##]</BusinessObject></Form>'},
          {"Form_Test.xml": f'<Form xmlns="{FORM_NS}"><BusinessObject>BusinessObject_Test</BusinessObject></Form>',
           "BusinessObject_Test.xml": VALID_BO}, False),
    Probe("static_integrity", "STATIC_REFERENCE_TYPE", "Reference resolves but to the wrong artifact type",
          {"Target.xml": f'<Screen xmlns="{SCREEN_NS}"/>',
           "Form_Test.xml": f'<Form xmlns="{FORM_NS}"><BusinessObject>Target</BusinessObject></Form>'},
          {"Target.xml": VALID_BO,
           "Form_Test.xml": f'<Form xmlns="{FORM_NS}"><BusinessObject>Target</BusinessObject></Form>'},
          True, {"allowed_external_references": {"Target"}}),
    Probe("static_integrity", "STATIC_SQL_EMPTY", "SQL artifact is empty or only comments",
          {"test.sql": "-- only comments"}, {"test.sql": "SELECT 1;"}, True),
    Probe("static_integrity", "STATIC_SQL_DANGEROUS_OPERATION", "Destructive SQL without a WHERE clause",
          {"test.sql": "DELETE FROM T;"}, {"test.sql": "DELETE FROM T WHERE Id = 1;"}, False),
    Probe("static_integrity", "STATIC_SQL_LEXICAL", "Unterminated SQL comment/quote",
          {"test.sql": "/* unfinished"}, {"test.sql": "SELECT 1;"}, True),
    Probe("static_integrity", "STATIC_SQL_SYNTAX", "Basic SQL syntax error",
          {"test.sql": "SELECT FROM;"}, {"test.sql": "SELECT 1;"}, True),
    Probe("static_integrity", "STATIC_DELETED_FIELD_LISTED", "BusinessObject lists the system-managed Deleted field",
          {"BusinessObject_Test.xml": (
              f'<BusinessObject xmlns="{BO_NS}"><DataTable>OEXP_Test</DataTable><UniqueIDColumn>Id</UniqueIDColumn>'
              '<Fields><Field name="Id" /><Field name="Deleted" /></Fields></BusinessObject>'
          )}, {"BusinessObject_Test.xml": VALID_BO}, True),
    Probe("static_integrity", "STATIC_COMBO_SOURCE", "ComboDefinition SourceType/Source mismatch",
          {"ComboDefinition_Test.xml": f'<ComboDefinition xmlns="{COMBO_NS}"><SourceType>XML</SourceType><Source><Database/></Source></ComboDefinition>'},
          {"ComboDefinition_Test.xml": f'<ComboDefinition xmlns="{COMBO_NS}"><SourceType>XML</SourceType><Source><FixedValues/></Source></ComboDefinition>'},
          True),
    Probe("static_integrity", "STATIC_CONTROL_TYPE", "Control type not in the recognized local list",
          {"Form_Test.xml": f'<Form xmlns="{FORM_NS}"><Control><Type>UnknownWidget</Type></Control></Form>'},
          {"Form_Test.xml": f'<Form xmlns="{FORM_NS}"><Control><Type>TextBox</Type></Control></Form>'}, False),
    Probe("static_integrity", "STATIC_FORM_FILENAME_CONVENTION", "EditForm_ prefix naming convention",
          {"EditForm/EditForm_Test.xml": f'<Form xmlns="{FORM_NS}"/>'},
          {"EditForm/Form_Test.xml": f'<Form xmlns="{FORM_NS}"/>'}, False),
]

STAGE2_PROBES: list[Probe] = [
    Probe("schema_conformance", "SCHEMA_XML_NOT_WELL_FORMED", "Malformed XML is not well-formed",
          {"Form_Test.xml": "<Form"}, {"Form_Test.xml": VALID_FORM}, True),
    Probe("schema_conformance", "SCHEMA_UNKNOWN_ROOT", "Root element with no mapped XSD",
          {"Unknown_Test.xml": '<Unknown xmlns="urn:test" />'}, {"Form_Test.xml": VALID_FORM}, True),
    Probe("schema_conformance", "SCHEMA_NAMESPACE", "Known root element validated against the wrong namespace",
          {"Form_Test.xml": (
              '<Form xmlns="http://wrong.example/form"><Caption>x</Caption>'
              "<DataDefinition>DataDefinition_Test</DataDefinition>"
              "<BusinessObject>BusinessObjectProject</BusinessObject></Form>"
          )}, {"Form_Test.xml": VALID_FORM}, True),
    Probe("schema_conformance", "SCHEMA_STRUCTURE", "Required Form element (DataDefinition) is missing",
          {"Form_Test.xml": (
              f'<Form xmlns="{FORM_NS}"><Caption>Test form</Caption>'
              "<BusinessObject>BusinessObjectProject</BusinessObject></Form>"
          )}, {"Form_Test.xml": VALID_FORM}, True),
]


@dataclass
class CorporateProbe:
    rule_id: str
    description: str
    blocking: bool
    positive_kwargs: dict
    negative_kwargs: dict


def _write_business_object(package: Path, *, guid: bool, deleted: bool) -> None:
    """Mirrors tests/test_corporate_validator.py's real-Validator.exe control construction."""
    guid_element = "<Guid>11111111-1111-1111-1111-111111111111</Guid>" if guid else ""
    extra_field = '<Field name="Deleted"/>' if deleted else ""
    (package / "BusinessObject_Test.xml").write_text(
        f'<BusinessObject xmlns="{BO_NS}">{guid_element}<Caption>Test</Caption>'
        f'<DataTable>Test</DataTable><UniqueIDColumn>Id</UniqueIDColumn>'
        f'<Fields><Field name="Id"/>{extra_field}</Fields></BusinessObject>',
        encoding="utf-8",
    )


STAGE3_PROBES: list[CorporateProbe] = [
    CorporateProbe(
        "BusinessObjectDeletedFieldMustNotBeListedValidatorRule",
        "BusinessObject lists the system-managed Deleted field", True,
        {"guid": True, "deleted": True}, {"guid": True, "deleted": False},
    ),
    CorporateProbe(
        "GuidRequiredRule", "BusinessObject is missing the required Guid element", False,
        {"guid": False, "deleted": False}, {"guid": True, "deleted": False},
    ),
]


def _run_static(probe: Probe, root: Path) -> dict[str, bool]:
    outcome = {}
    for label, files in (("positive", probe.positive), ("negative", probe.negative)):
        case = root / probe.rule_id / label
        case.mkdir(parents=True, exist_ok=True)
        _write(case, files)
        result = validate_stage(case, **probe.extra_kwargs)
        outcome[label] = any(finding.rule_id == probe.rule_id for finding in result.findings)
    return outcome


def _run_schema(probe: Probe, root: Path, xsd_dir: Path) -> dict[str, bool]:
    outcome = {}
    for label, files in (("positive", probe.positive), ("negative", probe.negative)):
        case = root / probe.rule_id / label
        case.mkdir(parents=True, exist_ok=True)
        _write(case, files)
        result = SchemaConformanceValidator(xsd_dir).validate_package(case)
        outcome[label] = any(finding.rule_id == probe.rule_id for finding in result.findings)
    return outcome


def _run_corporate(probe: CorporateProbe, root: Path, validator_exe: Path, validator_config: Path | None) -> dict[str, bool]:
    outcome = {}
    for label, kwargs in (("positive", probe.positive_kwargs), ("negative", probe.negative_kwargs)):
        case = root / probe.rule_id / label
        package = case / "package"
        package.mkdir(parents=True, exist_ok=True)
        _write_business_object(package, **kwargs)
        inventory = build_inventory(package)
        result = CorporateValidator(
            validator_exe, validator_config, timeout_seconds=30,
            run_root=case / "runs", dacpac_required=False, dacpac_enabled=False,
        ).validate_package(package, inventory=inventory)
        outcome[label] = any(finding.rule_id == probe.rule_id for finding in result.findings)
    return outcome


def run(root: Path) -> tuple[list[dict], list[str]]:
    settings = load_settings()
    rows = []
    notes = []
    for probe in STAGE1_PROBES:
        outcome = _run_static(probe, root)
        rows.append(_row(probe.layer, probe.rule_id, probe.description, probe.blocking, outcome))
    for probe in STAGE2_PROBES:
        outcome = _run_schema(probe, root, settings.xsd_dir)
        rows.append(_row(probe.layer, probe.rule_id, probe.description, probe.blocking, outcome))
    if settings.validator_exe is not None and settings.validator_exe.is_file():
        for probe in STAGE3_PROBES:
            outcome = _run_corporate(probe, root, settings.validator_exe, settings.validator_config)
            rows.append(_row("corporate_validator", probe.rule_id, probe.description, probe.blocking, outcome))
    else:
        notes.append(
            "Stage 3 (corporate_validator) skipped: no configured, existing Validator.exe "
            "(ORIANA_VALIDATOR_EXE). Stage 3 is not measured, and not falsely marked as PASS."
        )
    return rows, notes


def _row(layer: str, rule_id: str, description: str, blocking: bool, outcome: dict[str, bool]) -> dict:
    true_positive = outcome["positive"] is True
    false_negative = outcome["positive"] is False
    true_negative = outcome["negative"] is False
    false_positive = outcome["negative"] is True
    return {
        "layer": layer, "rule_id": rule_id, "description": description,
        "blocking": blocking,
        "positive_detected": outcome["positive"], "negative_clean": not outcome["negative"],
        "tp": int(true_positive), "fn": int(false_negative),
        "tn": int(true_negative), "fp": int(false_positive),
    }


def summarize(rows: list[dict]) -> dict:
    by_layer: dict[str, list[dict]] = {}
    for row in rows:
        by_layer.setdefault(row["layer"], []).append(row)
    summary = {}
    for layer, items in (*by_layer.items(), ("all", rows)):
        tp = sum(item["tp"] for item in items)
        fn = sum(item["fn"] for item in items)
        tn = sum(item["tn"] for item in items)
        fp = sum(item["fp"] for item in items)
        summary[layer] = {
            "probes": len(items), "tp": tp, "fn": fn, "tn": tn, "fp": fp,
            "precision": tp / (tp + fp) if (tp + fp) else None,
            "recall": tp / (tp + fn) if (tp + fn) else None,
            "false_positive_rate": fp / (fp + tn) if (fp + tn) else None,
        }
    return summary


def render_markdown(rows: list[dict], summary: dict, notes: list[str]) -> str:
    lines = [
        "# Layer-wise defect-detection measurement (Stage 1-3, one-defect-per-case corpus)",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        "",
        "Each row is one rule (rule_id): a minimal positive sample (defect present) and a "
        "minimal negative sample (otherwise identical, defect-free). One sample per class "
        "means per-row metrics are 0/1, not statistical estimates; summary rows micro-average "
        "across the probe set.",
        "",
    ]
    if notes:
        lines.append("## Notes")
        lines.append("")
        for note in notes:
            lines.append(f"- {note}")
        lines.append("")
    lines.extend([
        "## Per-row result",
        "",
        "| Layer | Rule | Description | Blocking | Positive detected (TP/FN) | Negative clean (TN/FP) |",
        "|---|---|---|---|---|---|",
    ])
    for row in rows:
        positive = "yes (TP)" if row["tp"] else "**no (FN)**"
        negative = "yes (TN)" if row["tn"] else "**no (FP)**"
        lines.append(
            f"| `{row['layer']}` | `{row['rule_id']}` | {row['description']} | "
            f"{'yes' if row['blocking'] else 'no (warning)'} | {positive} | {negative} |"
        )
    lines.extend(["", "## Summary by layer (micro-averaged)", "",
                  "| Layer | Probes | TP | FN | TN | FP | Precision | Recall | False positive rate |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for layer, stats in summary.items():
        def fmt(value):
            return "-" if value is None else f"{value:.2f}"
        lines.append(
            f"| `{layer}` | {stats['probes']} | {stats['tp']} | {stats['fn']} | {stats['tn']} | {stats['fp']} "
            f"| {fmt(stats['precision'])} | {fmt(stats['recall'])} | {fmt(stats['false_positive_rate'])} |"
        )
    lines.extend([
        "",
        "## Scope and limits",
        "",
        "- Stage 3 runs the real, licensed `Validator.exe` when configured; Stage 4 "
        "(live runtime acceptance) needs a separate measurement.",
        "- Stage 3 only covers two rules derivable from its own output text "
        "(`BusinessObjectDeletedFieldMustNotBeListedValidatorRule`, `GuidRequiredRule`), "
        "not its full rule catalog.",
        "- `STATIC_ARTIFACT_UNREADABLE` (OS-level unreadable file) and `SCHEMA_PATTERN` "
        "(mode-dependent anchor logic) are excluded; neither fits the one-defect-per-case pattern.",
        "- This does not replace the offline regression suite or live runs.",
    ])
    return "\n".join(lines) + "\n"


def main() -> None:
    import sys
    import tempfile

    with tempfile.TemporaryDirectory(prefix="oriana-defect-matrix-") as temp:
        rows, notes = run(Path(temp))
    summary = summarize(rows)
    output_dir = Path(__file__).resolve().parent / "results"
    output_dir.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    (output_dir / f"defect-matrix-{stamp}.json").write_text(
        json.dumps({"rows": rows, "summary": summary, "notes": notes}, ensure_ascii=True, indent=2), encoding="utf-8",
    )
    markdown = render_markdown(rows, summary, notes)
    (output_dir / f"defect-matrix-{stamp}.md").write_text(markdown, encoding="utf-8")
    sys.stdout.buffer.write(markdown.encode("utf-8"))


if __name__ == "__main__":
    main()
