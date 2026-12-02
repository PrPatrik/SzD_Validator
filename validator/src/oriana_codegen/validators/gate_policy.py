"""Shared acceptance policy for the current three-stage validation profile."""

from collections import Counter

from oriana_codegen.domain.models import Severity, ValidationLayer, ValidationResult, ValidationStatus


def stage_accepted(result: ValidationResult, allow_sql_only: bool = False) -> bool:
    if result.layer == ValidationLayer.CORPORATE_VALIDATOR and result.metadata.get("coverage_limited"):
        return False
    if any(f.severity == Severity.ERROR for f in result.findings):
        return False
    return result.passed or (
        allow_sql_only
        and result.layer == ValidationLayer.SCHEMA_CONFORMANCE
        and result.status == ValidationStatus.SKIPPED
        and result.metadata.get("reason_code") == "NO_XML_ARTIFACTS"
        and result.metadata.get("xml_total") == 0
        and result.metadata.get("xml_checked") == 0
        and result.metadata.get("sql_total", 0) > 0
    )


def results_accepted(
    results: list[ValidationResult], allow_sql_only: bool = False, require_runtime: bool = False,
) -> bool:
    # Stage 1 currently exposes structural and domain checks as two results.
    expected = Counter({
        ValidationLayer.STATIC_INTEGRITY: 2,
        ValidationLayer.SCHEMA_CONFORMANCE: 1,
        ValidationLayer.CORPORATE_VALIDATOR: 1,
    })
    if require_runtime:
        expected[ValidationLayer.RUNTIME_ACCEPTANCE] = 1
    if Counter(r.layer for r in results) != expected:
        return False
    contexts = [r.run_context for r in results if r.run_context is not None]
    if contexts and (len(contexts) != len(results) or any(c != contexts[0] for c in contexts)):
        return False
    return all(stage_accepted(r, allow_sql_only) for r in results)
