"""Offline descriptive evidence supporting the package decision audit."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from statistics import median

from pydantic import BaseModel, Field

from oriana_codegen.domain.models import ValidationLayer, ValidationResult, ValidationStatus

LAYERS = tuple(layer.value for layer in ValidationLayer)
STATUSES = ("PASS", "FAIL", "ERROR", "BLOCKED", "SKIPPED")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class RuntimeCase(BaseModel):
    id: str
    status: ValidationStatus


class RuntimeReport(BaseModel):
    cases: list[RuntimeCase] = Field(default_factory=list)
    restore: str | None = None
    lock_retained: bool | None = Field(default=None, strict=True)
    checks: dict[str, str] = Field(default_factory=dict)


@dataclass
class RoundReport:
    number: int
    timestamp: str
    path: Path
    sha256: str
    source: Path
    source_sha256: str
    results: list[ValidationResult]
    runtime: RuntimeReport | None
    runtime_path: Path | None
    runtime_sha256: str | None

    def status(self, layer: str) -> str:
        statuses = [result.status.value for result in self.results if result.layer.value == layer]
        if not statuses:
            raise ValueError(f"Round {self.number}: missing layer {layer}.")
        priority = ("ERROR", "FAIL", "BLOCKED", "SKIPPED", "PASS")
        return next(status for status in priority if status in statuses)

def latest_reports(directory: Path) -> list[RoundReport]:
    candidates: dict[int, list[tuple[str, Path]]] = {}
    for path in directory.glob("*.md"):
        match = re.match(r"round[-_]?0*(\d+)(?:\D|$)", path.name, re.I)
        dates = re.findall(r"(20\d{6})(?:-(\d{4})(?!\d))?", path.stem)
        if not match or not dates:
            continue
        number = int(match[1])
        date, time = dates[-1]
        timestamp = date + (time or "0000")
        candidates.setdefault(number, []).append((timestamp, path))
    if not candidates:
        raise ValueError("No timestamped round reports found.")
    reports = []
    for number, choices in sorted(candidates.items()):
        timestamp, path = max(choices, key=lambda choice: choice[0])
        if sum(choice[0] == timestamp for choice in choices) != 1:
            raise ValueError(f"Round {number}: ambiguous latest report timestamp.")
        text = path.read_text(encoding="utf-8-sig")
        evidence = re.search(r"^- Directory: `([^`]+)`", text, re.M)
        if not evidence:
            raise ValueError(f"{path}: missing original run evidence.")
        source = Path(evidence[1])
        if not source.is_absolute():
            source = directory / source
        source /= "validation-results.json"
        payload = json.loads(source.read_bytes())
        results = [ValidationResult.model_validate({k: v for k, v in item.items() if k != "passed"})
                   for item in payload]
        if any(not math.isfinite(result.duration_ms) or result.duration_ms < 0 for result in results):
            raise ValueError(f"{source}: invalid stage duration.")
        runtime_results = [result for result in results if result.layer == ValidationLayer.RUNTIME_ACCEPTANCE]
        if len(runtime_results) != 1:
            raise ValueError(f"{source}: exactly one runtime result is required.")
        metadata = runtime_results[0].metadata
        child_path = Path(metadata["generated_report"]) if metadata.get("generated_report") else None
        if child_path is not None and not child_path.is_absolute():
            child_path = source.parent / child_path
        child = RuntimeReport.model_validate_json(child_path.read_bytes()) if child_path else None
        if runtime_results[0].status != ValidationStatus.SKIPPED and child is None:
            raise ValueError(f"{source}: non-skipped runtime has no detailed report.")
        if child:
            if len({case.id for case in child.cases}) != len(child.cases):
                raise ValueError(f"{child_path}: duplicate case IDs.")
            if "cases" in metadata:
                parent_cases = [RuntimeCase.model_validate(case) for case in metadata["cases"]]
                if parent_cases != child.cases:
                    raise ValueError(f"{source}: runtime case evidence differs.")
        report = RoundReport(number, timestamp, path.resolve(), digest(path), source.resolve(), digest(source),
                             results, child, child_path, digest(child_path) if child_path else None)
        for layer in LAYERS:
            report.status(layer)
        reports.append(report)
    return reports


def ratio(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def technical_metrics(reports: list[RoundReport]) -> dict:
    stages = {}
    for layer in LAYERS:
        counts = Counter(report.status(layer) for report in reports)
        durations = [
            sum(result.duration_ms for result in report.results if result.layer.value == layer)
            for report in reports if report.status(layer) in {"PASS", "FAIL", "ERROR"}
            or (layer == "runtime_acceptance" and report.runtime is not None)
        ]
        attempts = sum(counts[status] for status in ("PASS", "FAIL", "ERROR", "BLOCKED"))
        stages[layer] = {
            "statuses": {status: counts[status] for status in STATUSES},
            "conclusive_report_rate": ratio(counts["PASS"] + counts["FAIL"], attempts),
            "error_rate": ratio(counts["ERROR"], attempts),
            "blocked_rate": ratio(counts["BLOCKED"], attempts),
            "median_duration_ms": median(durations) if durations else None,
            "p95_duration_ms": sorted(durations)[math.ceil(len(durations) * .95) - 1] if durations else None,
            "duration_samples": len(durations),
        }
    cases = Counter(case.status.value for report in reports if report.runtime for case in report.runtime.cases)
    runtime_reports = [report for report in reports if report.runtime is not None]
    restored = [report for report in runtime_reports if report.runtime is not None and report.runtime.restore == "PASS"
                and report.runtime.lock_retained is False
                and report.runtime.checks.get("baseline_restored") == "PASS"]
    controls = [report.number for report in reports for result in report.results
                if any("__control_" in finding.message for finding in result.findings)]
    return {
        "round_count": len(reports), "stages": stages,
        "cases": {status: cases[status] for status in STATUSES},
        "case_conclusive_rate": ratio(cases["PASS"] + cases["FAIL"], sum(cases.values())),
        "case_blocked_rate": ratio(cases["BLOCKED"], sum(cases.values())),
        "original_verified_restore_rate": ratio(len(restored), len(runtime_reports)),
        "original_verified_restores": len(restored), "runtime_reports": len(runtime_reports),
        "control_input_rounds": sorted(set(controls)),
        "interpretation": "Technical evidence, not package correctness or detection precision/recall.",
    }


def recovery_metrics(reports: list[RoundReport], run_data: Path) -> dict:
    runs = {}
    for report in reports:
        if report.runtime_path:
            manifest = json.loads((report.runtime_path.parent / "deployment-inputs.json").read_bytes())
            runs[manifest["run_id"]] = report, manifest
    latest: dict[int, tuple[str, Path, dict]] = {}
    for directory in run_data.glob("round*-*recovery-*"):
        path = directory / "recovery-report.json"
        if not path.is_file():
            continue
        payload = json.loads(path.read_bytes())
        run_id = payload.get("approved_run_id")
        if run_id not in runs:
            continue
        report, manifest = runs[run_id]
        if (payload.get("package_hash", payload.get("approved_package_sha256")) != manifest["package_hash"]
                or payload.get("target_sha256", payload.get("approved_target_sha256")) != manifest["target_sha256"]):
            raise ValueError(f"{path}: recovery package or target differs from the original run.")
        stamp = re.search(r"(\d{8}-\d{6})$", directory.name)
        if not stamp:
            raise ValueError(f"{path}: recovery timestamp missing.")
        if report.number not in latest or stamp[1] > latest[report.number][0]:
            latest[report.number] = stamp[1], path, payload
    return {
        "matched_latest_proofs": [
            {"round": number, "source": str(path.resolve()), "source_sha256": digest(path),
             "status": payload["status"], "restore": payload["restore"],
             "verified": payload["status"] == "PASS" and payload["restore"] == "PASS"
             and payload["lock_retained"] is False and payload.get("recovery_required") is False
             and payload.get("sql_uncertain") is False
             and all(payload["checks"].get(check) == "PASS" for check in
                     ("baseline_restored", "deployment_close", "connection_close", "package_unchanged"))
             and payload["checks"].get("fixture_cleanup") in {"PASS", "SKIPPED"}}
            for number, (_stamp, path, payload) in sorted(latest.items())
        ],
        "interpretation": "Later recovery is separate evidence, not a successful rerun or original restoration.",
    }


def render(result: dict) -> str:
    technical = result["technical"]

    def percent(value: float | None) -> str:
        return "-" if value is None else f"{value:.2%}"

    lines = [
        "# Package audit: descriptive run evidence", "",
        "Offline analysis of latest original round reports. No live validation or package changes.", "",
        "## Technical evidence", "",
        f"- Rounds: {technical['round_count']}; cases: {technical['cases']}.",
        f"- Conclusive cases (PASS/FAIL): {percent(technical['case_conclusive_rate'])}.",
        f"- Blocked cases: {percent(technical['case_blocked_rate'])}.",
        f"- Original verified restoration: {technical['original_verified_restores']}/"
        f"{technical['runtime_reports']} ({percent(technical['original_verified_restore_rate'])}).",
        "- Later successful recovery does not rewrite original automatic-restoration results.",
        f"- Control-input rounds: {technical['control_input_rounds']}. Included, not product defects.",
        "", "| Stage | PASS | FAIL | ERROR | BLOCKED | SKIPPED | Conclusive | Error rate |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for layer, stats in technical["stages"].items():
        values = " | ".join(str(stats["statuses"][status]) for status in STATUSES)
        lines.append(f"| {layer} | {values} | {percent(stats['conclusive_report_rate'])} | "
                     f"{percent(stats['error_rate'])} |")
    lines.extend([
        "", "Denominators exclude SKIPPED, but include BLOCKED as non-conclusive gate attempts.",
        "Runtime FAIL is a conclusive reported decision, not proof every case completed.",
        "Timing (median/p95 in JSON) is reported stage wall time, not application response time.",
        "Package accuracy, precision and recall are computed separately by measurement.package_reference.", "",
    ])
    lines.extend(["", "## Later matched recovery proofs", ""])
    for proof in result["recoveries"]["matched_latest_proofs"]:
        source = Path(proof["source"])
        lines.append(f"- Round {proof['round']}: {proof['status']}, verified={proof['verified']}; "
                     f"source: [{source.parent.name}](<{source.as_posix()}>).")
    lines.extend(["", "These descriptive results support the package decision audit.",
                  "Full source hashes, stage timings and report inventory are in JSON.", ""])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports-dir", type=Path, default=Path("reports"))
    parser.add_argument("--output-dir", type=Path, default=Path("measurement") / "results")
    args = parser.parse_args()
    reports = latest_reports(args.reports_dir)
    result = {
        "generated_at": datetime.now(UTC).isoformat(), "technical": technical_metrics(reports),
        "recoveries": recovery_metrics(reports, args.reports_dir.parent / "run_data"),
        "sources": [{"round": report.number, "timestamp": report.timestamp, "report": str(report.path),
                     "report_sha256": report.sha256, "evidence": str(report.source),
                     "evidence_sha256": report.source_sha256,
                     "runtime": str(report.runtime_path) if report.runtime_path else None,
                     "runtime_sha256": report.runtime_sha256} for report in reports],
    }
    for report in reports:
        if (digest(report.path) != report.sha256 or digest(report.source) != report.source_sha256
                or (report.runtime_path and digest(report.runtime_path) != report.runtime_sha256)):
            raise ValueError(f"Round {report.number}: source evidence changed during measurement.")
    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output = args.output_dir / f"reliability-{stamp}"
    output.with_suffix(".json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    output.with_suffix(".md").write_text(render(result), encoding="utf-8")
    print(f"Report: {output.with_suffix('.md').resolve()}")
    print(f"Evidence: {output.with_suffix('.json').resolve()}")


if __name__ == "__main__":
    main()
