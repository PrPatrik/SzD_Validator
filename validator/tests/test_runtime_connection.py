"""Read-only adapter controls, fixed commands, cleanup, and local browser integration."""

import base64
import json
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

paramiko = pytest.importorskip("paramiko")
playwright_api = pytest.importorskip("playwright.sync_api")

from oriana_codegen import cli  # noqa: E402
from oriana_codegen.validators.stage4_runtime_acceptance import connection, preflight, remote_connection  # noqa: E402


def _write(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.fixture
def sandbox(tmp_path):
    credentials = tmp_path / "runtime.credentials"
    credentials.write_text(
        "os_user: os-test-user\nos_pass: secret-os-password\n"
        "app_user: app-test-user\napp_pass: secret-app-password\n",
        encoding="utf-8",
    )
    browser = tmp_path / "chrome.exe"
    browser.write_bytes(b"local-browser-fixture")
    known_hosts = tmp_path / "known_hosts"
    known_hosts.write_text("placeholder handled by fake SSH client", encoding="utf-8")
    config = {
        "format_version": "1",
        "target": {
            "target_id": "test-target",
            "instance": "OrianaSandbox",
            "spa_url": "http://localhost:8090/OrianaSandbox/",
            "xml_root": r"C:\Oriana\OrianaSandbox\XML",
            "sql_database": "OrianaSandbox",
            "ssh_host": "127.0.0.1",
            "ssh_port": 2222,
            "sql_auth": "windows",
            "sql_server": "localhost",
        },
        "credentials": {"mode": "file", "file": credentials.name},
        "browser": "chromium",
        "browser_executable": browser.name,
        "timeout_seconds": 2,
        "known_hosts_file": known_hosts.name,
        "authenticated_selector": "#authenticated",
    }
    path = tmp_path / "runtime.json"
    _write(path, config)
    return SimpleNamespace(path=path, config=config, known_hosts=known_hosts)


def _channel_response(output=b"", errors=b"", exit_code=0):
    channel = MagicMock()
    output_chunks = [output] if output else []
    error_chunks = [errors] if errors else []
    channel.recv_ready.side_effect = lambda: bool(output_chunks)
    channel.recv.side_effect = lambda size: output_chunks.pop(0)
    channel.recv_stderr_ready.side_effect = lambda: bool(error_chunks)
    channel.recv_stderr.side_effect = lambda size: error_chunks.pop(0)
    channel.exit_status_ready.return_value = True
    channel.recv_exit_status.return_value = exit_code
    return MagicMock(), SimpleNamespace(channel=channel), MagicMock()


@pytest.fixture
def fake_ssh(monkeypatch):
    client = MagicMock()
    responses = [
        _channel_response(b"ORIANA_XML_READABLE\r\n"),
        _channel_response(b"ORIANA_SQL_PROBE|OrianaSandbox|1\r\n"),
    ]
    client.exec_command.side_effect = responses
    monkeypatch.setattr(paramiko, "SSHClient", lambda: client)
    return SimpleNamespace(client=client, responses=responses)


@pytest.fixture
def rig(sandbox, fake_ssh, monkeypatch):
    page = MagicMock()
    page.url = sandbox.config["target"]["spa_url"]
    page.goto.return_value = SimpleNamespace(status=200)
    username, password, marker = MagicMock(), MagicMock(), MagicMock()
    marker.is_visible.return_value = False
    locators = {
        "input[name=username]": username,
        "input[name=password]": password,
        "#authenticated": marker,
    }
    page.locator.side_effect = locators.__getitem__
    context, browser, driver = MagicMock(), MagicMock(), MagicMock()
    context.new_page.return_value = page
    browser.new_context.return_value = context
    driver.chromium.launch.return_value = browser
    manager = MagicMock()
    manager.start.return_value = driver
    monkeypatch.setattr(playwright_api, "sync_playwright", lambda: manager)
    return SimpleNamespace(
        sandbox=sandbox, ssh=fake_ssh.client, responses=fake_ssh.responses,
        page=page, username=username, password=password, marker=marker,
        context=context, browser=browser, driver=driver,
    )


def _run(rig):
    _write(rig.sandbox.path, rig.sandbox.config)
    return connection.run_readonly_connection(rig.sandbox.path, allow_readonly_connect=True)


def _rules(result):
    return {finding.rule_id for finding in result.findings}


def test_remote_extraction_preserves_connection_imports_and_adapter_methods():
    for name in (
        "_ProbeFailure", "_RemoteCommandTimeout", "_ps_literal", "_query_sql_json",
        "_sql_connection_auth", "_sqlcmd_auth", "_READBACK_VALUE_FUNCTION", "_REMOTE_PHASE_MARKER",
    ):
        assert getattr(connection, name) is getattr(remote_connection, name)
    assert issubclass(connection.ReadOnlyRuntimeAdapter, remote_connection.RemoteRuntimeAdapter)
    for name in ("connect_ssh", "_command", "check_xml_directory", "check_sql", "read_record"):
        assert getattr(connection.ReadOnlyRuntimeAdapter, name) is getattr(remote_connection.RemoteRuntimeAdapter, name)


def test_permission_is_required_before_even_reading_configuration(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("No configuration read or connection is allowed without permission")

    monkeypatch.setattr(connection, "prepare_runtime_environment", forbidden)
    result = connection.run_readonly_connection("missing.json")
    assert result.status == "BLOCKED"
    assert _rules(result) == {"RUNTIME_CONNECTION_APPROVAL"}
    assert all(check.status == "SKIPPED" for check in result.checks)


def test_sql_authentication_requires_separate_credentials(sandbox):
    sandbox.config["target"]["sql_auth"] = "sql"
    _write(sandbox.path, sandbox.config)
    environment, findings = preflight.prepare_runtime_environment(sandbox.path)
    assert environment is None
    assert {finding.rule_id for finding in findings} == {"RUNTIME_SQL_CREDENTIALS"}
    credentials = sandbox.path.parent / "runtime.credentials"
    with credentials.open("a", encoding="utf-8") as handle:
        handle.write("sql_user: dedicated-sql-user\nsql_pass: secret-sql-password\n")
    environment, findings = preflight.prepare_runtime_environment(sandbox.path)
    assert findings == []
    assert environment.credentials.sql_user == "dedicated-sql-user"
    assert environment.credentials.sql_pass.get_secret_value() == "secret-sql-password"
    assert "secret-sql-password" not in environment.credentials.model_dump_json()


def test_success_checks_real_outcomes_not_business_acceptance(rig):
    result = _run(rig)
    assert result.connected
    assert result.status == "CONNECTED"
    assert result.scope == "readonly_runtime_connection"
    assert not result.business_tests_executed
    assert not result.deployment_performed
    assert result.findings == []
    assert result.target_id == "test-target"
    assert [check.name for check in result.checks] == list(connection.PROBE_NAMES)
    assert all(check.status == "PASS" for check in result.checks)
    assert "passed" not in result.model_dump()
    for operation, arguments in (
        (rig.username.fill, ("app-test-user",)),
        (rig.password.fill, ("secret-app-password",)),
        (rig.password.press, ("Enter",)),
    ):
        operation.assert_called_once()
        assert operation.call_args.args == arguments
        assert 0 < operation.call_args.kwargs["timeout"] <= 2000
    rig.marker.wait_for.assert_called_once_with(state="visible", timeout=250)
    assert "secret-" not in result.model_dump_json()


def test_ssh_verifies_host_keys_and_uses_explicit_credentials(rig):
    assert _run(rig).connected
    rig.ssh.load_host_keys.assert_called_once_with(str(rig.sandbox.known_hosts))
    policy = rig.ssh.set_missing_host_key_policy.call_args.args[0]
    assert isinstance(policy, paramiko.RejectPolicy)
    args = rig.ssh.connect.call_args.kwargs
    assert args["hostname"] == "127.0.0.1"
    assert args["port"] == 2222
    assert args["username"] == "os-test-user"
    assert args["password"] == "secret-os-password"
    assert args["look_for_keys"] is False
    assert args["allow_agent"] is False
    assert args["timeout"] == args["auth_timeout"] == args["banner_timeout"] == 2


def test_sql_auth_uses_stdin_not_remote_command_arguments(rig):
    rig.sandbox.config["target"]["sql_auth"] = "sql"
    with (rig.sandbox.path.parent / "runtime.credentials").open("a", encoding="utf-8") as handle:
        handle.write("sql_user: dedicated-sql-user\nsql_pass: secret-sql-password\n")
    result = _run(rig)
    assert result.connected
    sql_call = rig.ssh.exec_command.call_args_list[1]
    script = base64.b64decode(sql_call.args[0].rsplit(" ", 1)[1]).decode("utf-16-le")
    assert "SQLCMDPASSWORD" in script
    assert "-U $sqlCredentials.user" in script
    assert " -E " not in script and " -P " not in script
    assert "dedicated-sql-user" not in script
    assert "secret-sql-password" not in script
    rig.responses[0][0].write.assert_not_called()
    payload = json.loads(rig.responses[1][0].write.call_args.args[0])
    assert payload == {"user": "dedicated-sql-user", "password": "secret-sql-password"}
    assert "secret-sql-password" not in result.model_dump_json()


def test_sql_credential_stdin_is_read_by_real_powershell(rig):
    executable = shutil.which("powershell.exe")
    if executable is None:
        pytest.skip("Windows PowerShell is required for the stdin transport control")
    rig.sandbox.config["target"]["sql_auth"] = "sql"
    password = "synthetic-'quoted;$variable\\password"
    with (rig.sandbox.path.parent / "runtime.credentials").open("a", encoding="utf-8") as handle:
        handle.write(f"sql_user: dedicated-sql-user\nsql_pass: {password}\n")
    assert _run(rig).connected
    command = rig.ssh.exec_command.call_args_list[1].args[0]
    script = base64.b64decode(command.rsplit(" ", 1)[1]).decode("utf-16-le")
    script = script.split("$ErrorActionPreference", 1)[0] + connection._sqlcmd_auth("sql")[0]
    script += "ConvertTo-Json @{user=$sqlCredentials.user; password=$env:SQLCMDPASSWORD} -Compress"
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    outcome = subprocess.run(
        [executable, "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
        input=rig.responses[1][0].write.call_args.args[0],
        capture_output=True, text=True, timeout=15,
    )
    assert outcome.returncode == 0, outcome.stderr
    assert outcome.stderr == ""
    assert json.loads(outcome.stdout) == {"user": "dedicated-sql-user", "password": password}


def test_only_fixed_readonly_commands_are_sent_and_channels_are_closed(rig):
    assert _run(rig).connected
    scripts = [
        base64.b64decode(call.args[0].rsplit(" ", 1)[1]).decode("utf-16-le")
        for call in rig.ssh.exec_command.call_args_list
    ]
    assert len(scripts) == 2
    assert "Get-Item -LiteralPath" in scripts[0]
    assert "Get-ChildItem -LiteralPath" in scripts[0]
    assert "DB_NAME()" in scripts[1]
    assert " -E " in scripts[1]
    assert " -b " in scripts[1]
    assert " -d 'OrianaSandbox' " in scripts[1]
    for script in scripts:
        assert script.startswith("$ProgressPreference = 'SilentlyContinue'; ")
        assert "secret-" not in script
        assert not any(word in script.upper() for word in (
            "INSERT ", "UPDATE ", "DELETE ", "CREATE ", "ALTER ", "DROP ",
            "REMOVE-ITEM", "SET-CONTENT", "RESTART-", "RECYCLE",
        ))
    for stdin, stdout, _ in rig.responses:
        stdin.close.assert_called_once()
        stdout.channel.close.assert_called_once()


def test_all_resources_are_closed_in_reverse_order(rig):
    order = []
    rig.context.close.side_effect = lambda: order.append("context")
    rig.browser.close.side_effect = lambda: order.append("browser")
    rig.driver.stop.side_effect = lambda: order.append("driver")
    rig.ssh.close.side_effect = lambda: order.append("ssh")
    assert _run(rig).connected
    assert order == ["context", "browser", "driver", "ssh"]


@pytest.mark.parametrize("name", ["known_hosts_file", "authenticated_selector"])
def test_missing_connection_setting_blocks_before_ssh(rig, name):
    rig.sandbox.config.pop(name)
    result = _run(rig)
    assert result.status == "BLOCKED"
    rig.ssh.connect.assert_not_called()


@pytest.mark.parametrize("kind", ["missing", "empty"])
def test_unusable_host_keys_block_before_ssh(rig, kind):
    if kind == "missing":
        rig.sandbox.known_hosts.unlink()
    else:
        rig.sandbox.known_hosts.write_text("")
    result = _run(rig)
    assert "RUNTIME_SSH_HOST_KEYS" in _rules(result)
    rig.ssh.connect.assert_not_called()


def test_target_mismatch_blocks_before_network(rig):
    rig.sandbox.config["target"]["xml_root"] = r"C:\Oriana\Other\XML"
    assert _run(rig).status == "BLOCKED"
    rig.ssh.connect.assert_not_called()


@pytest.mark.parametrize("reported_database,connected", [("New", True), ("OrianaSandbox", False)])
def test_different_database_name_requires_exact_sql_probe_target(rig, reported_database, connected):
    rig.sandbox.config["target"]["sql_database"] = "New"
    rig.responses[1] = _channel_response(
        f"ORIANA_SQL_PROBE|{reported_database}|1\r\n".encode(),
    )
    rig.ssh.exec_command.side_effect = rig.responses
    result = _run(rig)
    assert result.connected is connected
    script = base64.b64decode(
        rig.ssh.exec_command.call_args_list[1].args[0].rsplit(" ", 1)[1],
    ).decode("utf-16-le")
    assert " -d 'New' " in script
    if not connected:
        assert "RUNTIME_SQL_TARGET" in _rules(result)
        rig.page.goto.assert_not_called()


def test_missing_credentials_block_without_network(rig):
    (rig.sandbox.path.parent / "runtime.credentials").unlink()
    assert "RUNTIME_CREDENTIALS" in _rules(_run(rig))
    rig.ssh.connect.assert_not_called()


def test_sql_server_cannot_inject_commands(rig):
    rig.sandbox.config["target"]["sql_server"] = "localhost'; Remove-Item 'x"
    assert "RUNTIME_CONFIGURATION" in _rules(_run(rig))
    rig.ssh.connect.assert_not_called()


def test_ssh_authentication_failure_is_redacted_and_closed(rig):
    rig.ssh.connect.side_effect = paramiko.AuthenticationException("secret-os-password")
    result = _run(rig)
    assert result.status == "ERROR"
    assert "RUNTIME_CONNECTION_SSH" in _rules(result)
    assert "secret-os-password" not in result.model_dump_json()
    rig.ssh.close.assert_called_once()
    rig.ssh.exec_command.assert_not_called()
    assert next(check for check in result.checks if check.name == "login").status == "SKIPPED"


def test_unknown_host_is_not_automatically_trusted(rig):
    rig.ssh.connect.side_effect = paramiko.SSHException("Host not found in known_hosts")
    assert _run(rig).status == "ERROR"
    assert isinstance(rig.ssh.set_missing_host_key_policy.call_args.args[0], paramiko.RejectPolicy)


@pytest.mark.parametrize("output,errors,exit_code", [
    (b"secret-output", b"", 1),
    (b"ORIANA_XML_READABLE", b"secret-error", 0),
    (b"", b"", 0),
    (b"unexpected", b"", 0),
    (b"x" * 65537, b"", 0),
], ids=["exit-error", "stderr-error", "empty", "unexpected", "oversized"])
def test_failed_xml_probe_stops_later_steps_and_hides_raw_output(rig, output, errors, exit_code):
    response = _channel_response(output, errors, exit_code)
    rig.ssh.exec_command.side_effect = [response]
    result = _run(rig)
    assert result.status == "ERROR"
    assert "secret-" not in result.model_dump_json()
    assert next(check for check in result.checks if check.name == "xml").status == "ERROR"
    assert next(check for check in result.checks if check.name == "sql").status == "SKIPPED"
    response[1].channel.close.assert_called_once()


def test_remote_sql_error_preserves_only_exit_code_and_numeric_sql_location(rig):
    from oriana_codegen.validators.stage4_runtime_acceptance.diagnostics import DeploymentDiagnostic

    environment, hosts, findings = connection.prepare_readonly_connection(rig.sandbox.path)
    assert not findings
    adapter = connection.ReadOnlyRuntimeAdapter(environment, hosts)
    adapter.ssh = rig.ssh
    rig.ssh.exec_command.side_effect = [
        _channel_response(errors=b"Msg 229, Level 14, State 5, Server private-server, Line 12\r\nprivate password\r\n", exit_code=1),
    ]
    with pytest.raises(connection._ProbeFailure) as captured:
        adapter._command("SELECT 1")
    diagnostic = DeploymentDiagnostic.from_error(captured.value, operation="execute_sql")
    assert diagnostic.remote_exit_code == 1
    assert diagnostic.sql_errors == [{"number": 229, "line": 12}]
    assert diagnostic.message == "SQL permission denied."
    assert "private" not in diagnostic.model_dump_json() and "password" not in diagnostic.model_dump_json()


@pytest.mark.parametrize("output,expected", [
    (b"", None), (b"ORIANA_SQL_EXIT=7\r\n", 7), (b"ORIANA_SQL_APPLIED\r\n", 0),
])
def test_remote_failure_confirms_sql_completion_only_with_an_exit_marker(rig, output, expected):
    environment, hosts, findings = connection.prepare_readonly_connection(rig.sandbox.path)
    assert not findings
    adapter = connection.ReadOnlyRuntimeAdapter(environment, hosts)
    adapter.ssh = rig.ssh
    rig.ssh.exec_command.side_effect = [_channel_response(output, b"synthetic error", 7)]
    with pytest.raises(connection._ProbeFailure) as captured:
        adapter._command("Synthetic local control")
    assert captured.value.sql_exit_code == expected


@pytest.mark.parametrize("sql_auth", ["windows", "sql"])
def test_large_unicode_sql_input_uses_stdin_after_credentials(rig, sql_auth):
    executable = shutil.which("powershell.exe")
    if executable is None:
        pytest.skip("Windows PowerShell is required for the stdin transport control")
    rig.sandbox.config["target"]["sql_auth"] = sql_auth
    _write(rig.sandbox.path, rig.sandbox.config)
    if sql_auth == "sql":
        with (rig.sandbox.path.parent / "runtime.credentials").open("a", encoding="utf-8") as handle:
            handle.write("sql_user: dedicated-sql-user\nsql_pass: synthetic-private-password\n")
    environment, hosts, findings = connection.prepare_readonly_connection(rig.sandbox.path)
    assert not findings
    adapter = connection.ReadOnlyRuntimeAdapter(environment, hosts)
    adapter.ssh = rig.ssh
    response = _channel_response(b"ok")
    rig.ssh.exec_command.side_effect = [response]
    sql_text = "SELECT N'\u00c1rv\u00edz';\nGO\n" * 3000
    adapter._command(
        "ConvertTo-Json @{sql=[Console]::In.ReadToEnd()} -Compress",
        use_sql_auth=sql_auth == "sql", input_text=sql_text,
    )
    command = rig.ssh.exec_command.call_args.args[0]
    assert len(command) < 4096 and "synthetic-private-password" not in command
    encoded = command.rsplit(" ", 1)[1]
    outcome = subprocess.run(
        [executable, "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
        input=response[0].write.call_args.args[0].encode("utf-8"),
        capture_output=True, timeout=15,
    )
    assert outcome.returncode == 0, outcome.stderr
    assert json.loads(outcome.stdout)["sql"] == sql_text


@pytest.mark.parametrize("output", [b"", b"1", b"ORIANA_SQL_PROBE|OtherDatabase|1"])
def test_sql_requires_database_identity_and_expected_value(rig, output):
    rig.ssh.exec_command.side_effect = [rig.responses[0], _channel_response(output)]
    result = _run(rig)
    assert "RUNTIME_SQL_TARGET" in _rules(result)
    assert not result.connected
    rig.page.goto.assert_not_called()


def test_remote_timeout_is_bounded_and_closes_channel(rig, monkeypatch):
    environment, findings = preflight.prepare_runtime_environment(rig.sandbox.path)
    assert environment is not None and not findings
    adapter = connection.ReadOnlyRuntimeAdapter(environment, rig.sandbox.known_hosts)
    adapter.ssh = rig.ssh
    response = _channel_response()
    response[1].channel.exit_status_ready.return_value = False
    rig.ssh.exec_command.side_effect = [response]
    times = iter([0, 3])
    monkeypatch.setattr(remote_connection, "time", SimpleNamespace(monotonic=lambda: next(times)))
    with pytest.raises(TimeoutError):
        adapter.check_xml_directory()
    response[1].channel.close.assert_called_once()


@pytest.mark.parametrize("marker,expected", [
    (b"", "command_start"),
    (b"sql_connect", "sql_connect"),
    (b"sql_execute", "sql_execute"),
    (b"sql_readback", "sql_readback"),
    (b"sql_close", "sql_close"),
    (b"private-untrusted-phase", "command_start"),
])
def test_remote_timeout_preserves_only_allowlisted_progress(rig, monkeypatch, marker, expected):
    from oriana_codegen.validators.stage4_runtime_acceptance.diagnostics import DeploymentDiagnostic

    environment, hosts, findings = connection.prepare_readonly_connection(rig.sandbox.path)
    assert not findings
    adapter = connection.ReadOnlyRuntimeAdapter(environment, hosts)
    adapter.ssh = rig.ssh
    output = (b"ORIANA_RUNTIME_PHASE=" + marker + b"\r\n" if marker else b"") + b"private-output"
    response = _channel_response(output, b"private-error")
    response[1].channel.exit_status_ready.return_value = False
    rig.ssh.exec_command.side_effect = [response]
    times = iter([0, 3])
    monkeypatch.setattr(remote_connection, "time", SimpleNamespace(monotonic=lambda: next(times)))
    with pytest.raises(TimeoutError) as captured:
        connection._query_sql_json(adapter, "SELECT private_input")
    assert captured.value.remote_phase == expected
    assert captured.value.stdout_bytes == len(output)
    assert captured.value.stderr_bytes == len(b"private-error")
    assert "private" not in str(captured.value)
    diagnostic = DeploymentDiagnostic.from_error(captured.value, phase="restore", operation="reconcile_business_writes")
    saved = DeploymentDiagnostic.model_validate_json(diagnostic.model_dump_json())
    assert saved.remote_phase == expected
    assert saved.stdout_bytes == len(output) and saved.stderr_bytes == len(b"private-error")
    assert f"remote_phase={expected}" in saved.summary()
    assert "private" not in saved.model_dump_json() and "private" not in saved.summary()
    response[1].channel.close.assert_called_once()


@pytest.mark.parametrize("chunk_size", [7, 4096])
def test_sql_json_progress_is_removed_even_when_markers_are_split(rig, chunk_size):
    environment, hosts, findings = connection.prepare_readonly_connection(rig.sandbox.path)
    assert not findings
    adapter = connection.ReadOnlyRuntimeAdapter(environment, hosts)
    adapter.ssh = rig.ssh
    output = (
        b"ORIANA_RUNTIME_PHASE=sql_connect\r\nORIANA_RUNTIME_PHASE=sql_execute\r\n"
        b"ORIANA_RUNTIME_PHASE=sql_readback\r\n{\"count\":1}\r\nORIANA_RUNTIME_PHASE=sql_close\r\n"
    )
    chunks = [output[start:start + chunk_size] for start in range(0, len(output), chunk_size)]
    response = _channel_response()
    response[1].channel.recv_ready.side_effect = lambda: bool(chunks)
    response[1].channel.recv.side_effect = lambda size: chunks.pop(0)
    rig.ssh.exec_command.side_effect = [response]
    assert connection._query_sql_json(adapter, "SELECT 1") == {"count": 1}
    response[1].channel.close.assert_called_once()


def test_sql_json_progress_script_is_valid_powershell(rig):
    executable = shutil.which("powershell.exe")
    if executable is None:
        pytest.skip("Windows PowerShell is required for the SQL progress syntax control")
    environment, hosts, findings = connection.prepare_readonly_connection(rig.sandbox.path)
    assert not findings
    adapter = MagicMock(environment=environment)
    adapter._command.return_value = "{}"
    assert connection._query_sql_json(adapter, "SELECT 1") == {}
    script = adapter._command.call_args.args[0]
    for phase in ("sql_connect", "sql_execute", "sql_readback", "sql_close"):
        assert f"Write-OrianaRuntimePhase '{phase}'" in script
    assert "[Console]::Out.Flush()" in script
    parser = (
        "$source=[Console]::In.ReadToEnd(); $parseErrors=$null; $tokens=$null; "
        "[void][System.Management.Automation.Language.Parser]::ParseInput("
        "$source,[ref]$tokens,[ref]$parseErrors); if($parseErrors.Count){exit 1}"
    )
    encoded = base64.b64encode(parser.encode("utf-16-le")).decode("ascii")
    outcome = subprocess.run(
        [executable, "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
        input=script.encode("utf-8"), capture_output=True, timeout=15,
    )
    assert outcome.returncode == 0


@pytest.mark.parametrize("status", [401, 404, 500])
def test_http_error_is_not_a_successful_spa_check(rig, status):
    rig.page.goto.return_value.status = status
    result = _run(rig)
    assert "RUNTIME_SPA_HTTP" in _rules(result)
    rig.password.fill.assert_not_called()
    rig.browser.close.assert_called_once()


@pytest.mark.parametrize("url", [
    "http://foreign.invalid/OrianaSandbox/",
    "http://localhost:8090/OtherInstance/",
])
def test_redirect_cannot_send_login_credentials_to_another_target(rig, url):
    rig.page.url = url
    result = _run(rig)
    assert "RUNTIME_SPA_TARGET" in _rules(result)
    rig.password.fill.assert_not_called()


def test_already_visible_authenticated_marker_cannot_prove_login(rig):
    rig.marker.is_visible.return_value = True
    result = _run(rig)
    assert "RUNTIME_LOGIN_MARKER" in _rules(result)
    rig.password.fill.assert_not_called()


@pytest.mark.parametrize("status,rule", [(422, "RUNTIME_LOGIN_HTTP"), (200, "RUNTIME_LOGIN_APPLICATION")])
@pytest.mark.parametrize("trigger", ["startup", "send", "marker", "hidden"])
def test_login_failure_cannot_become_authenticated(rig, status, rule, trigger):
    response = MagicMock(status=status)
    response.url = rig.page.url.rstrip("/") + "/EffectorProxyService.asmx/Login"
    response.headers = {}
    response.body.return_value = b'{"HasError":true,"ErrorMessage":"secret-app-password"}'

    def fail_login(*args, **kwargs):
        callback = rig.context.on.call_args.args[1]
        callback(response)
        return SimpleNamespace(status=200)

    if trigger == "startup":
        rig.page.goto.side_effect = fail_login
    elif trigger == "marker":
        rig.marker.wait_for.side_effect = fail_login
    elif trigger == "hidden":
        def fail_when_hidden(*args, **kwargs):
            if kwargs.get("state") == "hidden":
                fail_login()

        rig.username.wait_for.side_effect = fail_when_hidden
    else:
        rig.password.press.side_effect = fail_login
    result = _run(rig)
    assert result.status == "ERROR"
    assert rule in _rules(result)
    if trigger in {"marker", "hidden"}:
        rig.marker.wait_for.assert_called_once()
    else:
        rig.marker.wait_for.assert_not_called()
    if trigger == "startup":
        rig.username.fill.assert_not_called()
        rig.password.fill.assert_not_called()
        rig.password.press.assert_not_called()
    assert "secret-app-password" not in result.model_dump_json()
    rig.context.close.assert_called_once()
    rig.ssh.close.assert_called_once()


def test_login_uses_short_marker_wait_and_one_shared_budget(rig):
    rig.sandbox.config["timeout_seconds"] = 120
    _write(rig.sandbox.path, rig.sandbox.config)
    result = _run(rig)
    assert result.connected
    assert rig.marker.wait_for.call_args.kwargs["timeout"] <= 250
    assert rig.username.wait_for.call_args.kwargs["timeout"] <= 30000
    assert rig.password.wait_for.call_args.kwargs["timeout"] <= 30000


@pytest.mark.parametrize("encoded", [False, True])
def test_anonymous_login_probe_is_resolved_only_after_verified_login(rig, tmp_path, encoded):
    from oriana_codegen.validators.stage4_runtime_acceptance import application_errors

    request = {"TryUserPass": True, "DisplayProfile": "Desktop"}
    response = MagicMock(status=422)
    response.url = rig.page.url.rstrip("/") + "/EffectorProxyService.asmx/Login"
    response.headers = {}
    response.request.post_data_json = {"requestJson": json.dumps(request) if encoded else request}
    response.request.frame.page = rig.page
    response.body.return_value = b'{"HasError":true,"ErrorMessage":"session expired 261125210419.0229"}'

    def probe(*args, **kwargs):
        rig.context.on.call_args.args[1](response)
        return SimpleNamespace(status=200)

    rig.page.goto.side_effect = probe
    environment, hosts, findings = connection.prepare_readonly_connection(rig.sandbox.path)
    assert environment is not None and not findings
    adapter = connection.ReadOnlyRuntimeAdapter(environment, hosts)
    try:
        adapter.application_errors.directory = tmp_path
        adapter.open_application()
        assert len(adapter.application_errors.errors) == 1
        assert adapter.application_errors.errors[0].authentication_probe == "pending"
        adapter.login()
        assert not adapter.application_errors.errors
        diagnostics = application_errors.load_application_diagnostics(tmp_path)
        assert len(diagnostics) == 1 and diagnostics[0].resolved_login_probe
        payload = {"status": "FAIL"}
        application_errors.apply_application_diagnostics(payload, diagnostics)
        assert "root_cause" not in payload
        assert payload["application_diagnostics"][0]["authentication_probe"] == "resolved"
        rig.password.press.assert_called_once()
        rig.marker.wait_for.assert_called_once()
    finally:
        adapter.close()


@pytest.mark.parametrize("trigger", ["send", "marker", "hidden", "foreign_page"])
def test_anonymous_login_probe_never_hides_a_real_login_failure(rig, trigger):
    response = MagicMock(status=422)
    response.url = rig.page.url.rstrip("/") + "/EffectorProxyService.asmx/Login"
    response.headers = {}
    response.request.post_data_json = {"requestJson": {"TryUserPass": True, "DisplayProfile": "Desktop"}}
    response.request.frame.page = MagicMock() if trigger == "foreign_page" else rig.page
    response.body.return_value = b'{"HasError":true}'

    def startup(*args, **kwargs):
        rig.context.on.call_args.args[1](response)
        return SimpleNamespace(status=200)

    def fail(*args, **kwargs):
        response.request.post_data_json = {"requestJson": {"UserName": "app-test-user", "Password": "secret-app-password"}}
        rig.context.on.call_args.args[1](response)

    rig.page.goto.side_effect = startup
    if trigger == "send":
        rig.password.press.side_effect = fail
    elif trigger == "marker":
        rig.marker.wait_for.side_effect = fail
    elif trigger == "hidden":
        rig.password.wait_for.side_effect = lambda *args, **kwargs: fail() if kwargs.get("state") == "hidden" else None
    result = _run(rig)
    assert result.status == "ERROR" and "RUNTIME_LOGIN_HTTP" in _rules(result)
    if trigger == "foreign_page":
        rig.password.fill.assert_not_called()
    assert "secret-app-password" not in result.model_dump_json()


def test_login_timeout_is_error_not_business_rejection_and_all_resources_close(rig):
    rig.marker.wait_for.side_effect = playwright_api.TimeoutError("secret-app-password")
    result = _run(rig)
    assert "RUNTIME_CONNECTION_LOGIN" in _rules(result)
    assert result.status == "ERROR"
    assert "secret-app-password" not in result.model_dump_json()
    rig.context.close.assert_called_once()
    rig.browser.close.assert_called_once()
    rig.driver.stop.assert_called_once()
    rig.ssh.close.assert_called_once()


def test_browser_launch_failure_stops_driver_and_ssh(rig):
    rig.driver.chromium.launch.side_effect = playwright_api.Error("secret-debug-details")
    result = _run(rig)
    assert "RUNTIME_CONNECTION_SPA" in _rules(result)
    assert "secret-debug-details" not in result.model_dump_json()
    rig.driver.stop.assert_called_once()
    rig.ssh.close.assert_called_once()


def test_cleanup_failure_does_not_hide_passed_probes_or_prevent_other_closes(rig):
    rig.context.close.side_effect = playwright_api.Error("secret-cleanup-details")
    result = _run(rig)
    assert result.status == "ERROR"
    assert "RUNTIME_CONNECTION_CLEANUP" in _rules(result)
    assert next(check for check in result.checks if check.name == "login").status == "PASS"
    assert next(check for check in result.checks if check.name == "cleanup").status == "ERROR"
    rig.browser.close.assert_called_once()
    rig.driver.stop.assert_called_once()
    rig.ssh.close.assert_called_once()
    assert "secret-cleanup-details" not in result.model_dump_json()


def test_cross_origin_requests_are_aborted(rig):
    environment, findings = preflight.prepare_runtime_environment(rig.sandbox.path)
    assert environment is not None and not findings
    adapter = connection.ReadOnlyRuntimeAdapter(environment, rig.sandbox.known_hosts)
    route = MagicMock()
    route.request.url = "http://other.invalid/login"
    adapter._route_same_origin(route)
    route.abort.assert_called_once()
    route.continue_.assert_not_called()
    route = MagicMock()
    route.request.url = "http://localhost:8090/OrianaSandbox-BE/api/Login"
    adapter._route_same_origin(route)
    route.continue_.assert_called_once()


def test_secret_passwords_are_masked_in_prepared_credentials(sandbox):
    environment, findings = preflight.prepare_runtime_environment(sandbox.path)
    assert environment is not None and not findings
    assert "secret-" not in repr(environment)
    assert "secret-" not in environment.credentials.model_dump_json()


def test_cli_requires_explicit_permission_and_bypasses_stage_settings(sandbox, monkeypatch, capsys):
    monkeypatch.setattr(cli, "load_settings", lambda: pytest.fail("Unrelated Stage 1-3 settings loaded"))
    code = cli.main(["runtime-connect", "--config", str(sandbox.path), "--json"])
    payload = json.loads(capsys.readouterr().out)
    assert code == 1
    assert payload["status"] == "BLOCKED"
    assert payload["findings"][0]["rule_id"] == "RUNTIME_CONNECTION_APPROVAL"


def test_cli_success_and_human_output(rig, capsys):
    code = cli.main([
        "runtime-connect", "--config", str(rig.sandbox.path), "--allow-readonly-connect",
    ])
    assert code == 0
    output = capsys.readouterr().out
    assert "CONNECTED" in output
    assert "no deployment or business acceptance" in output
    assert "secret-" not in output


def test_real_chromium_login_on_loopback_fixture_only(sandbox, fake_ssh):
    with playwright_api.sync_playwright() as driver:
        executable = Path(driver.chromium.executable_path)
    if not executable.is_file():
        pytest.skip("Install local Chromium with python -m playwright install chromium")

    requests = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            requests.append(self.path)
            body = b"""<!doctype html><html><body>
<form><input name="username"><input name="password" type="password">
<button type="submit">Login</button></form>
<script>document.querySelector('form').addEventListener('submit', event => {
 event.preventDefault();
 if (document.querySelector('[name=username]').value === 'app-test-user' &&
     document.querySelector('[name=password]').value === 'secret-app-password') {
   document.querySelector('form').remove();
   const marker = document.createElement('div');
   marker.id = 'authenticated'; marker.textContent = 'Local test signed in';
   document.body.appendChild(marker);
 }
});</script></body></html>"""
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *args):
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        sandbox.config["target"]["spa_url"] = (
            f"http://127.0.0.1:{server.server_port}/OrianaSandbox/"
        )
        sandbox.config["browser_executable"] = str(executable)
        sandbox.config["timeout_seconds"] = 10
        _write(sandbox.path, sandbox.config)
        result = connection.run_readonly_connection(sandbox.path, allow_readonly_connect=True)
        assert result.connected, result.model_dump_json()
        assert all(check.status == "PASS" for check in result.checks)
        fake_ssh.client.close.assert_called_once()
        assert requests and all(path.startswith("/OrianaSandbox/") for path in requests)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    assert not thread.is_alive()
