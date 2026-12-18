import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, call

import pytest

from oriana_codegen.validators.inventory import build_inventory
from oriana_codegen.validators.stage4_runtime_acceptance.connection import _ProbeFailure
from oriana_codegen.validators.stage4_runtime_acceptance.deployment import RuntimeDeployment
from oriana_codegen.validators.stage4_runtime_acceptance.recovery import (
    FixtureRecovery,
    FixtureTable,
    finalize_runtime,
    observe_runtime_page,
    response_identity,
)

PREFIX = "s4_" + "a" * 32 + "_"
LABEL_HASH = "F" * 64
TABLES = (
    FixtureTable("Child", "ChildID", "BusinessObjectChild", ("Title",)),
    FixtureTable("Parent", "ParentID", "BusinessObjectParent", ("Title",)),
)


def native_response(**changes):
    response = MagicMock(status=200, url="https://application.invalid/api/CreateFormData")
    response.request.post_data_json = {"BusinessObjectType": "BusinessObjectChild"}
    response.json.return_value = {"BusinessObject": {
        "UniqueID": "ChildID", "AllFields": {"ChildID": 7, "ParentID": 1},
    }}
    for key, value in changes.items():
        setattr(response, key, value)
    response.request.url = response.url
    response.request.method = "POST"
    return response


@pytest.fixture
def recovery(tmp_path, monkeypatch):
    adapter = MagicMock()
    adapter.environment.config.target.xml_root = r"C:\Test\XML"
    adapter.environment.config.target.target_id = "isolated-test"
    adapter.environment.config.target.sql_server = "test-server"
    adapter.environment.config.target.sql_database = "test-database"
    adapter.environment.config.target.sql_auth = "integrated"
    adapter.environment.config.timeout_seconds = 5
    deployment = RuntimeDeployment(adapter, MagicMock(), tmp_path, [(b"forward", b"inverse")], deploy=True)
    deployment.locked = True
    deployment.sftp = MagicMock()
    query = MagicMock(return_value={"sha256": LABEL_HASH})
    monkeypatch.setattr(FixtureRecovery, "_query", query)
    tracker = FixtureRecovery(deployment, TABLES, PREFIX)
    tracker.label_hash = LABEL_HASH
    tracker.table_hashes = {table.qualified: LABEL_HASH for table in TABLES}
    tracker.state = "tracking"
    deployment.business_recovery = tracker
    query.reset_mock()
    return deployment, tracker, adapter, query


@pytest.mark.parametrize("value", [7, "7"])
def test_native_primary_key_is_captured_without_nested_foreign_keys(value):
    response = native_response()
    response.json.return_value["BusinessObject"]["AllFields"]["ChildID"] = value
    assert response_identity(response, "BusinessObjectChild", "ChildID") == {7}


def test_native_asmx_request_and_response_envelopes_are_unwrapped():
    response = native_response()
    response.request.post_data_json = {"requestJson": json.dumps(response.request.post_data_json)}
    response.json.return_value = {"d": json.dumps(response.json.return_value)}
    assert response_identity(response, "BusinessObjectChild", "ChildID") == {7}


@pytest.mark.parametrize("enveloped", [False, True])
def test_native_save_action_binding_is_shared_by_tracking_and_response_identity(recovery, enveloped):
    _, tracker, _, _ = recovery
    response = native_response(url="https://application.invalid/api/SaveData")
    payload = {"Actions": [{"ActionType": "Save", "BusinessObject": {
        "BusinessObjectType": "BusinessObjectChild", "BusinessObjectID": 7,
        "AllFields": {"Title": "Fixture", "ParentID": 1},
    }}], "SaveDataMode": 1, "FormName": "FormExample"}
    response.request.post_data_json = {"requestJson": json.dumps(payload)} if enveloped else payload
    tracker.observe_request(response.request)
    assert tracker.write_operations[-1]["business_object"] == "BusinessObjectChild"
    assert tracker.write_operations[-1]["state"] == "send_started"
    assert tracker.identities["BusinessObjectChild"] == set()
    tracker.observe_response(response)
    assert tracker.write_operations[-1]["state"] == "acknowledged"
    assert tracker.identities["BusinessObjectChild"] == {7}
    assert response_identity(response, "BusinessObjectChild", "ChildID") == {7}


@pytest.mark.parametrize("defect", [
    "empty", "multiple", "not_list", "not_object", "invalid_action", "missing_object",
    "missing_binding", "invalid_binding", "unknown", "conflicting_root",
])
def test_native_save_action_rejects_ambiguous_or_unregistered_bindings(recovery, defect):
    deployment, tracker, _, _ = recovery
    response = native_response(url="https://application.invalid/api/SaveData")
    action = {"ActionType": "Save", "BusinessObject": {"BusinessObjectType": "BusinessObjectChild"}}
    payload = {"Actions": [action]}
    if defect == "empty":
        payload["Actions"] = []
    elif defect == "multiple":
        payload["Actions"] = [action, action]
    elif defect == "not_list":
        payload["Actions"] = action
    elif defect == "not_object":
        payload["Actions"] = [None]
    elif defect == "invalid_action":
        action["ActionType"] = "Unknown"
    elif defect == "missing_object":
        action.pop("BusinessObject")
    elif defect == "missing_binding":
        action["BusinessObject"].pop("BusinessObjectType")
    elif defect == "invalid_binding":
        action["BusinessObject"]["BusinessObjectType"] = 1
    elif defect == "unknown":
        action["BusinessObject"]["BusinessObjectType"] = "BusinessObjectUnregistered"
    else:
        payload["BusinessObjectType"] = "BusinessObjectParent"
    response.request.post_data_json = {"requestJson": json.dumps(payload)}
    with pytest.raises(_ProbeFailure):
        tracker.observe_request(response.request)
    assert deployment.recovery_required and deployment.locked
    assert tracker.write_operations[-1]["state"] == "uncertain"
    assert tracker.write_operations[-1]["business_object"] is None
    assert response_identity(response, "BusinessObjectChild", "ChildID") == set()


@pytest.mark.parametrize("key_type, identity", [
    ("int", 7), ("uniqueidentifier", "12345678-1234-1234-1234-123456789abc"),
])
def test_native_save_action_accepts_arbitrary_names_and_primary_key_types(key_type, identity):
    response = native_response(url="https://application.invalid/api/SaveData")
    business_object = "BusinessObject_ArbitraryName_92"
    key = "ArbitraryKey"
    response.request.post_data_json = {"Actions": [{"ActionType": "Save", "BusinessObject": {
        "BusinessObjectType": business_object,
    }}]}
    response.json.return_value = {"d": json.dumps({"BusinessObject": {
        "UniqueID": key, "AllFields": {key: identity, "ForeignKey": 999},
    }})}
    assert response_identity(response, business_object, key, key_type) == {identity}


@pytest.mark.parametrize("body", [{}, {"BusinessObject": {"UniqueID": "ParentID", "AllFields": {"ParentID": 7}}}])
def test_native_save_action_request_identity_cannot_replace_response_proof(recovery, body):
    deployment, tracker, _, _ = recovery
    response = native_response(url="https://application.invalid/api/SaveData")
    response.request.post_data_json = {"Actions": [{"ActionType": "Save", "BusinessObject": {
        "BusinessObjectType": "BusinessObjectChild", "BusinessObjectID": 7,
        "AllFields": {"ChildID": 7},
    }}]}
    response.json.return_value = body
    with pytest.raises(_ProbeFailure, match="primary-key binding|success acknowledgement"):
        tracker.observe_response(response)
    assert tracker.write_operations[-1]["state"] == "uncertain"
    assert tracker.write_operations[-1]["response_ids"] == []
    assert tracker.identities["BusinessObjectChild"] == set()
    assert deployment.locked


@pytest.mark.parametrize("request_envelope", [False, True])
@pytest.mark.parametrize("response_envelope", [False, True])
@pytest.mark.parametrize("execution_time", [-1, 0, 12])
def test_native_save_return_acknowledges_only_a_previously_captured_record(
    recovery, request_envelope, response_envelope, execution_time,
):
    _, tracker, _, _ = recovery
    tracker.capture(native_response(), "BusinessObjectChild")
    response = native_response(url="https://application.invalid/api/SaveData")
    response.request.post_data_json = {"Actions": [{"ActionType": "Save", "BusinessObject": {
        "BusinessObjectType": "BusinessObjectChild", "BusinessObjectID": 7,
    }}]}
    response.json.return_value = {"Ret": 0, "Error": None, "ExecutionTime": execution_time}
    if request_envelope:
        response.request.post_data_json = {"requestJson": json.dumps(response.request.post_data_json)}
    if response_envelope:
        response.json.return_value = {"d": json.dumps(response.json.return_value)}
    tracker.observe_response(response)
    assert tracker.write_operations[-1]["state"] == "acknowledged"
    assert tracker.write_operations[-1]["response_ids"] == []
    assert tracker.identities["BusinessObjectChild"] == {7}
    assert response_identity(response, "BusinessObjectChild", "ChildID") == set()


@pytest.mark.parametrize("mode", ["unknown", "foreign", "missing", "invalid", "http_error", "create_form"])
def test_native_save_return_cannot_establish_new_ownership(recovery, mode):
    deployment, tracker, _, _ = recovery
    if mode != "unknown":
        tracker.capture(native_response(), "BusinessObjectChild")
    response = native_response(url="https://application.invalid/api/SaveData")
    business = {"BusinessObjectType": "BusinessObjectChild", "BusinessObjectID": 7}
    response.request.post_data_json = {"Actions": [{"ActionType": "Save", "BusinessObject": business}]}
    response.json.return_value = {"Ret": 0, "Error": None, "ExecutionTime": 12}
    if mode == "foreign":
        business["BusinessObjectID"] = 8
    elif mode == "missing":
        business.pop("BusinessObjectID")
    elif mode == "invalid":
        business["BusinessObjectID"] = True
    elif mode == "http_error":
        response.status = 422
    elif mode == "create_form":
        response.url = response.request.url = "https://application.invalid/api/CreateFormData"
        response.request.post_data_json = {"BusinessObjectType": "BusinessObjectChild"}
    if mode in {"missing", "invalid", "create_form"}:
        with pytest.raises(_ProbeFailure):
            tracker.observe_response(response)
    else:
        tracker.observe_response(response)
    assert tracker.write_operations[-1]["state"] == "uncertain"
    assert tracker.write_operations[-1]["response_ids"] == []
    assert tracker.identities["BusinessObjectChild"] == (set() if mode == "unknown" else {7})
    assert deployment.locked


@pytest.mark.parametrize("field,value", [
    ("Ret", 1), ("Ret", False), ("Ret", "0"),
    ("Error", {"Description": "Rejected"}), ("Error", {}), ("Error", False),
    ("ExecutionTime", -2), ("ExecutionTime", True), ("ExecutionTime", "12"),
    ("Unexpected", 7),
])
def test_native_save_return_rejects_failed_or_malformed_acknowledgements(recovery, field, value):
    _, tracker, _, _ = recovery
    tracker.capture(native_response(), "BusinessObjectChild")
    response = native_response(url="https://application.invalid/api/SaveData")
    response.request.post_data_json = {"Actions": [{"ActionType": "Save", "BusinessObject": {
        "BusinessObjectType": "BusinessObjectChild", "BusinessObjectID": 7,
    }}]}
    response.json.return_value = {"Ret": 0, "Error": None, "ExecutionTime": 12, field: value}
    with pytest.raises(_ProbeFailure, match="success acknowledgement"):
        tracker.observe_response(response)
    assert tracker.write_operations[-1]["state"] == "uncertain"
    assert tracker.identities["BusinessObjectChild"] == {7}


@pytest.mark.parametrize("missing", ["Ret", "Error", "ExecutionTime"])
def test_native_save_return_requires_complete_acknowledgement(missing):
    response = native_response(url="https://application.invalid/api/SaveData")
    response.json.return_value = {"Ret": 0, "Error": None, "ExecutionTime": 12}
    response.json.return_value.pop(missing)
    with pytest.raises(_ProbeFailure, match="success acknowledgement"):
        response_identity(response, "BusinessObjectChild", "ChildID")


def test_native_save_return_diagnostics_do_not_expose_raw_response_values():
    response = native_response(url="https://application.invalid/api/SaveData")
    response.json.return_value = {
        "Ret": "private-native-value", "Error": {"Description": "private-native-value"}, "ExecutionTime": 12,
    }
    with pytest.raises(_ProbeFailure, match="Ret=str; Error=dict, ExecutionTime=int") as failure:
        response_identity(response, "BusinessObjectChild", "ChildID")
    assert "private-native-value" not in str(failure.value)


def test_native_save_return_acknowledges_existing_guid_without_inventing_an_identity(recovery):
    _, tracker, _, _ = recovery
    identity = "12345678-1234-1234-1234-123456789abc"
    tracker.tables = (replace(TABLES[0], key_type="uniqueidentifier"), TABLES[1])
    tracker.identities["BusinessObjectChild"].add(identity)
    response = native_response(url="https://application.invalid/api/SaveData")
    response.request.post_data_json = {"Actions": [{"ActionType": "Save", "BusinessObject": {
        "BusinessObjectType": "BusinessObjectChild", "BusinessObjectID": identity.upper(),
    }}]}
    response.json.return_value = {"Ret": 0, "Error": None, "ExecutionTime": 12}
    tracker.observe_response(response)
    assert tracker.write_operations[-1]["state"] == "acknowledged"
    assert tracker.write_operations[-1]["response_ids"] == []
    assert tracker.identities["BusinessObjectChild"] == {identity}


@pytest.mark.parametrize("value", [
    "f394fc9f-6d3e-4e31-bd8b-63933bf9210a", "F394FC9F-6D3E-4E31-BD8B-63933BF9210A",
])
def test_native_guid_primary_key_is_captured_without_nested_foreign_keys(value):
    response = native_response()
    response.json.return_value["BusinessObject"]["AllFields"] = {
        "ChildID": value, "ParentID": "e27139ce-6d0f-4737-9c2a-ae06e52f2032",
    }
    assert response_identity(response, "BusinessObjectChild", "ChildID", "uniqueidentifier") == {
        "f394fc9f-6d3e-4e31-bd8b-63933bf9210a",
    }


@pytest.mark.parametrize("value", ["not-json", "[]", None])
def test_invalid_native_envelope_is_not_silently_ignored(value):
    response = native_response()
    response.request.post_data_json = {"requestJson": value}
    with pytest.raises(_ProbeFailure, match="envelope"):
        response_identity(response, "BusinessObjectChild", "ChildID")


@pytest.mark.parametrize("mode", ["failed_http", "wrong_object", "wrong_endpoint"])
def test_unrelated_or_failed_responses_cannot_prove_ownership(mode):
    response = native_response()
    if mode == "failed_http":
        response.status = 422
    elif mode == "wrong_object":
        response.request.post_data_json["BusinessObjectType"] = "BusinessObjectOther"
    else:
        response.url = "https://application.invalid/api/GetDataSet"
    assert response_identity(response, "BusinessObjectChild", "ChildID") == set()
    response.json.assert_not_called()


@pytest.mark.parametrize("value", [None, True, 0, -1, 7.0, "7.0", "7;DELETE", 2**63])
def test_invalid_primary_keys_are_explicit_errors(value):
    response = native_response()
    response.json.return_value["BusinessObject"]["AllFields"]["ChildID"] = value
    with pytest.raises(_ProbeFailure, match="integer primary key"):
        response_identity(response, "BusinessObjectChild", "ChildID")


def test_wrong_primary_key_binding_cannot_capture_parent_id():
    response = native_response()
    response.json.return_value["BusinessObject"]["UniqueID"] = "ParentID"
    with pytest.raises(_ProbeFailure, match="primary-key binding"):
        response_identity(response, "BusinessObjectChild", "ChildID")


def test_draft_identity_is_persisted_before_cleanup(recovery):
    deployment, tracker, _, _ = recovery
    assert tracker.capture(native_response(), "BusinessObjectChild") == {7}
    journal = json.loads((deployment.directory / "fixture-recovery.json").read_bytes())
    assert journal["tables"][0]["response_ids"] == [7]
    assert journal["state"] == "tracking"
    assert tracker.identities["BusinessObjectParent"] == set()


def test_shared_baseline_detects_drift_without_application_callback(recovery, monkeypatch):
    from oriana_codegen.validators.stage4_runtime_acceptance.recovery import RecoveryBaselines

    deployment, _, _, _ = recovery
    query = MagicMock(return_value={"rows": [{"id": 1}]})
    monkeypatch.setattr(RecoveryBaselines, "_query", query)
    deployment.capture_baseline("SELECT approved_baseline FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;")
    deployment.verify_baselines()
    query.return_value = {"rows": [{"id": 2}]}
    with pytest.raises(_ProbeFailure, match="baseline differs"):
        deployment.verify_baselines()
    assert deployment.locked


def test_catalog_baseline_is_generic_and_requires_complete_visibility(recovery, monkeypatch):
    from oriana_codegen.validators.stage4_runtime_acceptance.recovery import RecoveryBaselines

    deployment, _, _, _ = recovery
    query = MagicMock(return_value={"visible": 0})
    monkeypatch.setattr(RecoveryBaselines, "_query", query)
    with pytest.raises(_ProbeFailure, match="metadata visibility"):
        deployment.baselines.capture_catalog()
    assert deployment.baselines.entries == []
    query.return_value = {"visible": 1, **{f"baseline_{index}": {"sha256": LABEL_HASH}
                                         for index in range(len(RecoveryBaselines.CATALOG_QUERIES))}}
    deployment.baselines.capture_catalog()
    assert len(deployment.baselines.entries) == len(RecoveryBaselines.CATALOG_QUERIES)
    assert any("FSYS_LabelLookup" in entry["statement"] for entry in deployment.baselines.entries)
    column_statement = next(entry["statement"] for entry in deployment.baselines.entries
                            if "JOIN sys.columns c ON c.object_id=t.object_id" in entry["statement"])
    assert "t.name AS table_name" in column_statement
    assert "c.name AS column_name" in column_statement
    deployment.verify_baselines()
    assert all("OEXP_" not in entry["statement"] for entry in deployment.baselines.entries)


def test_catalog_capture_batches_transport_without_changing_saved_fingerprints(recovery, monkeypatch):
    from oriana_codegen.validators.stage4_runtime_acceptance.recovery import RecoveryBaselines

    deployment, _, _, _ = recovery
    baselines = deployment.baselines

    def result(statement):
        if "AS [baseline_0]" in statement:
            return {"visible": 1, **{f"baseline_{index}": {"sha256": LABEL_HASH}
                                     for index in range(len(RecoveryBaselines.CATALOG_QUERIES))}}
        return {"visible": 1} if "AS visible" in statement else {"sha256": LABEL_HASH}

    query = MagicMock(side_effect=result)
    monkeypatch.setattr(baselines, "_query", query)
    baselines.capture_catalog()
    assert query.call_count == 1
    assert len(baselines.entries) == 6
    assert all(entry["sha256"] == baselines._digest({"sha256": LABEL_HASH}) for entry in baselines.entries)
    assert all(entry["statement"].endswith("AS sha256 FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;")
               for entry in baselines.entries)
    assert json.loads((deployment.directory / "recovery-baselines.json").read_bytes()) == baselines.entries


@pytest.mark.parametrize("phase", ["original", "installed", "restoring"])
def test_catalog_verification_batches_existing_evidence_and_checks_every_hash(recovery, monkeypatch, phase):
    deployment, _, _, _ = recovery
    baselines = deployment.baselines
    statements = tuple("SELECT CONVERT(varchar(64),HASHBYTES('SHA2_256',CONVERT(varbinary(max),COALESCE((" +
                       query + "),N'[]'))),2) AS sha256 FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;"
                       for query in baselines.CATALOG_QUERIES)
    baselines.entries = [{"statement": statement, "sha256": baselines._digest({"sha256": LABEL_HASH}), "phase": phase}
                         for statement in statements]
    saved = json.dumps(baselines.entries)
    payload = {"visible": 1, **{f"baseline_{index}": {"sha256": LABEL_HASH} for index in range(6)}}
    query = MagicMock(return_value=payload)
    monkeypatch.setattr(baselines, "_query", query)
    baselines.verify(phase)
    assert query.call_count == 1
    assert all(statement.removesuffix(";") in query.call_args.args[0] for statement in statements)
    assert json.dumps(baselines.entries) == saved
    for index in range(6):
        payload[f"baseline_{index}"]["sha256"] = "0" * 64
        with pytest.raises(_ProbeFailure, match="baseline differs"):
            baselines.verify(phase)
        payload[f"baseline_{index}"]["sha256"] = LABEL_HASH


@pytest.mark.parametrize("defect", [
    "invisible", "boolean_visibility", "string_visibility", "missing_visibility", "not_object",
    "missing_hash", "extra_hash", "null_payload", "extra_payload_field", "invalid_hash", "boolean_hash",
])
@pytest.mark.parametrize("operation", ["capture", "verify"])
def test_catalog_batch_failure_preserves_previous_checkpoint(recovery, monkeypatch, defect, operation):
    deployment, _, _, _ = recovery
    baselines = deployment.baselines
    payload = {"visible": 1, **{f"baseline_{index}": {"sha256": LABEL_HASH} for index in range(6)}}
    if defect == "invisible":
        payload = {"visible": 0}
    elif defect == "boolean_visibility":
        payload["visible"] = True
    elif defect == "string_visibility":
        payload["visible"] = "1"
    elif defect == "missing_visibility":
        payload.pop("visible")
    elif defect == "not_object":
        payload = []
    elif defect == "missing_hash":
        payload.pop("baseline_5")
    elif defect == "extra_hash":
        payload["baseline_6"] = {"sha256": LABEL_HASH}
    elif defect == "null_payload":
        payload["baseline_5"] = None
    elif defect == "extra_payload_field":
        payload["baseline_5"]["extra"] = "unexpected"
    elif defect == "invalid_hash":
        payload["baseline_5"]["sha256"] = "invalid"
    else:
        payload["baseline_5"]["sha256"] = True
    baselines.entries = [{"statement": statement, "sha256": "0" * 64, "phase": "restoring"}
                         for statement in baselines._catalog_statements()]
    baselines.save()
    path = deployment.directory / "recovery-baselines.json"
    saved = path.read_bytes()
    monkeypatch.setattr(baselines, "_query", MagicMock(return_value=payload))
    with pytest.raises(_ProbeFailure):
        if operation == "capture":
            baselines.capture_catalog(phase="restoring")
        else:
            baselines.verify("restoring")
    assert path.read_bytes() == saved
    assert baselines.entries == json.loads(saved)
    assert deployment.locked


@pytest.mark.parametrize("operation", ["capture", "verify"])
@pytest.mark.parametrize("error", [TimeoutError(), OSError(), _ProbeFailure("RUNTIME_SQL_JSON", "Invalid JSON.")])
def test_catalog_transport_failure_preserves_checkpoint_without_retry(recovery, monkeypatch, operation, error):
    deployment, _, _, _ = recovery
    baselines = deployment.baselines
    baselines.entries = [{"statement": baselines._catalog_statements()[0], "sha256": "0" * 64,
                          "phase": "restoring"}]
    baselines.save()
    path = deployment.directory / "recovery-baselines.json"
    saved = path.read_bytes()
    query = MagicMock(side_effect=error)
    monkeypatch.setattr(baselines, "_query", query)
    with pytest.raises(type(error)):
        if operation == "capture":
            baselines.capture_catalog(phase="restoring")
        else:
            baselines.verify("restoring")
    query.assert_called_once()
    assert path.read_bytes() == saved
    assert baselines.entries == json.loads(saved)
    assert deployment.locked


def test_empty_catalog_verification_makes_no_remote_call(recovery, monkeypatch):
    deployment, _, _, _ = recovery
    query = MagicMock()
    monkeypatch.setattr(deployment.baselines, "_query", query)
    deployment.baselines.verify()
    query.assert_not_called()


def test_catalog_batch_preserves_custom_query_order_and_ignores_other_phases(recovery, monkeypatch):
    deployment, _, _, _ = recovery
    baselines = deployment.baselines
    custom = "SELECT reviewed_query FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;"
    statement = baselines._catalog_statements()[2]
    digest = baselines._digest({"sha256": LABEL_HASH})
    baselines.entries = [
        {"statement": custom, "sha256": digest},
        {"statement": statement, "sha256": digest},
        {"statement": "SELECT excluded_phase", "sha256": digest, "phase": "installed"},
        {"statement": custom, "sha256": digest},
    ]
    query = MagicMock(side_effect=[{"sha256": LABEL_HASH},
                                  {"visible": 1, "baseline_0": {"sha256": LABEL_HASH}},
                                  {"sha256": LABEL_HASH}])
    monkeypatch.setattr(baselines, "_query", query)
    baselines.verify()
    assert query.call_count == 3
    assert query.call_args_list[0] == call(custom)
    assert query.call_args_list[2] == call(custom)
    assert "excluded_phase" not in query.call_args_list[1].args[0]
    assert "HAS_PERMS_BY_NAME" in query.call_args_list[1].args[0]


def test_recovery_facade_preserves_shared_implementation_exports():
    from oriana_codegen.validators.stage4_runtime_acceptance import (
        evidence,
        recovery,
        recovery_fixtures,
        recovery_state,
    )

    assert recovery.FixtureRecovery is recovery_fixtures.FixtureRecovery
    assert recovery.FixtureTable is recovery_fixtures.FixtureTable
    assert recovery.runtime_fixture_prefix is recovery_fixtures.runtime_fixture_prefix
    assert recovery.observe_runtime_page is recovery_fixtures.observe_runtime_page
    assert recovery.RecoveryBaselines is recovery_state.RecoveryBaselines
    assert recovery.load_recovery_session is recovery_state.load_recovery_session
    assert recovery._atomic_json is evidence.write_json


def test_shared_json_writer_preserves_custom_serialization_and_temporary_path(tmp_path, monkeypatch):
    from decimal import Decimal

    from oriana_codegen.validators.stage4_runtime_acceptance.evidence import write_json

    destination = tmp_path / "business-journal.json"
    temporary = destination.with_suffix(".json.tmp")
    original_replace = Path.replace
    replacements = []

    def replace_file(source, target):
        replacements.append((source, target))
        return original_replace(source, target)

    def encode(value):
        assert isinstance(value, Decimal)
        return str(value)

    monkeypatch.setattr(Path, "replace", replace_file)
    write_json(destination, {"amount": Decimal("1.20")}, temporary=temporary, default=encode)
    assert json.loads(destination.read_bytes()) == {"amount": "1.20"}
    assert replacements == [(temporary, destination)]
    assert not temporary.exists()


@pytest.mark.parametrize("winerror", [5, 32, 33])
def test_atomic_json_retries_transient_windows_file_lock(tmp_path, monkeypatch, winerror):
    from oriana_codegen.validators.stage4_runtime_acceptance.recovery import _atomic_json

    destination = tmp_path / "deployment-journal.json"
    destination.write_text('{"state":"before"}', encoding="utf-8")
    original_replace = Path.replace
    attempts = []

    def replace_file(source, target):
        attempts.append(source.read_bytes())
        if len(attempts) == 1:
            error = PermissionError("File is temporarily locked")
            error.winerror = winerror
            raise error
        return original_replace(source, target)

    monkeypatch.setattr(Path, "replace", replace_file)
    _atomic_json(destination, {"state": "after"})
    assert len(attempts) == 2
    assert attempts[0] == attempts[1]
    assert json.loads(destination.read_bytes()) == {"state": "after"}


@pytest.mark.parametrize("winerror,expected_attempts", [(5, 3), (32, 3), (33, 3), (None, 1)])
def test_atomic_json_preserves_old_evidence_after_permanent_replace_failure(
    tmp_path, monkeypatch, winerror, expected_attempts,
):
    from oriana_codegen.validators.stage4_runtime_acceptance.recovery import _atomic_json

    destination = tmp_path / "deployment-journal.json"
    original = b'{"state":"before"}'
    destination.write_bytes(original)
    error = PermissionError("Replacement denied")
    if winerror is not None:
        error.winerror = winerror
    replace_file = MagicMock(side_effect=error)
    monkeypatch.setattr(Path, "replace", replace_file)
    with pytest.raises(PermissionError, match="Replacement denied"):
        _atomic_json(destination, {"state": "after"})
    assert replace_file.call_count == expected_attempts
    assert destination.read_bytes() == original
    assert json.loads(destination.with_suffix(".tmp").read_bytes()) == {"state": "after"}


def test_native_request_without_response_is_durable_and_uncertain(recovery):
    deployment, tracker, _, _ = recovery
    request = native_response().request
    request.url = "https://application.invalid/api/CreateFormData"
    request.method = "POST"
    tracker.observe_request(request)
    journal = json.loads((deployment.directory / "fixture-recovery.json").read_bytes())
    assert journal["writes_attempted"]
    assert journal["write_operations"] == [{
        "id": 1, "operation": "CreateFormData", "business_object": "BusinessObjectChild",
        "state": "send_started", "response_ids": [],
    }]
    tracker.observe_request_failed(request)
    journal = json.loads((deployment.directory / "fixture-recovery.json").read_bytes())
    assert journal["write_operations"][0]["state"] == "uncertain"
    assert tracker.identities["BusinessObjectChild"] == set()


@pytest.mark.parametrize("mode", ["success", "http_error", "invalid_body", "journal_error"])
def test_native_response_updates_only_its_own_write_operation(recovery, monkeypatch, mode):
    deployment, tracker, _, _ = recovery
    missing = native_response().request
    tracker.observe_request(missing)
    response = native_response()
    tracker.observe_request(response.request)
    if mode == "http_error":
        response.status = 503
    elif mode == "invalid_body":
        response.json.return_value = {}
    elif mode == "journal_error":
        monkeypatch.setattr(tracker, "journal", MagicMock(side_effect=PermissionError("private journal")))
    if mode in {"invalid_body", "journal_error"}:
        with pytest.raises(_ProbeFailure if mode == "invalid_body" else PermissionError):
            tracker.observe_response(response)
    else:
        tracker.observe_response(response)
    assert tracker.write_operations[0]["state"] == "send_started"
    assert tracker.write_operations[1]["state"] == ("acknowledged" if mode == "success" else "uncertain")
    assert all("private" not in json.dumps(entry) for entry in tracker.write_operations)


def test_read_requests_do_not_create_write_operations(recovery):
    _, tracker, _, _ = recovery
    response = native_response(url="https://application.invalid/api/GetDataSet")
    tracker.observe_request(response.request)
    tracker.observe_response(response)
    assert not tracker.writes_attempted and not tracker.write_operations


@pytest.mark.parametrize("mode", ["malformed", "missing", "unregistered", "invalid_type"])
def test_unbound_native_request_is_not_discarded_and_retains_recovery_lock(recovery, mode):
    deployment, tracker, _, _ = recovery
    request = native_response().request
    request.post_data_json = ({"requestJson": "not-json"} if mode == "malformed" else
                              {} if mode == "missing" else {"BusinessObjectType": []} if mode == "invalid_type" else
                              {"BusinessObjectType": "private-unregistered-object"})
    with pytest.raises(_ProbeFailure):
        tracker.observe_request(request)
    journal = json.loads((deployment.directory / "fixture-recovery.json").read_bytes())
    assert journal["writes_attempted"] and journal["write_operations"][0]["state"] == "uncertain"
    assert journal["write_operations"][0]["business_object"] is None
    assert "private" not in json.dumps(journal)
    assert deployment.locked and deployment.recovery_required
    with pytest.raises(_ProbeFailure):
        deployment.restore()
    deployment.sftp.rmdir.assert_not_called()


def test_bound_native_mutation_without_identity_response_stays_unresolved(recovery):
    _, tracker, _, _ = recovery
    response = native_response(url="https://application.invalid/api/ExecuteAction")
    tracker.observe_request(response.request)
    tracker.observe_response(response)
    assert tracker.write_operations[0]["state"] == "uncertain"
    assert tracker.writes_attempted and not tracker.cleaned


def test_cleanup_checks_all_ownership_before_child_first_deletes(recovery):
    deployment, tracker, adapter, query = recovery
    tracker.capture(native_response(), "BusinessObjectChild")
    query.return_value = {"remaining": 0}
    deployment.sql_uncertain = True
    context = adapter.context
    deployment.reconcile_business_writes()
    statement = query.call_args.args[0]
    assert "BEGIN TRANSACTION" in statement and "COMMIT;" in statement
    assert statement.count("WITH(TABLOCKX,HOLDLOCK)") == 2
    assert "VIEW DEFINITION" in statement and "External fixture reference" in statement
    assert LABEL_HASH in statement and "UPDLOCK,HOLDLOCK" in statement
    assert "[ChildID] IN (7)" in statement and PREFIX in statement
    assert "CONVERT(varbinary(max),LEFT(" in statement
    assert statement.rindex("Unowned or changed baseline row") < statement.index("DELETE FROM")
    assert statement.index("DELETE FROM [dbo].[Child]") < statement.index("DELETE FROM [dbo].[Parent]")
    assert "DELETE FROM [dbo].[Child] WHERE" in statement
    context.close.assert_called_once()
    assert adapter.page is None and adapter.context is None
    assert tracker.cleaned and not deployment.sql_uncertain
    assert json.loads((deployment.directory / "fixture-recovery.json").read_bytes())["state"] == "cleaned"


def test_lost_response_is_resolved_only_by_verified_guarded_recovery(recovery):
    deployment, tracker, _, query = recovery
    request = native_response().request
    tracker.observe_request(request)
    tracker.observe_request_failed(request)
    query.side_effect = _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "Unknown row")
    with pytest.raises(_ProbeFailure):
        deployment.reconcile_business_writes()
    assert tracker.write_operations[0]["state"] == "uncertain"
    assert deployment.locked and not tracker.cleaned
    query.reset_mock()
    query.side_effect = lambda statement: {"present": 1} if "AS present" in statement else {"sha256": LABEL_HASH}
    deployment.reconcile_business_writes()
    assert tracker.write_operations[0]["state"] == "resolved"
    assert not deployment.sql_uncertain and tracker.cleaned
    assert all("DELETE FROM" not in invocation.args[0] for invocation in query.call_args_list)


@pytest.mark.parametrize("result", [{}, {"remaining": 1}, {"remaining": False}])
def test_unconfirmed_cleanup_does_not_clear_uncertainty(recovery, result):
    deployment, tracker, _, query = recovery
    query.return_value = result
    with pytest.raises(_ProbeFailure):
        deployment.reconcile_business_writes()
    assert deployment.sql_uncertain and deployment.locked and not tracker.cleaned


def test_unknown_rows_or_label_drift_prevent_restore(recovery, monkeypatch):
    deployment, tracker, _, query = recovery
    query.side_effect = _ProbeFailure("RUNTIME_REMOTE_COMMAND", "Unowned fixture row.")
    restore_xml = MagicMock()
    monkeypatch.setattr(deployment, "_restore_xml", restore_xml)
    with pytest.raises(_ProbeFailure):
        deployment.restore()
    assert deployment.locked and deployment.sql_uncertain and not tracker.cleaned
    restore_xml.assert_not_called()
    deployment.sftp.rmdir.assert_not_called()


def test_unwritable_recovery_journal_prevents_unlogged_cleanup(recovery, monkeypatch):
    deployment, tracker, _, query = recovery
    monkeypatch.setattr(tracker, "journal", MagicMock(side_effect=PermissionError("private journal failure")))
    with pytest.raises(PermissionError):
        deployment.reconcile_business_writes()
    query.assert_not_called()
    assert deployment.locked and not tracker.cleaned


def test_corrupt_primary_key_evidence_cannot_be_interpolated_into_cleanup_sql(recovery, monkeypatch):
    deployment, tracker, _, query = recovery
    monkeypatch.setattr(tracker, "identities", {"BusinessObjectChild": {"7;DELETE"}, "BusinessObjectParent": set()})
    with pytest.raises(_ProbeFailure, match="evidence is invalid"):
        deployment.reconcile_business_writes()
    query.assert_not_called()
    assert deployment.locked and not tracker.cleaned


@pytest.mark.parametrize("browser_fails", [False, True])
def test_writer_close_fallback_is_required_before_any_cleanup(recovery, browser_fails):
    deployment, tracker, adapter, query = recovery
    adapter.context.close.side_effect = OSError("private context")
    if browser_fails:
        adapter.browser.close.side_effect = OSError("private browser")
        with pytest.raises(OSError):
            deployment.reconcile_business_writes()
        query.assert_not_called()
        assert deployment.locked and not tracker.cleaned
    else:
        query.return_value = {"remaining": 0}
        deployment.reconcile_business_writes()
        assert tracker.cleaned
    adapter.browser.close.assert_called_once()
    assert any(item.operation == "close_browser_context" for item in deployment.diagnostics)


def test_common_restore_reconciles_then_restores_then_verifies_before_unlock(recovery, monkeypatch):
    deployment, tracker, adapter, query = recovery
    events = []
    adapter.context.close.side_effect = lambda: events.append("close_writers")
    query.side_effect = lambda statement: events.append("cleanup") or {"remaining": 0}
    monkeypatch.setattr(deployment, "_restore_xml", lambda: events.append("restore_xml"))
    monkeypatch.setattr(deployment, "_sql", lambda content, name: events.append("restore_sql"))
    monkeypatch.setattr(tracker, "verify_original", lambda: events.append("verify_discovered_baseline"))
    deployment.sql_attempts = 1
    deployment.sql_uncertain = True
    monkeypatch.setattr(deployment, "verify_baselines", lambda: events.append("verify_baseline"))
    deployment.sftp.rmdir.side_effect = lambda path: events.append("unlock")
    deployment.restore()
    assert events == ["close_writers", "cleanup", "restore_xml", "restore_sql", "verify_discovered_baseline", "verify_baseline", "unlock"]
    assert tracker.cleaned and not deployment.locked and not deployment.sql_uncertain
    query.assert_called_once()


@pytest.mark.parametrize("primary_key", [
    [], None, [{"name": "ChildID", "type_name": "nvarchar"}],
    [{"name": "ChildID", "type_name": "int"}, {"name": "OtherID", "type_name": "int"}],
])
def test_unverifiable_primary_key_metadata_is_rejected(recovery, primary_key):
    _, tracker, _, query = recovery
    query.return_value = {"primary_key": primary_key, "markers": [], "parents": []}
    with pytest.raises(_ProbeFailure):
        tracker.initialize()


def test_query_uses_stdin_and_existing_auth_builder_without_exposing_bad_output(tmp_path):
    adapter = MagicMock()
    adapter.environment.config.target = SimpleNamespace(
        sql_server="server", sql_database="database", sql_auth="integrated", xml_root=r"C:\Test\XML",
    )
    adapter.environment.config.timeout_seconds = 5
    deployment = RuntimeDeployment(adapter, MagicMock(), tmp_path, [], deploy=True)
    tracker = FixtureRecovery(deployment, TABLES, PREFIX)
    statement = "SELECT N'unique SQL payload' AS example;"
    adapter._command.return_value = '{"value":1}'
    assert tracker._query(statement) == {"value": 1}
    command = adapter._command.call_args.args[0]
    assert statement not in command
    assert adapter._command.call_args.kwargs["input_text"] == statement
    assert "SqlConnectionStringBuilder" in command and "[Console]::In.ReadToEnd()" in command
    adapter._command.return_value = "private SQL output"
    with pytest.raises(_ProbeFailure) as failure:
        tracker._query(statement)
    assert "private" not in str(failure.value)


@pytest.fixture(params=[
    (name, key_type) for name in ("AstralInventory", "ResearchArchive", "InvoiceDelivery")
    for key_type in ("bigint", "uniqueidentifier")
])
def discovered(recovery, tmp_path, request):
    deployment, _, adapter, query = recovery
    name, key_type = request.param
    for suffix in ("Parent", "Child", "Alias"):
        table = name + ("Parent" if suffix == "Alias" else suffix)
        (tmp_path / f"BusinessObject{name}{suffix}.xml").write_text(
            '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject">'
            f"<DataTable>[app].[{table}]</DataTable><UniqueIDColumn>Id</UniqueIDColumn>"
            "</BusinessObject>", encoding="utf-8",
        )
    deployment.inventory = build_inventory(tmp_path)
    state = {"installed": False}

    def metadata(statement):
        if "AS primary_key" in statement:
            return {
                "primary_key": [{"name": "Id", "type_name": key_type}],
                "markers": [{"name": "Description"}, {"name": "Reference"}],
                "parents": [{"schema_name": "app", "table_name": name + "Parent"}]
                if name + "Child" in statement else [],
            }
        if "AS present" in statement:
            return {"present": 1}
        if "DELETE FROM" in statement:
            return {"remaining": 0}
        if "FSYS_LabelLookup" in statement:
            return {"sha256": LABEL_HASH}
        return {"sha256": ("B" if state["installed"] else "A") * 64}

    query.side_effect = metadata
    tracker = FixtureRecovery.discover(deployment)
    assert tracker is not None
    deployment.business_recovery = tracker
    state["installed"] = True
    try:
        yield deployment, tracker, adapter, query, name, state
    finally:
        tracker.deactivate()


def test_unseen_applications_are_discovered_without_registration(discovered):
    deployment, tracker, adapter, _, name, _ = discovered
    assert tracker.state == "prepared"
    assert tracker.original_tables == {
        f"[app].[{name}Parent]": "A" * 64, f"[app].[{name}Child]": "A" * 64,
    }
    tracker.initialize()
    assert [table.table for table in tracker.tables] == [name + "Child", name + "Parent"]
    assert all(table.marker_columns == ("Description", "Reference") for table in tracker.tables)
    assert tracker.identities["BusinessObject" + name + "Parent"] is tracker.identities["BusinessObject" + name + "Alias"]
    callbacks = dict(item.args for item in adapter.page.on.call_args_list)
    assert set(callbacks) == {"request", "requestfailed", "response"}
    for event, operation, observer in (
        ("request", "observe_native_request", tracker.observe_request),
        ("requestfailed", "observe_native_request_failed", tracker.observe_request_failed),
        ("response", "observe_native_response", tracker.observe_response),
    ):
        assert callbacks[event].func == tracker._observe_event
        assert callbacks[event].args == (operation, observer)
    assert adapter.page.on.call_count == 3
    assert json.loads((deployment.directory / "fixture-recovery.json").read_bytes())["table_baselines"] == tracker.table_hashes


def test_discovery_preserves_seed_baselines_and_captures_unmarked_alias_drafts(discovered):
    deployment, tracker, _, query, name, _ = discovered
    tracker.initialize()
    identity = "f394fc9f-6d3e-4e31-bd8b-63933bf9210a" if tracker.tables[0].key_type == "uniqueidentifier" else 81
    response = native_response()
    response.request.post_data_json = {"requestJson": json.dumps({"BusinessObjectType": "BusinessObject" + name + "Alias"})}
    response.json.return_value = {"d": json.dumps({"BusinessObject": {"UniqueID": "Id", "AllFields": {"Id": identity}}})}
    tracker.observe_response(response)
    assert tracker.identities["BusinessObject" + name + "Parent"] == {identity}
    assert tracker.writes_attempted
    tracker.cleanup()
    statement = query.call_args.args[0]
    assert "B" * 64 in statement and "A" * 64 not in statement
    expected = f"CONVERT(uniqueidentifier,N'{identity}')" if isinstance(identity, str) else "81"
    assert f"[Id] IN ({expected})" in statement and "WHERE NOT (" in statement
    assert statement.index(f"DELETE FROM [app].[{name}Child]") < statement.index(f"DELETE FROM [app].[{name}Parent]")
    assert tracker.cleaned and not deployment.sql_uncertain


def test_automatic_observation_is_target_scoped_and_deactivated_on_close(discovered):
    deployment, tracker, adapter, _, _, _ = discovered
    tracker.initialize()
    helper = MagicMock()
    helper.environment = adapter.environment
    observe_runtime_page(helper)
    observe_runtime_page(helper)
    callbacks = dict(item.args for item in helper.page.on.call_args_list)
    assert set(callbacks) == {"request", "requestfailed", "response"}
    for event, operation, observer in (
        ("request", "observe_native_request", tracker.observe_request),
        ("requestfailed", "observe_native_request_failed", tracker.observe_request_failed),
        ("response", "observe_native_response", tracker.observe_response),
    ):
        assert callbacks[event].func == tracker._observe_event
        assert callbacks[event].args == (operation, observer)
    assert helper.page.on.call_count == 3
    assert any(writer is helper for writer in tracker.writers)
    other_target = MagicMock()
    other_target.environment.config.target.model_dump_json.return_value = "different-target"
    observe_runtime_page(other_target)
    other_target.page.on.assert_not_called()
    deployment.close()
    later = MagicMock()
    later.environment = adapter.environment
    observe_runtime_page(later)
    later.page.on.assert_not_called()


@pytest.mark.parametrize("operation", ["observe_native_request", "observe_native_request_failed", "observe_native_response"])
@pytest.mark.parametrize("kind", ["probe", "value", "permission"])
def test_native_callback_preserves_original_diagnostic_and_survives_playwright_rewrite(recovery, operation, kind):
    from playwright._impl._errors import rewrite_error

    deployment, tracker, _, _ = recovery
    error = (_ProbeFailure("RUNTIME_FIXTURE_BINDING", "Native binding is invalid.") if kind == "probe" else
             ValueError("private credential details") if kind == "value" else
             PermissionError(13, "private credential details"))
    with pytest.raises(RuntimeError, match="inspect saved deployment diagnostics") as caught:
        tracker._observe_event(operation, MagicMock(side_effect=error), object())
    rewritten = rewrite_error(caught.value, "Locator.click: " + str(caught.value))
    assert type(rewritten) is RuntimeError
    assert "private" not in str(rewritten)
    diagnostic = deployment.diagnostics[-1]
    assert diagnostic.phase == "runtime" and diagnostic.operation == operation
    assert diagnostic.exception_type == type(error).__name__
    assert diagnostic.rule_id == ("RUNTIME_FIXTURE_BINDING" if kind == "probe" else None)
    saved = json.loads((deployment.directory / "deployment-diagnostics.json").read_bytes())
    assert saved[-1]["exception_type"] == type(error).__name__
    assert "private" not in json.dumps(saved)


def test_registered_native_callback_does_not_clear_unbound_write_safety(discovered):
    from playwright._impl._errors import rewrite_error

    deployment, tracker, adapter, _, _, _ = discovered
    tracker.initialize()
    helper = MagicMock()
    helper.environment = adapter.environment
    observe_runtime_page(helper)
    callbacks = dict(item.args for item in helper.page.on.call_args_list)
    request = native_response(url="https://application.invalid/api/SaveData").request
    request.post_data_json = {"requestJson": "{}"}
    with pytest.raises(RuntimeError) as caught:
        callbacks["request"](request)
    rewritten = rewrite_error(caught.value, "Locator.click: " + str(caught.value))
    assert type(rewritten) is RuntimeError
    assert deployment.recovery_required and deployment.locked
    assert tracker.write_operations[-1]["state"] == "uncertain"
    assert tracker.write_operations[-1]["business_object"] is None
    assert deployment.diagnostics[-1].rule_id == "RUNTIME_FIXTURE_BINDING"
    saved = json.loads((deployment.directory / "fixture-recovery.json").read_bytes())
    assert saved["writes_attempted"] and saved["write_operations"][-1]["state"] == "uncertain"
    with pytest.raises(_ProbeFailure):
        deployment.restore()
    assert deployment.locked
    deployment.sftp.rmdir.assert_not_called()


def test_cyclic_discovered_dependencies_are_rejected(discovered):
    _, tracker, _, query, _, _ = discovered
    query.return_value = {}
    query.side_effect = lambda statement: {
        "primary_key": [{"name": "Id", "type_name": "int"}], "markers": [],
        "parents": [{"schema_name": table.schema, "table_name": table.table} for table in tracker.tables],
    } if "AS primary_key" in statement else {"present": 1} if "AS present" in statement else {"sha256": LABEL_HASH}
    with pytest.raises(_ProbeFailure, match="Cyclic"):
        tracker.initialize()
    assert tracker.token is None


def test_cleanup_ack_error_is_independently_verified_without_replaying_deletes(recovery):
    deployment, tracker, _, query = recovery
    failure = _ProbeFailure("RUNTIME_SQL_JSON", "Cleanup acknowledgment was lost.")
    query.side_effect = [failure, {"sha256": LABEL_HASH},
                         {"present": 1}, {"sha256": LABEL_HASH},
                         {"present": 1}, {"sha256": LABEL_HASH}]
    deployment.reconcile_business_writes()
    assert tracker.cleaned and not deployment.sql_uncertain
    assert sum("DELETE FROM" in call.args[0] for call in query.call_args_list) == 1
    assert any(item.operation == "reconcile_business_writes" for item in deployment.diagnostics)


@pytest.mark.parametrize("where", ["deployment", "adapter"])
@pytest.mark.parametrize("error_type", [OSError, KeyboardInterrupt, SystemExit])
def test_common_finalizer_closes_both_resources_and_preserves_interrupts(recovery, monkeypatch, where, error_type):
    deployment, _, adapter, _ = recovery
    deployment.inventory.matches_current.return_value = True
    monkeypatch.setattr(deployment, "restore", MagicMock())
    events = []
    error = error_type("private close detail")

    def close_deployment():
        events.append("deployment")
        if where == "deployment":
            raise error

    def close_adapter():
        events.append("adapter")
        if where == "adapter":
            raise error
        return []

    monkeypatch.setattr(deployment, "close", close_deployment)
    adapter.close.side_effect = close_adapter
    result = {"status": "FAIL", "cases": [], "checks": {}}
    if error_type is OSError:
        finalize_runtime(adapter, deployment, deployment.inventory, result, deployment.directory)
    else:
        with pytest.raises(error_type) as caught:
            finalize_runtime(adapter, deployment, deployment.inventory, result, deployment.directory)
        assert caught.value is error
    assert events == ["deployment", "adapter"]
    failed_check = "deployment_close" if where == "deployment" else "connection_close"
    other_check = "connection_close" if where == "deployment" else "deployment_close"
    assert result["checks"][failed_check] == "ERROR"
    assert result["checks"][other_check] == "PASS"
    assert result["status"] == "ERROR" and result["full_acceptance"] is False
    assert result["diagnostics"][-1]["operation"] == (
        "close_deployment_connection" if where == "deployment" else "close_runtime_connections"
    )
    assert json.loads((deployment.directory / "cases.json").read_bytes()) == []
    assert "private close detail" not in json.dumps(result)


@pytest.mark.parametrize("malformed", [False, True])
def test_common_finalizer_keeps_connection_findings_and_serialization_errors(recovery, monkeypatch, malformed):
    deployment, _, adapter, _ = recovery
    monkeypatch.setattr(deployment, "restore", MagicMock())
    monkeypatch.setattr(deployment, "close", MagicMock())
    finding = MagicMock()
    finding.model_dump.return_value = {"rule_id": "RUNTIME_CONNECTION_CLEANUP"}
    if malformed:
        finding.model_dump.side_effect = ValueError("private close detail")
    adapter.close.return_value = [finding]
    result = {"status": "FAIL", "cases": [], "checks": {}}
    finalize_runtime(adapter, deployment, deployment.inventory, result, deployment.directory)
    assert result["checks"]["connection_close"] == "ERROR"
    assert result["status"] == "ERROR" and not result["full_acceptance"]
    if malformed:
        assert result["diagnostics"][-1]["operation"] == "close_runtime_connections"
    else:
        assert result["connection_findings"] == [{"rule_id": "RUNTIME_CONNECTION_CLEANUP"}]
    assert "private close detail" not in json.dumps(result)


def test_common_finalizer_cannot_accept_an_empty_case_list(tmp_path):
    adapter = MagicMock()
    adapter.close.return_value = []
    inventory = MagicMock()
    inventory.matches_current.return_value = True
    result = {"status": "PASS", "restore": "PASS", "cases": [], "checks": {}}
    finalize_runtime(adapter, None, inventory, result, tmp_path)
    assert not result["full_acceptance"]


@pytest.mark.parametrize("status", ["PASS", "FAIL", "BLOCKED", "ERROR"])
@pytest.mark.parametrize("phase", ["restore", "runtime", "deploy"])
def test_common_finalizer_preserves_verified_restore_retries_without_hiding_execution_errors(recovery, monkeypatch, status, phase):
    from oriana_codegen.validators.stage4_runtime_acceptance.diagnostics import DeploymentDiagnostic

    deployment, tracker, adapter, _ = recovery
    deployment.inventory.matches_current.return_value = True
    tracker.cleaned = True
    adapter.close.return_value = []
    monkeypatch.setattr(deployment, "close", MagicMock())

    def restore():
        deployment.locked = False

    monkeypatch.setattr(deployment, "restore", restore)
    diagnostic = DeploymentDiagnostic.from_error(OSError("private retry detail"), phase=phase, operation="restore_xml")
    deployment.diagnostics.append(diagnostic)
    result = {"status": status, "cases": [{"id": "AC1", "status": "PASS"}], "checks": {}}
    finalize_runtime(adapter, deployment, deployment.inventory, result, deployment.directory)
    assert result["restore"] == "PASS" and result["checks"]["baseline_restored"] == "PASS"
    assert result["status"] == (status if phase == "restore" else "ERROR")
    assert result["full_acceptance"] is (status == "PASS" and phase == "restore")
    assert result["diagnostics"] == [diagnostic.model_dump(exclude_none=True)]
    saved = json.loads((deployment.directory / "deployment-diagnostics.json").read_bytes())
    assert saved == result["diagnostics"]
    if phase == "restore":
        assert "restore_error" not in result
    assert "private retry detail" not in json.dumps(result)


@pytest.mark.parametrize("unsafe", ["lock", "uncertain_sql", "recovery_required"])
def test_common_finalizer_cannot_treat_unverified_restore_as_recovered(recovery, monkeypatch, unsafe):
    from oriana_codegen.validators.stage4_runtime_acceptance.diagnostics import DeploymentDiagnostic

    deployment, _, adapter, _ = recovery
    deployment.inventory.matches_current.return_value = True
    deployment.locked = unsafe == "lock"
    deployment.sql_attempts = 1
    deployment.sql_uncertain = unsafe == "uncertain_sql"
    deployment.recovery_required = unsafe == "recovery_required"
    monkeypatch.setattr(deployment, "restore", MagicMock())
    monkeypatch.setattr(deployment, "close", MagicMock())
    adapter.close.return_value = []
    deployment.diagnostics.append(DeploymentDiagnostic.from_error(OSError(), phase="restore", operation="restore_xml"))
    result = {"status": "PASS", "cases": [{"id": "AC1", "status": "PASS"}], "checks": {}}
    finalize_runtime(adapter, deployment, deployment.inventory, result, deployment.directory)
    assert result["status"] == "ERROR"
    assert result["full_acceptance"] is False


@pytest.mark.parametrize("value", [
    None, True, 7, "7", "", "00000000-0000-0000-0000-000000000000",
    "f394fc9f6d3e4e31bd8b63933bf9210a", "{f394fc9f-6d3e-4e31-bd8b-63933bf9210a}",
    "f394fc9f-6d3e-4e31-bd8b-63933bf9210a';DELETE FROM dbo.Other--",
])
def test_invalid_guid_identity_is_rejected_without_sql_coercion(value):
    response = native_response()
    response.json.return_value["BusinessObject"]["AllFields"]["ChildID"] = value
    with pytest.raises(_ProbeFailure, match="GUID primary key"):
        response_identity(response, "BusinessObjectChild", "ChildID", "uniqueidentifier")


@pytest.mark.parametrize("journal_format", ["absent", "shared", "external"])
def test_mixed_guid_and_integer_recovery_is_atomic_and_preserves_journal_ownership(recovery, journal_format):
    deployment, tracker, _, query = recovery
    tracker.tables = (replace(TABLES[0], key_type="uniqueidentifier"), TABLES[1])
    guid = "f394fc9f-6d3e-4e31-bd8b-63933bf9210a"
    response = native_response()
    response.json.return_value["BusinessObject"]["AllFields"]["ChildID"] = guid.upper()
    tracker.capture(response, "BusinessObjectChild")
    tracker.identities["BusinessObjectParent"].add(81)
    path = deployment.directory / "business-journal.json"
    if journal_format == "shared":
        path.write_text(json.dumps({"prefix": PREFIX, "pending": True}), encoding="utf-8")
    elif journal_format == "external":
        path.write_text(json.dumps({"run_id": "unrelated-format", "uncertain": True}), encoding="utf-8")
    before = path.read_bytes() if path.exists() else None
    query.return_value = {"remaining": 0}
    deployment.reconcile_business_writes()
    statement = query.call_args.args[0]
    assert f"[ChildID] IN (CONVERT(uniqueidentifier,N'{guid}'))" in statement
    assert "[ParentID] IN (81)" in statement
    assert statement.index("Unowned or changed baseline row") < statement.index("DELETE FROM")
    assert statement.index("DELETE FROM [dbo].[Child]") < statement.index("DELETE FROM [dbo].[Parent]")
    saved = json.loads((deployment.directory / "fixture-recovery.json").read_bytes())
    assert saved["tables"][0]["key_type"] == "uniqueidentifier"
    assert saved["tables"][0]["response_ids"] == [guid]
    assert saved["business_journal_format"] == journal_format
    assert tracker.cleaned and not deployment.sql_uncertain
    if journal_format == "external":
        assert path.read_bytes() == before
    elif journal_format == "shared":
        assert json.loads(path.read_bytes())["pending"] is False


@pytest.mark.parametrize("value", [
    "f394fc9f-6d3e-4e31-bd8b-63933bf9210a';DROP TABLE dbo.Other--", 7,
    "00000000-0000-0000-0000-000000000000",
])
def test_corrupt_guid_ownership_evidence_blocks_cleanup_before_sql(recovery, value):
    deployment, tracker, _, query = recovery
    tracker.tables = (replace(TABLES[0], key_type="uniqueidentifier"), TABLES[1])
    tracker.identities["BusinessObjectChild"].add(value)
    with pytest.raises(_ProbeFailure, match="evidence is invalid"):
        deployment.reconcile_business_writes()
    query.assert_not_called()
    assert deployment.locked and not tracker.cleaned


@pytest.mark.parametrize("payload", [
    {"prefix": "invalid", "pending": True}, {"prefix": PREFIX}, [], "not a journal",
])
def test_invalid_shared_journal_cannot_be_reclassified_as_external(recovery, payload):
    deployment, _, _, query = recovery
    (deployment.directory / "business-journal.json").write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(_ProbeFailure):
        deployment.reconcile_business_writes()
    query.assert_not_called()
    assert deployment.locked
