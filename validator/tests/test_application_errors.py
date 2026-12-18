import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from oriana_codegen.domain.models import ValidationLayer, ValidationResult, ValidationStatus
from oriana_codegen.validators.stage4_runtime_acceptance import application_errors as errors
from oriana_codegen.validators.stage4_runtime_acceptance.connection import ReadOnlyRuntimeAdapter

REFERENCE = "261119100443.9925"
CONSTRAINT = "CK_OEXP_RecipeBoxRecipe_Category"
SQL_MESSAGE = (
    'The INSERT statement conflicted with the CHECK constraint "' + CONSTRAINT + '". '
    'The conflict occurred in database "New", table "dbo.OEXP_RecipeBoxRecipe", column \'Category\'.'
)


@pytest.fixture
def collected(tmp_path, monkeypatch):
    target = MagicMock(spa_url="https://target.invalid/Test/")
    target.model_dump_json.return_value = "test-target"
    adapter = ReadOnlyRuntimeAdapter(SimpleNamespace(config=SimpleNamespace(target=target)), Path("known_hosts"))
    adapter.context, adapter.page = MagicMock(), MagicMock()
    query = MagicMock(return_value={"entries": [{
        "reference_code": REFERENCE, "message": SQL_MESSAGE,
        "stack": "System.Data.SqlClient.SqlException: secret-password secret-session SELECT private_values",
    }]})
    query.side_effect = lambda adapter, statement: {"last_id": 10} if "AS last_id" in statement else query.return_value
    monkeypatch.setattr(errors, "_query_sql_json", query)
    token = errors.begin_application_reporting(adapter, tmp_path)
    query.reset_mock()
    adapter.application_errors.observe_page(adapter)
    try:
        yield adapter, adapter.application_errors, query, tmp_path
    finally:
        errors.end_application_reporting(token)


def response(status=422, payload=None, *, body=None, url=None):
    result = MagicMock(status=status, url=url or "https://target.invalid/Test/EffectorProxyService.asmx/CreateFormData")
    result.headers = {}
    result.request.resource_type = "xhr"
    result.request.post_data_json = {"SessionHash": "secret-session", "Password": "secret-password"}
    result.body.return_value = body if body is not None else json.dumps(
        payload if payload is not None else {"Error": "Application failed", "ReferenceCode": REFERENCE},
    ).encode()
    return result


@pytest.mark.parametrize("status,payload", [
    (422, {"Error": "failed", "ReferenceCode": REFERENCE}),
    (200, {"d": json.dumps({"Success": False, "ReferenceCode": REFERENCE})}),
    (200, {"d": json.dumps({"ErrorMessage": "failed: " + REFERENCE})}),
])
def test_http_and_native_200_errors_resolve_exact_sql_cause_without_secrets(collected, status, payload):
    adapter, collector, query, directory = collected
    collector.observe(response(status, payload))
    collector.resolve(adapter)
    diagnostic = errors.load_application_diagnostics(directory)[0]
    assert diagnostic.http_status == status and diagnostic.reference_code == REFERENCE
    assert diagnostic.lookup_status == "resolved"
    assert diagnostic.sql is not None
    assert diagnostic.sql.constraint == CONSTRAINT and diagnostic.sql.kind == "check_constraint"
    assert diagnostic.sql.table == "dbo.OEXP_RecipeBoxRecipe" and diagnostic.sql.column == "Category"
    statement = query.call_args.args[1]
    assert REFERENCE in statement and "CONVERT(varbinary" in statement
    assert "DATEADD(second,-" in statement and "GETDATE()" in statement and "TOP(2)" in statement
    assert "AND ID>10" in statement
    content = (directory / "application-diagnostics.json").read_text()
    assert all(value not in content for value in ("secret-", "SELECT private_values", "SessionHash", "StackTrace"))


def test_plain_text_http_error_still_captures_reference(collected):
    adapter, collector, _, _ = collected
    collector.observe(response(body=("Application error reference " + REFERENCE).encode()))
    collector.resolve(adapter)
    assert collector.errors[0].reference_code == REFERENCE
    assert collector.errors[0].sql.constraint == CONSTRAINT


@pytest.mark.parametrize("mode", ["success", "foreign_origin", "other_instance", "asset"])
def test_success_and_unrelated_traffic_do_not_become_application_errors(collected, mode):
    _, collector, query, _ = collected
    item = response(200, {"d": json.dumps({"Success": True, "BusinessObject": {"Error": "business data"}})})
    if mode == "foreign_origin":
        item.url = "https://elsewhere.invalid/Test/EffectorProxyService.asmx/CreateFormData"
    elif mode == "other_instance":
        item.url = "https://target.invalid/Other/EffectorProxyService.asmx/CreateFormData"
    elif mode == "asset":
        item.url, item.request.resource_type = "https://target.invalid/Test/image.png", "image"
    collector.observe(item)
    assert not collector.errors
    query.assert_not_called()


def test_missing_reference_does_not_query_or_hide_original_http_error(collected):
    adapter, collector, query, _ = collected
    collector.observe(response(payload={"Error": "secret-password"}))
    collector.resolve(adapter)
    assert collector.errors[0].http_status == 422
    assert collector.errors[0].lookup_status == "missing_reference"
    query.assert_not_called()


@pytest.mark.parametrize("status", [ValidationStatus.PASS, ValidationStatus.FAIL])
def test_resolved_anonymous_login_probe_is_preserved_without_becoming_root_cause(collected, status):
    adapter, collector, query, directory = collected
    item = response(url="https://target.invalid/Test/EffectorProxyService.asmx/Login")
    item.request.post_data_json = {"requestJson": {"TryUserPass": True, "DisplayProfile": "Desktop"}}
    item.request.frame.page = adapter.page
    collector.observe(item)
    collector.resolve_login_probes(collector.login_probes(adapter.page))
    assert not collector.errors
    diagnostics = errors.load_application_diagnostics(directory)
    assert len(diagnostics) == 1 and diagnostics[0].resolved_login_probe
    result = ValidationResult(layer=ValidationLayer.RUNTIME_ACCEPTANCE, status=status)
    errors.add_application_diagnostics(result, diagnostics)
    assert result.status == status and "root_cause" not in result.metadata
    assert len(result.findings) == 1
    assert result.findings[0].rule_id == "RUNTIME_LOGIN_SESSION_PROBE"
    assert result.findings[0].severity.value == "warning"
    assert "secret-" not in result.model_dump_json()
    query.assert_not_called()


@pytest.mark.parametrize("request_payload", [
    None, {"requestJson": "invalid json"},
    {"requestJson": {"TryUserPass": True}},
    {"requestJson": {"TryUserPass": "true", "DisplayProfile": "Desktop"}},
    {"requestJson": {"TryUserPass": True, "DisplayProfile": ""}},
    {"requestJson": {"TryUserPass": True, "DisplayProfile": "Desktop", "Password": None}},
])
def test_unknown_or_credentialed_login_request_cannot_be_resolved_as_anonymous(collected, request_payload):
    adapter, collector, _, _ = collected
    item = response(url="https://target.invalid/Test/EffectorProxyService.asmx/Login")
    item.request.post_data_json = request_payload
    item.request.frame.page = adapter.page
    collector.observe(item)
    assert not collector.login_probes(adapter.page)
    collector.resolve_login_probes(tuple(collector.errors))
    assert len(collector.errors) == 1
    assert collector.errors[0].authentication_probe is None


@pytest.mark.parametrize("field,value", [("operation", "SaveData"), ("http_status", 500)])
def test_invalid_resolved_login_probe_evidence_is_rejected(collected, field, value):
    _, collector, _, directory = collected
    collector.observe(response())
    path = directory / "application-diagnostics.json"
    payload = json.loads(path.read_text())
    payload["errors"][0].update(operation="Login", authentication_probe="resolved")
    payload["errors"][0][field] = value
    path.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="Invalid resolved login probe"):
        errors.load_application_diagnostics(directory)


def test_missing_run_log_watermark_prevents_attributing_historical_errors(collected):
    adapter, collector, query, _ = collected
    collector.baseline_log_id = None
    collector.observe(response())
    collector.resolve(adapter)
    assert collector.errors[0].lookup_error == "scope_unavailable"
    assert collector.errors[0].sql is None
    query.assert_not_called()


@pytest.mark.parametrize("mode,expected", [
    ("unreadable", "unavailable"), ("absent", "not_found"), ("ambiguous", "ambiguous"),
    ("wrong_reference", "unavailable"), ("no_sql_exception", "unrecognized"),
])
def test_unresolved_server_log_is_separate_and_never_guesses_cause(collected, mode, expected):
    adapter, collector, query, _ = collected
    collector.observe(response())
    if mode == "unreadable":
        query.side_effect = PermissionError("secret-password")
    elif mode == "absent":
        query.return_value = {"entries": []}
    elif mode == "ambiguous":
        query.return_value["entries"] *= 2
    elif mode == "wrong_reference":
        query.return_value["entries"][0]["reference_code"] = "261119100443.1111"
    else:
        query.return_value["entries"][0]["stack"] = ""
    collector.resolve(adapter)
    item = collector.errors[0]
    assert item.lookup_status == expected and item.sql is None and item.http_status == 422
    result = ValidationResult(layer=ValidationLayer.RUNTIME_ACCEPTANCE, status=ValidationStatus.ERROR)
    errors.add_application_diagnostics(result, collector.errors)
    assert "root_cause" not in result.metadata
    assert result.metadata["application_diagnostics"][0]["http_status"] == 422
    assert any(f.rule_id == "RUNTIME_APPLICATION_LOG_LOOKUP" for f in result.findings)
    assert "secret-" not in result.model_dump_json()


def test_same_target_helper_adapters_share_collection_without_cross_run_leakage(collected):
    adapter, collector, _, _ = collected
    helper = ReadOnlyRuntimeAdapter(adapter.environment, Path("known_hosts"))
    helper.context = MagicMock()
    helper.application_errors.observe_page(helper)
    assert helper.application_errors is collector
    helper.context.on.assert_called_once_with("response", collector.observe)
    target = MagicMock(spa_url="https://other.invalid/")
    target.model_dump_json.return_value = "other-target"
    other = ReadOnlyRuntimeAdapter(SimpleNamespace(config=SimpleNamespace(target=target)), Path("known_hosts"))
    other.context = MagicMock()
    other.application_errors.observe_page(other)
    assert other.application_errors is not collector


def test_expected_negative_case_diagnostics_do_not_change_successful_acceptance(collected):
    adapter, collector, _, _ = collected
    collector.observe(response())
    collector.resolve(adapter)
    result = ValidationResult(layer=ValidationLayer.RUNTIME_ACCEPTANCE, status=ValidationStatus.PASS)
    errors.add_application_diagnostics(result, collector.errors)
    assert result.status == "PASS" and "root_cause" not in result.metadata
    assert result.findings[0].severity == "warning"


@pytest.mark.parametrize("reference", [None, "261119100443.1111", REFERENCE])
def test_root_cause_requires_exact_failure_reference_not_sql_priority(collected, reference):
    adapter, collector, _, _ = collected
    collector.observe(response())
    collector.resolve(adapter)
    login = errors.ApplicationDiagnostic(
        operation="Login", http_status=422, reference_code="261119100443.1111", lookup_status="not_found",
    )
    payload = {"status": "ERROR", "exception_type": "TimeoutError", "restore_error": {"exception_type": "ValueError"}}
    if reference is not None:
        payload["failure_reference_code"] = reference
    errors.apply_application_diagnostics(payload, [login, *collector.errors])
    if reference == REFERENCE:
        assert payload["root_cause"]["sql"]["constraint"] == CONSTRAINT
        assert payload["root_cause"]["operation"] == "CreateFormData"
    elif reference is not None:
        assert payload["root_cause"]["operation"] == "Login"
    else:
        assert "root_cause" not in payload
    assert payload["application_diagnostics"][0]["operation"] == "Login"
    assert payload["exception_type"] == "TimeoutError" and payload["restore_error"]["exception_type"] == "ValueError"


@pytest.mark.parametrize("status", ["PASS", "ERROR"])
def test_unbound_or_ambiguous_diagnostics_clear_stale_root_cause(collected, status):
    adapter, collector, _, _ = collected
    collector.observe(response())
    collector.resolve(adapter)
    payload = {"status": status, "root_cause": {"operation": "old"}, "failure_reference_code": REFERENCE}
    errors.apply_application_diagnostics(payload, collector.errors * 2)
    assert "root_cause" not in payload
    assert len(payload["application_diagnostics"]) == 2
    payload["root_cause"] = {"operation": "old"}
    errors.apply_application_diagnostics(payload, [])
    assert "root_cause" not in payload


def test_adapter_close_resolves_before_closing_ssh(collected):
    adapter, collector, query, _ = collected
    collector.observe(response())
    adapter.ssh = MagicMock()
    query.side_effect = lambda *args: {"entries": []} if adapter.ssh is not None else pytest.fail("SSH closed before lookup")
    assert not adapter.close()
    assert collector.errors[0].lookup_status == "not_found"


@pytest.mark.parametrize("mode", ["oversized", "unavailable"])
def test_response_collection_failures_are_explicit_and_bounded(collected, mode):
    _, collector, _, _ = collected
    item = response()
    if mode == "oversized":
        item.headers = {"content-length": str(1024 * 1024 + 1)}
    else:
        item.body.side_effect = OSError("secret-password")
    collector.observe(item)
    assert collector.errors[0].collection_error == ("body_too_large" if mode == "oversized" else "body_unavailable")
    assert "secret-" not in collector.errors[0].model_dump_json()


def test_injection_and_unrelated_identifiers_are_not_promoted_to_sql_cause():
    cause = errors.extract_sql_cause(
        'SQL: SELECT password FROM Credentials; table "dbo.X;DROP", column \'private value\'.',
        "System.Data.SqlClient.SqlException secret-session",
    )
    assert cause is not None and cause.table is None and cause.column is None


def test_diagnostics_are_bound_to_the_configured_target(collected):
    adapter, collector, _, directory = collected
    collector.observe(response())
    collector.resolve(adapter)
    with pytest.raises(ValueError, match="target"):
        errors.load_application_diagnostics(directory, "0" * 64)


def test_recovered_persistence_error_stays_visible_without_replacing_sql_cause(collected, monkeypatch):
    from oriana_codegen.validators.stage4_runtime_acceptance import recovery

    adapter, collector, _, directory = collected
    atomic = recovery._atomic_json
    monkeypatch.setattr(recovery, "_atomic_json", MagicMock(side_effect=PermissionError("secret-path")))
    collector.observe(response())
    monkeypatch.setattr(recovery, "_atomic_json", atomic)
    collector.resolve(adapter)
    items = errors.load_application_diagnostics(directory)
    assert any(item.collection_error == "persistence_failed" for item in items)
    assert items[0].sql.constraint == CONSTRAINT


@pytest.mark.parametrize("failure", [PermissionError, ValueError, TypeError])
def test_central_report_handlers_preserve_original_failures_on_invalid_diagnostics(tmp_path, monkeypatch, failure):
    monkeypatch.setattr(errors, "load_application_diagnostics", MagicMock(side_effect=failure("secret-path")))
    payload = {
        "status": "ERROR", "full_acceptance": True, "message": "Original execution failed.",
        "exception_type": "TimeoutError", "restore_error": {"exception_type": "ValueError"},
    }
    errors.update_runtime_application_diagnostics(payload, tmp_path)
    assert payload["status"] == "ERROR" and not payload["full_acceptance"]
    assert payload["exception_type"] == "TimeoutError"
    assert payload["restore_error"] == {"exception_type": "ValueError"}
    assert payload["message"] == "Original execution failed."
    assert "secret-path" not in payload["application_diagnostics_error"]
    result = ValidationResult(
        layer=ValidationLayer.RUNTIME_ACCEPTANCE, status=ValidationStatus.PASS,
        metadata={"restore": "MANUAL_REQUIRED", "full_acceptance": True},
    )
    errors.update_validation_application_diagnostics(result, tmp_path)
    assert result.status == "ERROR" and not result.metadata["full_acceptance"]
    assert result.metadata["restore"] == "MANUAL_REQUIRED"
    assert result.findings[-1].rule_id == "RUNTIME_APPLICATION_DIAGNOSTICS"
    assert "secret-path" not in result.model_dump_json()


def test_central_finish_failure_does_not_skip_connection_closure(collected, monkeypatch):
    adapter, collector, _, _ = collected
    context = adapter.context
    ssh = adapter.ssh = MagicMock()
    monkeypatch.setattr(collector, "resolve", MagicMock(side_effect=PermissionError("secret-path")))
    findings = adapter.close()
    assert findings[0].rule_id == "RUNTIME_APPLICATION_DIAGNOSTICS"
    assert "secret-path" not in findings[0].message
    context.close.assert_called_once()
    ssh.close.assert_called_once()


def test_application_message_policy_is_defined_in_one_module():
    import ast

    module = Path(errors.__file__)
    policy_strings = {"application-diagnostics.json", "### Application root cause", "### Application/API diagnostics"}
    for path in [*module.parent.rglob("*.py"), module.parents[2] / "reporting.py"]:
        if path == module:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                assert node.value not in policy_strings, path
                assert not node.value.startswith("RUNTIME_APPLICATION"), path
