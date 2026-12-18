"""Explicit smoke bindings, typed comparisons, bounded SQL, and resource cleanup."""

import base64
import hashlib
import json
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError
from test_runtime_connection import (
    _channel_response,
    _write,
    fake_ssh,
    paramiko,
    playwright_api,
    rig,
    sandbox,
)

from oriana_codegen import cli
from oriana_codegen.validators.stage4_runtime_acceptance import connection, preflight, smoke


@pytest.fixture
def smoke_inputs(rig):
    spec = rig.sandbox.path.parent / "spec.md"
    spec.write_text("AC-001: The known test record has the reviewed values.", encoding="utf-8")
    plan = {
        "format_version": "1",
        "id": "SMOKE-001",
        "criterion_id": "AC-001",
        "target_id": "test-target",
        "specification": {
            "id": "SPEC-001", "version": "1", "file": spec.name,
            "sha256": hashlib.sha256(spec.read_bytes()).hexdigest(),
        },
        "screen": {"path": "MM_Test/Screen_Test", "ready_selector": "#screen"},
        "record": {
            "schema_name": "dbo", "table": "TestEntity", "key_column": "Id", "record_id": 17,
            "expected": {
                "Name": {"type": "string", "value": "Expected name"},
                "Amount": {"type": "decimal", "value": "12.50"},
                "Active": {"type": "boolean", "value": "true"},
            },
        },
    }
    path = rig.sandbox.path.parent / "smoke.json"
    _write(path, plan)
    rig.plan = plan
    rig.plan_path = path
    rig.spec_path = spec
    rig.screen_marker = MagicMock()
    locators = {
        "input[name=username]": rig.username,
        "input[name=password]": rig.password,
        "#authenticated": rig.marker,
        "#screen": rig.screen_marker,
    }
    rig.page.locator.side_effect = locators.__getitem__

    def goto(url, **_kwargs):
        rig.page.url = url
        return MagicMock(status=200)

    rig.page.goto.side_effect = goto
    rig.rows = [{"Name": "Expected name", "Amount": "12.5000", "Active": "1"}]
    return rig


def _run(inputs, rows=None):
    _write(inputs.sandbox.path, inputs.sandbox.config)
    _write(inputs.plan_path, inputs.plan)
    response = _channel_response(json.dumps(inputs.rows if rows is None else rows).encode("utf-8"))
    inputs.ssh.exec_command.side_effect = [*inputs.responses, response]
    return smoke.run_readonly_smoke(
        inputs.sandbox.path, inputs.plan_path, allow_readonly_connect=True,
    )


def _rules(result):
    return {finding.rule_id for finding in result.findings}


def test_smoke_success_has_evidence_and_is_not_full_acceptance(smoke_inputs):
    result = _run(smoke_inputs)
    assert result.status == "SMOKE_PASS"
    assert result.scope == "readonly_runtime_smoke"
    assert not result.full_acceptance
    assert not result.deployment_performed
    assert result.id == "SMOKE-001"
    assert result.criterion_id == "AC-001"
    assert result.record_id == 17
    assert result.plan_hash == hashlib.sha256(smoke_inputs.plan_path.read_bytes()).hexdigest()
    assert result.specification_hash == hashlib.sha256(smoke_inputs.spec_path.read_bytes()).hexdigest()
    assert result.connection.connected
    assert all(check.status == "PASS" for check in result.checks)
    assert len(result.comparisons) == 3
    assert all(item.matched for item in result.comparisons)
    assert result.comparisons[1].expected == "12.50"
    assert result.comparisons[1].actual == "12.5000"
    smoke_inputs.screen_marker.wait_for.assert_called_once_with(state="visible")
    smoke_inputs.context.close.assert_called_once()
    smoke_inputs.ssh.close.assert_called_once()
    assert "secret-" not in result.model_dump_json()
    assert "passed" not in result.model_dump()


@pytest.mark.parametrize("kind,expected,actual,matched", [
    ("string", "value ", "value", False),
    ("string", "árvíztűrő", "árvíztűrő", True),
    ("integer", "12", "012", True),
    ("integer", "12", "12.0", False),
    ("integer", "1", "True", False),
    ("decimal", "12.50", "12.5000", True),
    ("decimal", "0.1", "0.10000000000000001", False),
    ("decimal", "1", "NaN", False),
    ("decimal", "1", "Infinity", False),
    ("decimal", "1", "1,00", False),
    ("boolean", "true", "1", True),
    ("boolean", "false", "0", True),
    ("boolean", "false", "other", False),
    ("date", "2026-10-22", "2026-10-22", True),
    ("date", "2026-10-22", "2026-10-22T00:00:00", False),
    ("datetime", "2026-10-22T12:00:00", "2026-10-22T12:00:00.000", True),
    ("datetime", "2026-10-22T12:00:00.1234567", "2026-10-22T12:00:00.1234568", False),
    ("datetime", "2026-10-22T12:00:00+02:00", "2026-10-22T10:00:00Z", True),
    ("datetime", "2026-10-22T12:00:00", "2026-10-22T12:00:00Z", False),
    ("null", None, None, True),
    ("null", None, "", False),
    ("string", "", None, False),
])
def test_typed_comparison_is_exact_and_type_aware(smoke_inputs, kind, expected, actual, matched):
    smoke_inputs.plan["record"]["expected"] = {"Value": {"type": kind, "value": expected}}
    result = _run(smoke_inputs, rows=[{"Value": actual}])
    assert result.comparisons[0].matched is matched
    assert result.status == ("SMOKE_PASS" if matched else "FAIL")
    assert result.connection.connected
    if not matched:
        assert "RUNTIME_RECORD_MISMATCH" in _rules(result)


@pytest.mark.parametrize("change", [
    lambda plan: plan.update(format_version="2"),
    lambda plan: plan.update(criterion_id=" "),
    lambda plan: plan.pop("screen"),
    lambda plan: plan["screen"].update(path="http://other.invalid/Screen_X"),
    lambda plan: plan["screen"].update(path="../Screen_X"),
    lambda plan: plan["screen"].update(path="MM/Screen_X?x=1"),
    lambda plan: plan["screen"].update(ready_selector=""),
    lambda plan: plan["record"].update(table="Test]; DROP TABLE Test--"),
    lambda plan: plan["record"].update(schema_name="dbo.other"),
    lambda plan: plan["record"].update(key_column="Id OR 1=1"),
    lambda plan: plan["record"].update(record_id=True),
    lambda plan: plan["record"].update(record_id=2**63),
    lambda plan: plan["record"].update(record_id=""),
    lambda plan: plan["record"].update(expected={}),
    lambda plan: plan["record"].update(query="SELECT * FROM secret"),
    lambda plan: plan["record"].update(expected={
        "X": {"type": "string", "value": "a"}, "x": {"type": "string", "value": "b"},
    }),
    lambda plan: plan["record"].update(expected={"X": {"type": "integer", "value": 1}}),
    lambda plan: plan["record"].update(expected={"X": {"type": "integer", "value": "1.1"}}),
    lambda plan: plan["record"].update(expected={"X": {"type": "boolean", "value": "yes"}}),
    lambda plan: plan["record"].update(expected={"X": {"type": "decimal", "value": "NaN"}}),
    lambda plan: plan["record"].update(expected={"X": {"type": "null", "value": ""}}),
    lambda plan: plan["record"].update(expected={"X": {"type": "date", "value": "2026-02-30"}}),
])
def test_invalid_plan_blocks_before_network(smoke_inputs, change):
    change(smoke_inputs.plan)
    result = _run(smoke_inputs)
    assert result.status == "BLOCKED"
    assert "RUNTIME_SMOKE_PLAN" in _rules(result)
    smoke_inputs.ssh.connect.assert_not_called()
    assert all(check.status == "SKIPPED" for check in result.checks)


def test_permission_gate_does_not_read_inputs(monkeypatch):
    def forbidden(*_args, **_kwargs):
        pytest.fail("Inputs must not be read without permission.")

    monkeypatch.setattr(smoke, "_read_model", forbidden)
    result = smoke.run_readonly_smoke("missing", "missing")
    assert result.status == "BLOCKED"
    assert _rules(result) == {"RUNTIME_CONNECTION_APPROVAL"}


@pytest.mark.parametrize("kind", ["missing", "malformed", "unc"])
def test_missing_or_malformed_plan_blocks(smoke_inputs, kind):
    path = smoke_inputs.plan_path
    if kind == "missing":
        path.unlink()
    elif kind == "malformed":
        path.write_text("{not-json secret")
    else:
        path = r"\\server\share\plan.json"
    result = smoke.run_readonly_smoke(
        smoke_inputs.sandbox.path, path, allow_readonly_connect=True,
    )
    assert result.status == "BLOCKED"
    assert "secret" not in result.model_dump_json()
    smoke_inputs.ssh.connect.assert_not_called()


def test_wrong_target_and_stale_specification_block_before_network(smoke_inputs):
    smoke_inputs.plan["target_id"] = "another-target"
    smoke_inputs.spec_path.write_text("Changed requirement.")
    result = _run(smoke_inputs)
    assert {"RUNTIME_SMOKE_TARGET", "RUNTIME_SPECIFICATION_VERSION"} <= _rules(result)
    smoke_inputs.ssh.connect.assert_not_called()


def test_missing_record_is_failure_not_an_empty_success(smoke_inputs):
    result = _run(smoke_inputs, rows=[])
    assert result.status == "FAIL"
    assert "RUNTIME_RECORD_MISSING" in _rules(result)
    assert result.comparisons == []
    assert result.connection.connected


def test_multiple_matching_records_are_ambiguous_not_first_row_wins(smoke_inputs):
    result = _run(smoke_inputs, rows=smoke_inputs.rows * 2)
    assert result.status == "ERROR"
    assert "RUNTIME_RECORD_AMBIGUOUS" in _rules(result)
    assert result.comparisons == []


@pytest.mark.parametrize("rows", [{}, [None], [{}], [{"Name": 123}], [
    {"Name": "Expected name", "Amount": "12.50", "Active": True},
]])
def test_invalid_record_output_is_execution_error(smoke_inputs, rows):
    result = _run(smoke_inputs, rows=rows)
    assert result.status == "ERROR"
    assert "RUNTIME_RECORD_OUTPUT" in _rules(result)


def test_raw_non_json_sql_output_is_redacted(smoke_inputs):
    smoke_inputs.ssh.exec_command.side_effect = [
        *smoke_inputs.responses, _channel_response(b"database error secret-details"),
    ]
    result = smoke.run_readonly_smoke(
        smoke_inputs.sandbox.path, smoke_inputs.plan_path, allow_readonly_connect=True,
    )
    assert result.status == "ERROR"
    assert "secret-details" not in result.model_dump_json()


def test_screen_timeout_is_error_not_proof_of_missing_function(smoke_inputs):
    smoke_inputs.screen_marker.wait_for.side_effect = playwright_api.TimeoutError("secret-debug")
    result = _run(smoke_inputs)
    assert result.status == "ERROR"
    assert result.checks[0].status == "ERROR"
    assert result.checks[1].status == "SKIPPED"
    assert smoke_inputs.ssh.exec_command.call_count == 2
    smoke_inputs.ssh.close.assert_called_once()
    assert "secret-debug" not in result.model_dump_json()


def test_connection_failure_does_not_run_smoke(smoke_inputs):
    smoke_inputs.ssh.connect.side_effect = paramiko.AuthenticationException("secret-auth")
    result = _run(smoke_inputs)
    assert result.status == "ERROR"
    assert all(check.status == "SKIPPED" for check in result.checks)
    smoke_inputs.screen_marker.wait_for.assert_not_called()
    assert "secret-auth" not in result.model_dump_json()


def test_cleanup_error_overrides_success_without_erasing_evidence(smoke_inputs):
    smoke_inputs.context.close.side_effect = playwright_api.Error("secret-cleanup")
    result = _run(smoke_inputs)
    assert result.status == "ERROR"
    assert all(check.status == "PASS" for check in result.checks)
    assert all(item.matched for item in result.comparisons)
    assert result.connection.status == "ERROR"
    smoke_inputs.ssh.close.assert_called_once()


def _adapter(inputs):
    environment, findings = preflight.prepare_runtime_environment(inputs.sandbox.path)
    assert environment is not None and not findings
    adapter = connection.ReadOnlyRuntimeAdapter(environment, inputs.sandbox.known_hosts)
    adapter.ssh = inputs.ssh
    return adapter


@pytest.mark.parametrize("sql_auth", ["windows", "sql"])
@pytest.mark.parametrize("record_id", [17, "x'; DROP TABLE Test;--", "Árvíz"])
def test_readback_script_is_parameterized_and_valid_powershell(smoke_inputs, record_id, sql_auth):
    smoke_inputs.sandbox.config["target"]["sql_auth"] = sql_auth
    _write(smoke_inputs.sandbox.path, smoke_inputs.sandbox.config)
    if sql_auth == "sql":
        with (smoke_inputs.sandbox.path.parent / "runtime.credentials").open("a", encoding="utf-8") as handle:
            handle.write("sql_user: dedicated-sql-user\nsql_pass: secret-sql-password\n")
    adapter = _adapter(smoke_inputs)
    smoke_inputs.ssh.exec_command.side_effect = [_channel_response(b'[{"Name":"ok"}]')]
    assert adapter.read_record("dbo", "Test", "Id", record_id, ["Name"]) == [{"Name": "ok"}]
    command = smoke_inputs.ssh.exec_command.call_args.args[0]
    script = base64.b64decode(command.rsplit(" ", 1)[1]).decode("utf-16-le")
    assert "SELECT TOP (2)" in script
    assert "WHERE [Id] = @record_id" in script
    assert ".Parameters.Add(" in script
    assert "System.Data.SqlDbType" in script
    if sql_auth == "sql":
        assert "$builder['Integrated Security'] = $false" in script
        assert "$builder['User ID'] = $sqlCredentials.user" in script
        assert "$builder['Password'] = $sqlCredentials.password" in script
        assert "secret-sql-password" not in script
    else:
        assert "$builder['Integrated Security'] = $true" in script
    assert "$reader.Dispose()" in script
    assert "$command.Dispose()" in script
    assert "$connection.Dispose()" in script
    assert "[Console]::OutputEncoding" in script
    query_fragment = script.split("$command.CommandText = ", 1)[1].split("; $parameter", 1)[0]
    assert "DROP TABLE" not in query_fragment
    script_path = smoke_inputs.sandbox.path.parent / "probe.ps1"
    script_path.write_text(script, encoding="utf-8")
    parser = (
        "$tokens=$null; $parseErrors=$null; "
        f"[System.Management.Automation.Language.Parser]::ParseFile('{script_path}',"
        "[ref]$tokens,[ref]$parseErrors) | Out-Null; "
        "if ($parseErrors.Count) { $parseErrors | ForEach-Object { $_.Message }; exit 1 }"
    )
    outcome = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", parser],
        capture_output=True, text=True, timeout=15,
    )
    assert outcome.returncode == 0, outcome.stdout + outcome.stderr

    builder_script = script.split("$connection = New-Object", 1)[0]
    builder_script += (
        "ConvertTo-Json @{server=$builder.get_DataSource(); database=$builder.get_InitialCatalog(); "
        "integrated=$builder.get_IntegratedSecurity(); user=$builder.get_UserID(); "
        "password=$builder.get_Password(); timeout=$builder.get_ConnectTimeout()} -Compress"
    )
    encoded = base64.b64encode(builder_script.encode("utf-16-le")).decode("ascii")
    outcome = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
        input=json.dumps({"user": "dedicated-sql-user", "password": "secret-sql-password"}) + "\n",
        capture_output=True, text=True, timeout=15,
    )
    assert outcome.returncode == 0, outcome.stderr
    assert outcome.stderr == ""
    assert json.loads(outcome.stdout) == {
        "server": adapter.environment.config.target.sql_server,
        "database": adapter.environment.config.target.sql_database,
        "integrated": sql_auth == "windows",
        "user": "dedicated-sql-user" if sql_auth == "sql" else "",
        "password": "secret-sql-password" if sql_auth == "sql" else "",
        "timeout": adapter.environment.config.timeout_seconds,
    }


@pytest.mark.parametrize("key,columns", [
    (True, ["Name"]), (2**63, ["Name"]), ("", ["Name"]),
    (1, []), (1, ["Name", "Name"]), (1, ["Name];DELETE"]),
])
def test_direct_adapter_rejects_unsafe_bindings_before_remote_call(smoke_inputs, key, columns):
    adapter = _adapter(smoke_inputs)
    with pytest.raises(ValueError):
        adapter.read_record("dbo", "Test", "Id", key, columns)
    smoke_inputs.ssh.exec_command.assert_not_called()


def test_screen_redirect_with_generic_marker_is_not_success(smoke_inputs):
    adapter = _adapter(smoke_inputs)
    adapter.page = smoke_inputs.page

    def redirect(url, **_kwargs):
        smoke_inputs.page.url = smoke_inputs.sandbox.config["target"]["spa_url"] + "MM/Screen_Wrong"
        return MagicMock(status=200)

    smoke_inputs.page.goto.side_effect = redirect
    with pytest.raises(connection._ProbeFailure, match="requested screen"):
        adapter.open_screen("MM_Test/Screen_Test", "#screen")


def test_cli_outputs_json_and_bypasses_stage_settings(smoke_inputs, monkeypatch, capsys):
    monkeypatch.setattr(cli, "load_settings", lambda: pytest.fail("Unexpected .env access"))
    smoke_inputs.ssh.exec_command.side_effect = [
        *smoke_inputs.responses, _channel_response(json.dumps(smoke_inputs.rows).encode("utf-8")),
    ]
    code = cli.main([
        "runtime-smoke", "--config", str(smoke_inputs.sandbox.path),
        "--plan", str(smoke_inputs.plan_path), "--allow-readonly-connect", "--json",
    ])
    result = json.loads(capsys.readouterr().out)
    assert code == 0
    assert result["status"] == "SMOKE_PASS"
    assert result["full_acceptance"] is False


def test_cli_missing_permission_is_nonzero_and_explicit(smoke_inputs, capsys):
    code = cli.main([
        "runtime-smoke", "--config", str(smoke_inputs.sandbox.path),
        "--plan", str(smoke_inputs.plan_path),
    ])
    assert code == 1
    output = capsys.readouterr().out
    assert "BLOCKED" in output
    assert "full acceptance not evaluated" in output
    smoke_inputs.ssh.connect.assert_not_called()


def test_empty_or_null_expectations_are_distinct():
    with pytest.raises(ValidationError):
        smoke.ExpectedField(type="integer", value=None)
    assert smoke.ExpectedField(type="string", value="").value == ""
    assert smoke.ExpectedField(type="null", value=None).value is None


def test_powershell_conversion_preserves_sql_precision_and_json_shape():
    script = connection._READBACK_VALUE_FUNCTION + r"""
[System.Threading.Thread]::CurrentThread.CurrentCulture = [System.Globalization.CultureInfo]::InvariantCulture
$reader = [pscustomobject]@{ Type = 'float'; Value = [double]::Parse('0.10000000000000002') }
$reader | Add-Member ScriptMethod GetDataTypeName { param($i) return $this.Type }
$reader | Add-Member ScriptMethod GetValue { param($i) return $this.Value }
$reader | Add-Member ScriptMethod GetString { param($i) return $this.Value }
$reader | Add-Member ScriptMethod GetSqlDecimal { param($i) return $this.Value }
$result = [ordered]@{}
$result.FloatValue = Get-OrianaReadbackValue $reader 0
$reader.Type = 'decimal'
$reader.Value = [System.Data.SqlTypes.SqlDecimal]::Parse('123456789012345678901234567890.12345678')
$result.DecimalValue = Get-OrianaReadbackValue $reader 0
$reader.Type = 'money'; $reader.Value = [decimal]::Parse('12.3456')
$result.MoneyValue = Get-OrianaReadbackValue $reader 0
$reader.Type = 'datetime2'; $reader.Value = [datetime]::Parse('2026-10-22T12:00:00.1234567')
$result.DateTimeValue = Get-OrianaReadbackValue $reader 0
$reader.Type = 'date'
$result.DateValue = Get-OrianaReadbackValue $reader 0
$reader.Type = 'bit'; $reader.Value = $false
$result.FalseValue = Get-OrianaReadbackValue $reader 0
$reader.Type = 'bit'; $reader.Value = $true
$result.TrueValue = Get-OrianaReadbackValue $reader 0
$reader.Type = 'binary'
try { $null = Get-OrianaReadbackValue $reader 0; $result.UnsupportedRejected = $false }
catch { $result.UnsupportedRejected = $true }
$rows = New-Object 'System.Collections.Generic.List[object]'
$result.EmptyRows = ConvertTo-Json -InputObject @($rows.ToArray()) -Compress -Depth 4
$rows.Add([ordered]@{ Value = $null })
$result.SingleRow = ConvertTo-Json -InputObject @($rows.ToArray()) -Compress -Depth 4
ConvertTo-Json -InputObject $result -Compress
"""
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    outcome = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
        capture_output=True, text=True, timeout=15,
    )
    assert outcome.returncode == 0, outcome.stderr
    actual = json.loads(outcome.stdout)
    assert actual == {
        "FloatValue": "0.10000000000000002",
        "DecimalValue": "123456789012345678901234567890.12345678",
        "MoneyValue": "12.3456",
        "DateTimeValue": "2026-10-22T12:00:00.1234567",
        "DateValue": "2026-10-22",
        "FalseValue": "0", "TrueValue": "1",
        "UnsupportedRejected": True, "EmptyRows": "[]", "SingleRow": '[{"Value":null}]',
    }


def test_real_chromium_screen_navigation_with_mocked_sql(sandbox, fake_ssh):
    with playwright_api.sync_playwright() as driver:
        executable = Path(driver.chromium.executable_path)
    if not executable.is_file():
        pytest.skip("Local Chromium is not installed")

    requests = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            requests.append(self.path)
            if self.path.endswith("/MM_Test/Screen_Test"):
                body = b'<html><body><h1 id="screen">Reference screen</h1></body></html>'
            else:
                body = b"""<html><body>
<form><input name="username"><input name="password" type="password"><button>Login</button></form>
<script>document.querySelector('form').addEventListener('submit', event => {
event.preventDefault(); document.querySelector('form').remove();
document.body.innerHTML = '<div id="authenticated">Signed in</div>';
});</script></body></html>"""
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, _format, *_args):
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        sandbox.config["target"]["spa_url"] = f"http://127.0.0.1:{server.server_port}/OrianaSandbox/"
        sandbox.config["browser_executable"] = str(executable)
        sandbox.config["timeout_seconds"] = 10
        _write(sandbox.path, sandbox.config)
        spec = sandbox.path.parent / "reference.md"
        spec.write_text("AC-001: Known record has the expected name.", encoding="utf-8")
        plan_path = sandbox.path.parent / "smoke.json"
        _write(plan_path, {
            "format_version": "1", "id": "SMOKE-1", "criterion_id": "AC-001", "target_id": "test-target",
            "specification": {
                "id": "SPEC", "version": "1", "file": spec.name,
                "sha256": hashlib.sha256(spec.read_bytes()).hexdigest(),
            },
            "screen": {"path": "MM_Test/Screen_Test", "ready_selector": "#screen"},
            "record": {
                "table": "Test", "key_column": "Id", "record_id": 17,
                "expected": {"Name": {"type": "string", "value": "árvíztűrő"}},
            },
        })
        fake_ssh.client.exec_command.side_effect = [
            *fake_ssh.responses, _channel_response('[{"Name":"árvíztűrő"}]'.encode()),
        ]
        result = smoke.run_readonly_smoke(sandbox.path, plan_path, allow_readonly_connect=True)
        assert result.status == "SMOKE_PASS", result.model_dump_json()
        assert "/OrianaSandbox/MM_Test/Screen_Test" in requests
        assert result.comparisons[0].actual == "árvíztűrő"
        fake_ssh.client.close.assert_called_once()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    assert not thread.is_alive()
