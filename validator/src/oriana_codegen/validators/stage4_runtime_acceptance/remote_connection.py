"""Bounded SSH commands and SQL readback without browser dependencies."""

from __future__ import annotations

import base64
import json
import re
import time
from pathlib import Path
from typing import TYPE_CHECKING

from oriana_codegen.validators.stage4_runtime_acceptance.preflight import PreparedRuntimeEnvironment

if TYPE_CHECKING:
    from paramiko import SSHClient


_REMOTE_PHASE_MARKER = re.compile(
    rb"(?m)^ORIANA_RUNTIME_PHASE=(sql_connect|sql_execute|sql_readback|sql_close)\r?\n"
)

_READBACK_VALUE_FUNCTION = r"""
function Get-OrianaReadbackValue {
    param($reader, [int]$i)
    $culture = [System.Globalization.CultureInfo]::InvariantCulture
    switch -Regex ($reader.GetDataTypeName($i).ToLowerInvariant()) {
        '^(decimal|numeric)$' { return $reader.GetSqlDecimal($i).ToString() }
        '^date$' { return $reader.GetValue($i).ToString('yyyy-MM-dd', $culture) }
        '^(datetime|datetime2|smalldatetime|datetimeoffset)$' {
            return $reader.GetValue($i).ToString('o', $culture)
        }
        '^(float|real)$' { return $reader.GetValue($i).ToString('R', $culture) }
        '^bit$' { if ($reader.GetValue($i)) { return '1' } else { return '0' } }
        '^(money|smallmoney|tinyint|smallint|int|bigint)$' {
            return [System.Convert]::ToString($reader.GetValue($i), $culture)
        }
        '^(char|varchar|text|nchar|nvarchar|ntext)$' { return $reader.GetString($i) }
        '^uniqueidentifier$' { return $reader.GetValue($i).ToString('D') }
        '^time$' { return $reader.GetValue($i).ToString('c', $culture) }
        default { throw 'Unsupported readback SQL type' }
    }
}
"""


class _RemoteCommandTimeout(TimeoutError):
    def __init__(self, remote_phase: str, stdout_bytes: int, stderr_bytes: int):
        super().__init__(f"Runtime command timed out; last confirmed phase: {remote_phase}.")
        self.remote_phase = remote_phase
        self.stdout_bytes = stdout_bytes
        self.stderr_bytes = stderr_bytes


class _ProbeFailure(RuntimeError):
    """A fixed diagnostic; never includes remote output or credential-bearing exceptions."""

    def __init__(
        self, rule_id: str, message: str, *, remote_exit_code: int | None = None,
        sql_errors: tuple[tuple[int, int], ...] = (), sql_exit_code: int | None = None,
    ):
        super().__init__(message)
        self.rule_id = rule_id
        self.remote_exit_code = remote_exit_code
        self.sql_errors = sql_errors
        self.sql_exit_code = sql_exit_code


def _ps_literal(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _sqlcmd_auth(mode: str) -> tuple[str, str]:
    if mode == "sql":
        return "$env:SQLCMDPASSWORD = $sqlCredentials.password; ", "-U $sqlCredentials.user"
    return "", "-E"


def _sql_connection_auth(mode: str) -> str:
    if mode == "sql":
        return (
            "$builder['Integrated Security'] = $false; "
            "$builder['User ID'] = $sqlCredentials.user; "
            "$builder['Password'] = $sqlCredentials.password; "
        )
    return "$builder['Integrated Security'] = $true; "


class RemoteRuntimeAdapter:
    """Own the SSH connection, bounded commands and exact-key SQL readback."""

    def __init__(self, environment: PreparedRuntimeEnvironment, known_hosts: Path):
        self.environment = environment
        self.known_hosts = known_hosts
        self.ssh: SSHClient | None = None

    def connect_ssh(self) -> None:
        import paramiko

        config = self.environment.config
        credentials = self.environment.credentials
        self.ssh = paramiko.SSHClient()
        self.ssh.load_host_keys(str(self.known_hosts))
        self.ssh.set_missing_host_key_policy(paramiko.RejectPolicy())
        self.ssh.connect(
            hostname=config.target.ssh_host,
            port=config.target.ssh_port,
            username=credentials.os_user,
            password=credentials.os_pass.get_secret_value(),
            look_for_keys=False,
            allow_agent=False,
            timeout=config.timeout_seconds,
            banner_timeout=config.timeout_seconds,
            auth_timeout=config.timeout_seconds,
        )

    def _command(self, script: str, *, use_sql_auth: bool = False, input_text: str | None = None) -> str:
        assert self.ssh is not None
        payload = None
        if use_sql_auth:
            credentials = self.environment.credentials
            if (
                self.environment.config.target.sql_auth != "sql" or not credentials.sql_user
                or credentials.sql_pass is None or not credentials.sql_pass.get_secret_value()
            ):
                raise _ProbeFailure("RUNTIME_SQL_CREDENTIALS", "SQL authentication credentials are missing.")
            payload = json.dumps({
                "user": credentials.sql_user,
                "password": credentials.sql_pass.get_secret_value(),
            }) + "\n"
            script = "$sqlCredentials = ConvertFrom-Json -InputObject ([Console]::In.ReadLine()); " + script
        if input_text is not None:
            payload = (payload or "") + input_text
        script = (
            "$ProgressPreference = 'SilentlyContinue'; "
            "[Console]::InputEncoding = New-Object System.Text.UTF8Encoding($false); "
            "[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false); " + script
        )
        encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
        stdin, stdout, _ = self.ssh.exec_command(
            f"powershell.exe -NoProfile -NonInteractive -EncodedCommand {encoded}",
            timeout=self.environment.config.timeout_seconds,
        )
        channel = stdout.channel
        output, errors = bytearray(), bytearray()
        deadline = time.monotonic() + self.environment.config.timeout_seconds
        try:
            try:
                if payload is not None:
                    stdin.write(payload)
                    stdin.flush()
            finally:
                stdin.close()
            while True:
                if channel.recv_ready():
                    output.extend(channel.recv(32768))
                if channel.recv_stderr_ready():
                    errors.extend(channel.recv_stderr(32768))
                if len(output) + len(errors) > 65536:
                    raise _ProbeFailure("RUNTIME_REMOTE_OUTPUT", "Remote diagnostic output exceeded its limit.")
                if channel.exit_status_ready() and not channel.recv_ready() and not channel.recv_stderr_ready():
                    break
                if time.monotonic() >= deadline:
                    raise TimeoutError("Runtime command timed out.")
                time.sleep(0.01)
            exit_code = channel.recv_exit_status()
            clean_output = _REMOTE_PHASE_MARKER.sub(b"", output)
            if exit_code != 0 or errors:
                sql_exit = re.search(rb"(?m)^ORIANA_SQL_EXIT=(-?\d+)\r?$", clean_output)
                sql_errors = tuple(
                    (int(number), int(line))
                    for number, line in re.findall(
                        r"Msg (\d{1,10}), Level \d+, State \d+,(?: Server [^\r\n,]+,)? Line (\d{1,10})",
                        (clean_output + errors).decode("utf-8-sig", errors="replace"),
                    )[:256]
                )
                raise _ProbeFailure(
                    "RUNTIME_REMOTE_COMMAND", "Remote runtime command reported an error; raw output is withheld.",
                    remote_exit_code=exit_code, sql_errors=sql_errors,
                    sql_exit_code=int(sql_exit[1]) if sql_exit is not None else (
                        0 if clean_output.strip() == b"ORIANA_SQL_APPLIED" else None
                    ),
                )
            return clean_output.decode("utf-8-sig").strip()
        except TimeoutError:
            phases = _REMOTE_PHASE_MARKER.findall(output)
            raise _RemoteCommandTimeout(
                phases[-1].decode("ascii") if phases else "command_start", len(output), len(errors),
            ) from None
        finally:
            channel.close()

    def check_xml_directory(self) -> None:
        root = _ps_literal(self.environment.config.target.xml_root)
        output = self._command(
            "$ErrorActionPreference = 'Stop'; "
            f"$item = Get-Item -LiteralPath {root}; "
            "if (-not $item.PSIsContainer) { throw 'Not a directory' }; "
            f"Get-ChildItem -LiteralPath {root} -ErrorAction Stop | Select-Object -First 1 | Out-Null; "
            "Write-Output 'ORIANA_XML_READABLE'"
        )
        if output != "ORIANA_XML_READABLE":
            raise _ProbeFailure("RUNTIME_XML", "XML directory readability was not confirmed.")

    def check_sql(self) -> None:
        config = self.environment.config
        database = _ps_literal(config.target.sql_database)
        server = _ps_literal(config.target.sql_server)
        query = _ps_literal("SET NOCOUNT ON; SELECT N'ORIANA_SQL_PROBE|' + DB_NAME() + N'|1';")
        auth_setup, auth_switch = _sqlcmd_auth(config.target.sql_auth)
        output = self._command(
            "$ErrorActionPreference = 'Stop'; " + auth_setup +
            f"$result = & sqlcmd -S {server} {auth_switch} -d {database} -Q {query} "
            f"-b -r 1 -h -1 -W -l {config.timeout_seconds} -t {config.timeout_seconds}; "
            "if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }; $result",
            use_sql_auth=config.target.sql_auth == "sql",
        )
        if output.casefold() != f"ORIANA_SQL_PROBE|{config.target.sql_database}|1".casefold():
            raise _ProbeFailure(
                "RUNTIME_SQL_TARGET", "SQL probe did not confirm the configured database and expected value.",
            )

    def read_record(
        self, schema: str, table: str, key_column: str,
        record_id: int | str, columns: list[str],
    ) -> list[dict[str, str | None]]:
        """Fetch at most two exact-key rows using a parameter, never caller-supplied SQL."""
        identifiers = [schema, table, key_column, *columns]
        if (
            not columns or len(columns) > 32 or len(columns) != len({name.casefold() for name in columns})
            or any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,127}", value) for value in identifiers)
            or type(record_id) not in (int, str)
            or (isinstance(record_id, int) and not -(2**63) <= record_id < 2**63)
            or (isinstance(record_id, str) and not 0 < len(record_id) <= 4000)
        ):
            raise ValueError("Record binding must contain safe identifiers, an exact key and bounded columns.")
        selected = ", ".join(f"[{column}]" for column in columns)
        query = (
            f"SELECT TOP (2) {selected} FROM [{schema}].[{table}] "
            f"WHERE [{key_column}] = @record_id"
        )
        key_value = _ps_literal(str(record_id))
        parameter = (
            "$parameter = $command.Parameters.Add('@record_id', [System.Data.SqlDbType]::BigInt); "
            f"$parameter.Value = [long]{key_value}; "
            if isinstance(record_id, int) else
            "$parameter = $command.Parameters.Add('@record_id', [System.Data.SqlDbType]::NVarChar, 4000); "
            f"$parameter.Value = {key_value}; "
        )
        target = self.environment.config.target
        output = self._command(
            "$ErrorActionPreference = 'Stop'; "
            "[System.Threading.Thread]::CurrentThread.CurrentCulture = "
            "[System.Globalization.CultureInfo]::InvariantCulture; "
            + _READBACK_VALUE_FUNCTION +
            "$builder = New-Object System.Data.SqlClient.SqlConnectionStringBuilder; "
            f"$builder['Data Source'] = {_ps_literal(target.sql_server)}; "
            f"$builder['Initial Catalog'] = {_ps_literal(target.sql_database)}; "
            + _sql_connection_auth(target.sql_auth) +
            f"$builder['Connect Timeout'] = {self.environment.config.timeout_seconds}; "
            "$connection = New-Object System.Data.SqlClient.SqlConnection($builder.ConnectionString); "
            "$reader = $null; $command = $null; "
            "try { $connection.Open(); $command = $connection.CreateCommand(); "
            f"$command.CommandTimeout = {self.environment.config.timeout_seconds}; "
            f"$command.CommandText = {_ps_literal(query)}; "
            + parameter +
            "$reader = $command.ExecuteReader(); "
            "$rows = New-Object 'System.Collections.Generic.List[object]'; "
            "while ($reader.Read()) { $row = [ordered]@{}; "
            "for ($i = 0; $i -lt $reader.FieldCount; $i++) { "
            "$row[$reader.GetName($i)] = if ($reader.IsDBNull($i)) { $null } "
            "else { Get-OrianaReadbackValue $reader $i }; "
            "}; $rows.Add($row) }; "
            "ConvertTo-Json -InputObject @($rows.ToArray()) -Compress -Depth 4 "
            "} finally { if ($null -ne $reader) { $reader.Dispose() }; "
            "if ($null -ne $command) { $command.Dispose() }; $connection.Dispose() }",
            use_sql_auth=target.sql_auth == "sql",
        )
        try:
            rows = json.loads(output)
        except (ValueError, UnicodeError):
            raise _ProbeFailure("RUNTIME_RECORD_OUTPUT", "Record readback did not return valid JSON.") from None
        if (
            not isinstance(rows, list) or len(rows) > 2
            or any(
                not isinstance(row, dict) or set(row) != set(columns)
                or any(value is not None and not isinstance(value, str) for value in row.values())
                for row in rows
            )
        ):
            raise _ProbeFailure("RUNTIME_RECORD_OUTPUT", "Record readback returned an unexpected result shape.")
        return rows


def _query_sql_json(adapter: RemoteRuntimeAdapter, statement: str) -> dict:
    target = adapter.environment.config.target
    timeout = adapter.environment.config.timeout_seconds
    command = (
        "$ErrorActionPreference='Stop'; $OutputEncoding=New-Object System.Text.UTF8Encoding($false); "
        "function Write-OrianaRuntimePhase([string]$phase) {"
        "[Console]::Out.WriteLine('ORIANA_RUNTIME_PHASE='+$phase); [Console]::Out.Flush()}; "
        "$builder=New-Object System.Data.SqlClient.SqlConnectionStringBuilder; "
        f"$builder['Data Source']={_ps_literal(target.sql_server)}; "
        f"$builder['Initial Catalog']={_ps_literal(target.sql_database)}; "
        + _sql_connection_auth(target.sql_auth) +
        f"$builder['Connect Timeout']={timeout}; "
        "$connection=New-Object System.Data.SqlClient.SqlConnection($builder.ConnectionString); "
        "$command=$null; try {Write-OrianaRuntimePhase 'sql_connect'; "
        "$connection.Open(); $command=$connection.CreateCommand(); "
        f"$command.CommandTimeout={timeout}; $command.CommandText=[Console]::In.ReadToEnd(); "
        "Write-OrianaRuntimePhase 'sql_execute'; $reader=$command.ExecuteReader(); "
        "try {Write-OrianaRuntimePhase 'sql_readback'; $parts=New-Object System.Text.StringBuilder; "
        "while($reader.Read()){[void]$parts.Append($reader.GetString(0))}; $parts.ToString()} "
        "finally {$reader.Dispose()}} finally {Write-OrianaRuntimePhase 'sql_close'; "
        "if($null -ne $command){$command.Dispose()}; $connection.Dispose()}"
    )
    output = adapter._command(command, use_sql_auth=target.sql_auth == "sql", input_text=statement)
    try:
        result = json.loads(output)
    except json.JSONDecodeError as error:
        raise _ProbeFailure(
            "RUNTIME_SQL_JSON",
            f"SQL readback is not valid JSON (characters={len(output)}, position={error.pos}).",
        ) from None
    if not isinstance(result, dict):
        raise _ProbeFailure("RUNTIME_SQL_JSON", "SQL readback is not a JSON object.")
    return result