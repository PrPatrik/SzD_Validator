"""Package-level decisions and logical bounds for incomplete reference labels."""

from collections import Counter

from pydantic import BaseModel, ConfigDict, Field, model_validator

from measurement.reliability import LAYERS, RoundReport


class PackageReference(BaseModel):
    model_config = ConfigDict(extra="forbid")

    round: int
    report_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    reviewed: bool = Field(default=False, strict=True)
    expected_signal: bool | None = Field(default=None, strict=True)
    reference: str | None = None
    justification: str | None = None

    @model_validator(mode="after")
    def require_evidence(self) -> "PackageReference":
        if self.reviewed and (
            self.expected_signal is None or not self.reference or not self.reference.strip()
            or not self.justification or not self.justification.strip()
        ):
            raise ValueError("Reviewed packages require a truth label and supporting evidence.")
        return self


def package_status(report: RoundReport) -> str:
    return next((status for layer in LAYERS if (status := report.status(layer)) != "PASS"), "PASS")


def classification_bounds(counts: Counter[str], unknown_positive: int, unknown_negative: int) -> dict:
    if any(type(value) is not int or value < 0 for value in
           (*[counts[key] for key in ("tp", "fp", "tn", "fn")], unknown_positive, unknown_negative)):
        raise ValueError("Confusion counts must be nonnegative integers.")
    candidates: dict[str, list[float | None]] = {"accuracy": [], "precision": [], "recall": []}
    for extra_tp in range(unknown_positive + 1):
        for extra_tn in range(unknown_negative + 1):
            tp, fp = counts["tp"] + extra_tp, counts["fp"] + unknown_positive - extra_tp
            tn, fn = counts["tn"] + extra_tn, counts["fn"] + unknown_negative - extra_tn
            for name, numerator, denominator in (
                ("accuracy", tp + tn, tp + fp + tn + fn),
                ("precision", tp, tp + fp),
                ("recall", tp, tp + fn),
            ):
                candidates[name].append(numerator / denominator if denominator else None)
    return {
        name: {
            "lower": min(defined) if (defined := [value for value in values if value is not None]) else None,
            "upper": max(defined) if defined else None,
            "undefined_possible": None in values,
        }
        for name, values in candidates.items()
    }


def score_package_reference(reports: list[RoundReport], payload: list[dict]) -> dict:
    by_round = {report.number: report for report in reports}
    labels = [PackageReference.model_validate(row) for row in payload]
    if len(by_round) != len(reports) or len({label.round for label in labels}) != len(labels):
        raise ValueError("Duplicate package reference or report.")
    if {label.round for label in labels} != set(by_round):
        raise ValueError("References must cover exactly the selected package corpus.")
    known: Counter[str] = Counter()
    decisions: Counter[str] = Counter()
    unknown: Counter[str] = Counter()
    rows = []
    for label in labels:
        report = by_round[label.round]
        if report.sha256 != label.report_sha256:
            raise ValueError(f"Package {label.round}: reference differs from the latest report.")
        status = package_status(report)
        decisions[status] += 1
        classification = None
        if status in {"PASS", "FAIL"}:
            observed = status == "FAIL"
            if label.reviewed:
                classification = ("tp" if observed else "fn") if label.expected_signal else ("fp" if observed else "tn")
                known[classification] += 1
            else:
                unknown["positive" if observed else "negative"] += 1
        rows.append({**label.model_dump(), "status": status, "classification": classification})
    conclusive = decisions["PASS"] + decisions["FAIL"]
    return {
        "unit": "package", "corpus": len(reports), "decisions": dict(decisions),
        "conclusive": conclusive, "decision_coverage": conclusive / len(reports) if reports else None,
        "known": {key: known[key] for key in ("tp", "fp", "tn", "fn")},
        "unknown_positive": unknown["positive"], "unknown_negative": unknown["negative"],
        "bounds": classification_bounds(known, unknown["positive"], unknown["negative"]),
        "rows": rows,
        "interpretation": "Logical identification bounds on conclusive original decisions, not confidence intervals.",
        "population_accuracy_established": False,
    }
