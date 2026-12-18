"""Controlled writes, bounded ownership cleanup and local UI execution."""

import base64
import hashlib
import json
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from test_runtime_connection import _write, fake_ssh, paramiko, playwright_api, rig, sandbox

from oriana_codegen import cli
from oriana_codegen.validators.stage4_runtime_acceptance import connection, forms

RealFormAdapter = forms.ControlledFormAdapter
real_sync_playwright = playwright_api.sync_playwright


@pytest.fixture
def inputs(rig, monkeypatch):
    spec = rig.sandbox.path.parent / "spec.md"
    spec.write_text("AC-1: Save name. AC-2: Reject empty name.", encoding="utf-8")
    plan = {
        "format_version": "1", "id": "FORMS", "target_id": "test-target",
        "isolated_target": True, "single_table_no_side_effects": True,
        "specification": {
            "id": "SPEC", "version": "1", "file": spec.name,
            "sha256": hashlib.sha256(spec.read_bytes()).hexdigest(),
        },
        "form": {
            "screen": {"path": "MM_Test/Screen_Test", "ready_selector": "#screen"},
            "new_selector": "#new", "form_selector": "#form", "marker_selector": "#marker",
            "save_selector": "#save", "cancel_selector": "#cancel",
            "success_selector": "#saved", "validation_selector": "#validation",
        },
        "fixture": {"table": "TestFixture", "marker_column": "RunMarker"},
        "cases": [
            {
                "id": "SAVE", "criterion_id": "AC-1", "outcome": "saved",
                "fields": {"#name": "Expected"},
                "expected": {"Name": {"type": "string", "value": "Expected"}},
            },
            {
                "id": "REJECT", "criterion_id": "AC-2", "outcome": "required_rejected",
                "fields": {"#name": ""}, "required_selector": "#name",
                "validation_text": "Name is required.",
            },
        ],
    }
    rig.plan = plan
    rig.plan_path = spec.parent / "forms.json"
    rig.journal = spec.parent / "journal.json"
    adapter = MagicMock()
    state = {}
    rig.state = state
    rig.adapter = adapter
    adapter.rows.side_effect = lambda case, marker: state.get(marker, [])

    def save(case):
        marker = adapter.open_and_fill.call_args.args[1]
        state[marker] = [{
            "Id": "17", "RunMarker": marker, "Deleted": "0" if case.outcome == "saved" else "2",
            **({"Name": "Expected"} if case.outcome == "saved" else {}),
        }]

    adapter.save_once.side_effect = save
    adapter.cleanup_row.side_effect = lambda marker, key: state.pop(marker, None)
    monkeypatch.setattr(forms, "ControlledFormAdapter", lambda readonly, plan: adapter)
    return rig


def _run(inputs, **kwargs):
    _write(inputs.sandbox.path, inputs.sandbox.config)
    _write(inputs.plan_path, inputs.plan)
    return forms.run_controlled_forms(
        inputs.sandbox.path, inputs.plan_path, inputs.journal,
        allow_test_writes=True, approved_target="test-target", **kwargs,
    )


def test_two_controls_cleanup_and_persistent_evidence(inputs):
    result = _run(inputs)
    assert result.status == "FORM_PASS"
    assert not result.full_acceptance and not result.deployment_performed
    assert [case.status for case in result.cases] == ["PASS", "PASS"]
    assert [case.committed_records for case in result.cases] == [1, 0]
    assert all(case.cleanup == "PASS" for case in result.cases)
    assert len({case.marker for case in result.cases}) == 2
    assert result.cases[0].comparisons[0].matched
    assert inputs.adapter.save_once.call_count == 2
    assert inputs.adapter.cleanup_row.call_count == 2
    assert not inputs.state
    assert json.loads(inputs.journal.read_text()) == result.model_dump(mode="json")
    assert result.plan_hash == hashlib.sha256(inputs.plan_path.read_bytes()).hexdigest()
    assert len(result.target_fingerprint) == 64
    assert result.fixture.table == "TestFixture"
    assert "secret-" not in inputs.journal.read_text()
    inputs.context.close.assert_called_once()
    inputs.ssh.close.assert_called_once()
    assert list(inputs.journal.parent.glob("*.tmp")) == []


def test_permission_blocks_before_read(monkeypatch):
    monkeypatch.setattr(forms, "_read_model", lambda *a: pytest.fail("Input read without permission"))
    result = forms.run_controlled_forms("missing", "missing", "missing")
    assert result.status == "BLOCKED"
    assert result.findings[0].rule_id == "RUNTIME_FORM_APPROVAL"


@pytest.mark.parametrize("sql_auth", ["windows", "sql"])
def test_form_sql_uses_configured_authentication(inputs, sql_auth):
    inputs.sandbox.config["target"]["sql_auth"] = sql_auth
    _write(inputs.sandbox.path, inputs.sandbox.config)
    with (inputs.sandbox.path.parent / "runtime.credentials").open("a", encoding="utf-8") as handle:
        handle.write("sql_user: dedicated-sql-user\nsql_pass: secret-sql-password\n")
    environment, findings = connection.prepare_runtime_environment(inputs.sandbox.path)
    assert findings == []
    readonly = MagicMock()
    readonly.environment = environment
    readonly._command.return_value = "1"
    adapter = RealFormAdapter(readonly, forms.ControlledFormPlan.model_validate(inputs.plan))
    assert adapter._scalar("SELECT 1;", "ocg_" + "0" * 32 + "_0") == "1"
    script = readonly._command.call_args.args[0]
    assert readonly._command.call_args.kwargs["use_sql_auth"] == (sql_auth == "sql")
    assert f"$builder['Integrated Security'] = ${'false' if sql_auth == 'sql' else 'true'}" in script
    assert "secret-sql-password" not in script


@pytest.mark.parametrize("change", [
    lambda p: p.update(isolated_target=False),
    lambda p: p.update(single_table_no_side_effects=False),
    lambda p: p["fixture"].update(table="x]; DELETE FROM secret--"),
    lambda p: p["fixture"].update(marker_column="Id"),
    lambda p: p["cases"][0]["fields"].update({"#marker": "fixed"}),
    lambda p: p["cases"][1]["fields"].update({"#name": "not empty"}),
    lambda p: p["cases"][1].pop("validation_text"),
    lambda p: p["cases"][0].update(expected={}),
    lambda p: p["cases"][0].update(expected={"Deleted": {"type": "integer", "value": "0"}}),
    lambda p: p["cases"][1].update(id="SAVE"),
    lambda p: p["cases"].pop(),
])
def test_bad_plans_never_connect(inputs, change):
    change(inputs.plan)
    result = _run(inputs)
    assert result.status == "BLOCKED"
    inputs.ssh.connect.assert_not_called()
    assert not inputs.journal.exists()


def test_target_mismatch_and_stale_spec_block(inputs):
    inputs.plan["target_id"] = "other"
    inputs.plan["specification"]["sha256"] = "0" * 64
    result = _run(inputs)
    assert result.status == "BLOCKED"
    assert {item.rule_id for item in result.findings} >= {"RUNTIME_FORM_TARGET", "RUNTIME_SPECIFICATION_VERSION"}
    inputs.ssh.connect.assert_not_called()


def test_existing_journal_is_not_overwritten(inputs):
    inputs.journal.write_text("previous evidence")
    assert _run(inputs).status == "BLOCKED"
    assert inputs.journal.read_text() == "previous evidence"
    inputs.ssh.connect.assert_not_called()


def test_no_writes_without_persisted_intent(inputs):
    def fail_before_open(_marker):
        raise OSError("secret-environment")

    inputs.adapter.check_fixture.side_effect = fail_before_open
    result = _run(inputs)
    assert result.status == "ERROR"
    inputs.adapter.open_and_fill.assert_not_called()
    inputs.adapter.cleanup_row.assert_not_called()
    assert "secret-environment" not in result.model_dump_json()


def test_baseline_collision_is_never_deleted(inputs):
    inputs.adapter.rows.side_effect = lambda case, marker: [{"Id": "1"}]
    assert _run(inputs).status == "ERROR"
    inputs.adapter.open_and_fill.assert_not_called()
    inputs.adapter.cleanup_row.assert_not_called()


def test_journal_is_written_before_open_and_save(inputs):
    def check_open(case, marker):
        data = json.loads(inputs.journal.read_text())
        current = next(item for item in data["cases"] if item["id"] == case.id)
        assert current["form_open_attempted"]
        assert not current["save_attempted"]
        assert current["marker"] == marker

    original_save = inputs.adapter.save_once.side_effect

    def check_save(case):
        data = json.loads(inputs.journal.read_text())
        current = next(item for item in data["cases"] if item["id"] == case.id)
        assert current["save_attempted"]
        original_save(case)

    inputs.adapter.open_and_fill.side_effect = check_open
    inputs.adapter.save_once.side_effect = check_save
    assert _run(inputs).status == "FORM_PASS"


def test_uncertain_save_stops_without_retry_or_delete(inputs):
    inputs.adapter.save_once.side_effect = playwright_api.TimeoutError("secret-payload")
    result = _run(inputs)
    assert result.status == "ERROR"
    assert result.cases[0].cleanup == "ERROR"
    assert result.cases[1].status == "SKIPPED"
    inputs.adapter.save_once.assert_called_once()
    inputs.adapter.cleanup_row.assert_not_called()
    assert "uncertain" in result.findings[-1].message
    assert "secret-payload" not in result.model_dump_json()


@pytest.mark.parametrize("mode", ["wrong-value", "draft-only", "missing", "rejection-committed"])
def test_business_failures_not_success(inputs, mode):
    original_save = inputs.adapter.save_once.side_effect

    def save(case):
        original_save(case)
        marker = inputs.adapter.open_and_fill.call_args.args[1]
        if case.outcome == "saved":
            if mode == "wrong-value":
                inputs.state[marker][0]["Name"] = "Wrong"
            elif mode == "draft-only":
                inputs.state[marker][0]["Deleted"] = "2"
            elif mode == "missing":
                inputs.state[marker] = []
        elif mode == "rejection-committed":
            inputs.state[marker][0]["Deleted"] = "0"

    inputs.adapter.save_once.side_effect = save
    result = _run(inputs)
    assert result.status == "FAIL"
    assert any(case.status == "FAIL" for case in result.cases)
    assert all(case.cleanup == "PASS" for case in result.cases)


@pytest.mark.parametrize("mode", ["ambiguous", "foreign-marker", "bad-state", "bad-id", "delete-fails", "row-remains"])
def test_unsafe_or_failed_cleanup_cannot_pass(inputs, mode):
    original_save = inputs.adapter.save_once.side_effect

    def save(case):
        original_save(case)
        marker = inputs.adapter.open_and_fill.call_args.args[1]
        row = inputs.state[marker][0]
        if mode == "ambiguous":
            inputs.state[marker].append(row.copy())
        elif mode == "foreign-marker":
            row["RunMarker"] = "foreign"
        elif mode == "bad-state":
            row["Deleted"] = "1"
        elif mode == "bad-id":
            row["Id"] = "not-int"

    inputs.adapter.save_once.side_effect = save
    if mode == "delete-fails":
        inputs.adapter.cleanup_row.side_effect = OSError("secret")
    elif mode == "row-remains":
        inputs.adapter.cleanup_row.side_effect = None
    result = _run(inputs)
    assert result.status == "ERROR"
    assert result.cases[0].cleanup == "ERROR"
    assert result.cases[1].status == "SKIPPED"
    if mode in {"ambiguous", "foreign-marker", "bad-state", "bad-id"}:
        inputs.adapter.cleanup_row.assert_not_called()


def test_connection_cleanup_failure_overrides_form_pass(inputs):
    inputs.context.close.side_effect = playwright_api.Error("secret")
    result = _run(inputs)
    assert result.status == "ERROR"
    assert all(case.status == "PASS" for case in result.cases)
    assert result.connection.status == "ERROR"


def test_cli_permission_gate(capsys):
    assert cli.main([
        "runtime-forms", "--config", "missing", "--plan", "missing",
        "--journal-file", "missing", "--json",
    ]) == 1
    assert json.loads(capsys.readouterr().out)["status"] == "BLOCKED"


def test_guard_and_cleanup_scripts_are_bounded_and_parse(inputs):
    plan = forms.ControlledFormPlan.model_validate(inputs.plan)
    readonly = MagicMock()
    readonly.environment.config.target.sql_server = "localhost"
    readonly.environment.config.target.sql_database = "OrianaSandbox"
    readonly.environment.config.timeout_seconds = 2
    readonly._command.return_value = "1"
    adapter = RealFormAdapter(readonly, plan)
    marker = "ocg_" + "a" * 32 + "_0"
    adapter.check_fixture(marker)
    adapter.cleanup_row(marker, 17)
    script = readonly._command.call_args.args[0]
    assert "UPDLOCK,HOLDLOCK" in script
    assert "[RunMarker]=@marker AND [Id]=@id AND [Deleted] IN (0,2)" in script
    assert "COUNT_BIG(*)" in script and "<> 1" in script
    assert "sys.triggers" in script and "sys.foreign_keys" in script
    assert "VIEW DEFINITION" in script
    assert ".Parameters.Add('@marker'" in script and ".Parameters.Add('@id'" in script
    assert "SET XACT_ABORT ON" in script
    encoded_script = base64.b64encode(script.encode("utf-8")).decode("ascii")
    parser = (
        f"$s = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('{encoded_script}')); "
        "$tokens = $null; $errors = $null; "
        "$null = [Management.Automation.Language.Parser]::ParseInput($s, [ref]$tokens, [ref]$errors); "
        "if ($errors.Count) { $errors | ForEach-Object { $_.Message }; exit 1 }"
    )
    outcome = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", parser],
        capture_output=True, text=True, timeout=15,
    )
    assert outcome.returncode == 0, outcome.stdout + outcome.stderr
    with pytest.raises(ValueError):
        adapter.cleanup_row("not-generated", 17)


def test_failed_journal_update_prevents_form_open(inputs, monkeypatch):
    original = forms._persist

    def persist(path, result, *, create=False):
        if not create:
            raise forms._ProbeFailure("RUNTIME_FORM_JOURNAL", "Journal failed.")
        original(path, result, create=create)

    monkeypatch.setattr(forms, "_persist", persist)
    result = _run(inputs)
    assert result.status == "ERROR"
    inputs.adapter.open_and_fill.assert_not_called()
    inputs.adapter.save_once.assert_not_called()
    inputs.adapter.cleanup_row.assert_not_called()


def test_failed_atomic_replace_preserves_previous_evidence(inputs, monkeypatch):
    def fail_replace(source, target):
        raise OSError("disk unavailable")

    monkeypatch.setattr(forms.os, "replace", fail_replace)
    result = _run(inputs)
    assert result.status == "ERROR"
    inputs.adapter.open_and_fill.assert_not_called()
    previous = json.loads(inputs.journal.read_text())
    assert previous["run_id"] == result.run_id
    assert len(previous["cases"]) == 2
    assert not previous["cases"][0]["form_open_attempted"]
    assert list(inputs.journal.parent.glob("*.tmp")) == []


def test_failed_fill_closes_form_and_cleans_owned_draft(inputs):
    def fail_fill(case, marker):
        inputs.state[marker] = [{"Id": "17", "RunMarker": marker, "Deleted": "2", "Name": ""}]
        raise playwright_api.Error("field unavailable")

    inputs.adapter.open_and_fill.side_effect = fail_fill
    result = _run(inputs)
    assert result.status == "ERROR"
    assert result.cases[0].cleanup == "PASS"
    assert not inputs.state
    inputs.adapter.save_once.assert_not_called()
    inputs.adapter.cleanup_row.assert_called_once()


def test_close_failure_does_not_delete_while_form_may_be_active(inputs):
    inputs.adapter.close_form.side_effect = playwright_api.TimeoutError("close failed")
    result = _run(inputs)
    assert result.status == "ERROR"
    assert result.cases[0].cleanup == "ERROR"
    inputs.adapter.cleanup_row.assert_not_called()


@pytest.mark.parametrize("failure", [None, "wrong-message", "ambiguous-input", "stale-outcome"])
def test_real_chromium_forms_with_local_synthetic_storage(inputs, fake_ssh, monkeypatch, failure):
    with real_sync_playwright() as driver:
        executable = Path(driver.chromium.executable_path)
    if not executable.is_file():
        pytest.skip("Local Chromium is not installed")

    stored = {}
    saves = []
    deletes = []
    duplicate = '<input id="name">' if failure == "ambiguous-input" else ""
    stale = "" if failure == "stale-outcome" else "hidden"
    message = "Different error" if failure == "wrong-message" else "Name is required."

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.endswith("/MM_Test/Screen_Test"):
                body = ("""
<html><body><h1 id="screen">Reference</h1>
<input id="name" value="grid filter must not change">
<button id="new" onclick="document.querySelector('#form').hidden=false">New</button>
<div id="saved" STALE>Saved</div><div id="form" hidden>
<input id="marker"><input id="name">DUPLICATE
<div id="validation" hidden></div>
<button id="save" type="button">Save</button>
<button id="cancel" type="button" onclick="document.querySelector('#form').hidden=true">Cancel</button>
</div><script>
const form=document.querySelector('#form');
form.querySelector('#save').onclick=async () => {
 const response=await fetch('save', {method:'POST', body:JSON.stringify({
   marker:form.querySelector('#marker').value, name:form.querySelector('#name').value,
   outside:document.querySelector('#name').value
 })});
 const result=await response.json();
 if(result.saved) {form.hidden=true;document.querySelector('#saved').hidden=false;}
 else {form.querySelector('#validation').textContent='MESSAGE';
       form.querySelector('#validation').hidden=false;}
};
</script></body></html>
""".replace("DUPLICATE", duplicate).replace("STALE", stale).replace("MESSAGE", message)).encode()
            else:
                body = b"""<html><body>
<form><input name="username"><input name="password"><button>Login</button></form>
<script>document.querySelector('form').onsubmit=event => {
event.preventDefault();document.querySelector('form').remove();
document.body.innerHTML='<div id="authenticated">Signed in</div>';
};</script></body></html>"""
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            value = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            saves.append(value)
            stored[value["marker"]] = {
                "Id": str(len(saves)), "RunMarker": value["marker"],
                "Deleted": "0" if value["name"] else "2", "Name": value["name"],
            }
            body = json.dumps({"saved": bool(value["name"])}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, _format, *_args):
            return

    def read_record(self, schema, table, key_column, marker, columns):
        row = stored.get(marker)
        return [{name: row[name] for name in columns}] if row else []

    def scalar(self, query, marker, record_id=0):
        if "DELETE FROM" in query:
            assert stored[marker]["Id"] == str(record_id)
            deletes.append(marker)
            del stored[marker]
        return "1"

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    monkeypatch.setattr(playwright_api, "sync_playwright", real_sync_playwright)
    monkeypatch.setattr(forms, "ControlledFormAdapter", RealFormAdapter)
    monkeypatch.setattr(connection.ReadOnlyRuntimeAdapter, "read_record", read_record)
    monkeypatch.setattr(RealFormAdapter, "_scalar", scalar)
    fake_ssh.client.exec_command.side_effect = fake_ssh.responses
    inputs.sandbox.config["target"]["spa_url"] = f"http://127.0.0.1:{server.server_port}/OrianaSandbox/"
    inputs.sandbox.config["browser_executable"] = str(executable)
    inputs.sandbox.config["timeout_seconds"] = 2
    try:
        result = _run(inputs)
        if failure is None:
            assert result.status == "FORM_PASS", result.model_dump_json()
            assert len(saves) == len(deletes) == 2
            assert not stored
            assert [value["name"] for value in saves] == ["Expected", ""]
            assert all(value["outside"] == "grid filter must not change" for value in saves)
        else:
            assert result.status == "ERROR", result.model_dump_json()
            assert len(saves) <= (2 if failure == "wrong-message" else 0)
            if failure == "wrong-message":
                assert result.cases[1].ui_outcome is None
                assert result.cases[1].cleanup == "ERROR"
                assert len(stored) == 1
            elif failure == "stale-outcome":
                assert result.cases[0].cleanup == "ERROR"
            else:
                assert result.cases[0].cleanup == "PASS"
        assert json.loads(inputs.journal.read_text()) == result.model_dump(mode="json")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    assert not thread.is_alive()
