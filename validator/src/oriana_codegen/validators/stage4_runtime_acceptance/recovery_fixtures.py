"""Application-independent fixture ownership, observation and cleanup."""

from __future__ import annotations

import json
import re
from contextvars import ContextVar, Token
from dataclasses import asdict, dataclass, replace
from functools import partial
from typing import TYPE_CHECKING
from urllib.parse import urlsplit
from uuid import UUID, uuid4

from oriana_codegen.validators.inventory import local_name
from oriana_codegen.validators.stage4_runtime_acceptance.connection import _ProbeFailure, _query_sql_json
from oriana_codegen.validators.stage4_runtime_acceptance.evidence import write_json as _atomic_json

if TYPE_CHECKING:
    from playwright.sync_api import Request, Response
    from oriana_codegen.validators.stage4_runtime_acceptance.connection import ReadOnlyRuntimeAdapter
    from oriana_codegen.validators.stage4_runtime_acceptance.deployment import RuntimeDeployment


_active_recovery: ContextVar[FixtureRecovery | None] = ContextVar("runtime_recovery", default=None)


_KEY_TYPES = {"int", "bigint", "smallint", "tinyint", "uniqueidentifier"}


_GUID = r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}"


def _identifier(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value):
        raise ValueError("Invalid fixture SQL identifier.")
    return "[" + value + "]"


def _literal(value: str) -> str:
    return "N'" + value.replace("'", "''") + "'"


def _identity(value: object, key_type: str) -> int | str:
    if key_type not in _KEY_TYPES:
        raise ValueError("Unsupported fixture primary-key type.")
    if key_type == "uniqueidentifier":
        if isinstance(value, str) and re.fullmatch(_GUID, value):
            identifier = UUID(value)
            if identifier.int != 0:
                return str(identifier)
        raise _ProbeFailure("RUNTIME_FIXTURE_IDENTITY", "Native business response has no valid GUID primary key.")
    if isinstance(value, str) and re.fullmatch(r"[1-9][0-9]*", value):
        value = int(value)
    if type(value) is not int or not 0 < value <= 9223372036854775807:
        raise _ProbeFailure("RUNTIME_FIXTURE_IDENTITY", "Native business response has no valid integer primary key.")
    return value


def _identity_sql(value: int | str, key_type: str) -> str:
    try:
        checked = _identity(value, key_type)
    except _ProbeFailure:
        raise _ProbeFailure("RUNTIME_FIXTURE_IDENTITY", "Captured fixture primary-key evidence is invalid.") from None
    if type(checked) is not type(value) or checked != value:
        raise _ProbeFailure("RUNTIME_FIXTURE_IDENTITY", "Captured fixture primary-key evidence is invalid.")
    return f"CONVERT(uniqueidentifier,{_literal(checked)})" if isinstance(checked, str) else str(checked)


@dataclass(frozen=True)
class FixtureTable:
    table: str
    key: str
    business_object: str
    marker_columns: tuple[str, ...]
    schema: str = "dbo"
    aliases: tuple[str, ...] = ()
    key_type: str = "int"

    def __post_init__(self) -> None:
        for value in (self.table, self.key, self.schema, *self.marker_columns):
            _identifier(value)
        if not self.business_object:
            raise ValueError("Fixture ownership bindings are required.")
        if self.key_type not in _KEY_TYPES:
            raise ValueError("Unsupported fixture primary-key type.")

    @property
    def qualified(self) -> str:
        return _identifier(self.schema) + "." + _identifier(self.table)


def _request_business_object(payload: object, operation: str) -> str | None:
    if isinstance(payload, dict) and "requestJson" in payload:
        payload = _decode_envelope(payload["requestJson"])
    if not isinstance(payload, dict):
        return None
    if operation.lower() == "savedata" and "Actions" in payload:
        actions = payload["Actions"]
        if ("BusinessObjectType" in payload or not isinstance(actions, list) or len(actions) != 1
                or not isinstance(actions[0], dict) or actions[0].get("ActionType") != "Save"):
            return None
        business = actions[0].get("BusinessObject")
        payload = business if isinstance(business, dict) else {}
    binding = payload.get("BusinessObjectType")
    return binding if isinstance(binding, str) and binding else None


def response_identity(response: Response, business_object: str, key: str, key_type: str = "int") -> set[int | str]:
    """Read only the native response's primary key, never nested foreign keys."""
    if not 200 <= response.status < 300 or not urlsplit(response.url).path.rstrip("/").lower().endswith(
        ("/createformdata", "/savedata")
    ):
        return set()
    operation = urlsplit(response.url).path.rstrip("/").rsplit("/", 1)[-1]
    if _request_business_object(response.request.post_data_json, operation) != business_object:
        return set()
    payload = response.json()
    if isinstance(payload, dict) and "d" in payload:
        payload = _decode_envelope(payload["d"])
    if not isinstance(payload, dict):
        raise _ProbeFailure("RUNTIME_FIXTURE_IDENTITY", "Native business response is not an object.")
    if operation.lower() == "savedata" and "BusinessObject" not in payload:
        if (set(payload) != {"Ret", "Error", "ExecutionTime"}
                or type(payload["Ret"]) is not int or payload["Ret"] != 0
                or payload["Error"] is not None
                or type(payload["ExecutionTime"]) is not int or payload["ExecutionTime"] < -1):
            status = payload.get("Ret")
            status = status if type(status) is int else type(status).__name__
            shape = ", ".join(f"{field}={type(payload.get(field)).__name__}" for field in ("Error", "ExecutionTime"))
            raise _ProbeFailure("RUNTIME_FIXTURE_IDENTITY",
                                f"Native save response has no verified success acknowledgement. Ret={status}; {shape}.")
        return set()
    business = payload.get("BusinessObject")
    if not isinstance(business, dict) or business.get("UniqueID") != key:
        raise _ProbeFailure("RUNTIME_FIXTURE_IDENTITY", "Native business response has an unrecognized primary-key binding.")
    fields = business.get("AllFields")
    value = fields.get(key) if isinstance(fields, dict) else None
    return {_identity(value, key_type)}


def _decode_envelope(value: object) -> dict:
    if not isinstance(value, str) or len(value) > 16 * 1024 * 1024:
        raise _ProbeFailure("RUNTIME_FIXTURE_IDENTITY", "Native API envelope is invalid or exceeds the size bound.")
    try:
        result = json.loads(value)
    except json.JSONDecodeError:
        raise _ProbeFailure("RUNTIME_FIXTURE_IDENTITY", "Native API envelope is not valid JSON.") from None
    if not isinstance(result, dict):
        raise _ProbeFailure("RUNTIME_FIXTURE_IDENTITY", "Native API envelope is not a JSON object.")
    return result


class FixtureRecovery:
    def __init__(
        self, deployment: RuntimeDeployment, tables: tuple[FixtureTable, ...],
        prefix: str,
    ):
        if not tables or len({table.qualified for table in tables}) != len(tables):
            raise ValueError("Distinct fixture tables are required in child-first cleanup order.")
        if len({table.business_object for table in tables}) != len(tables):
            raise ValueError("Distinct business object bindings are required.")
        if not re.fullmatch(r"s4_[0-9a-f]{32}_", prefix):
            raise ValueError("A unique generated-test run prefix is required.")
        self.deployment = deployment
        self.tables = tables
        self.prefix = prefix
        self.identities: dict[str, set[int | str]] = {}
        for table in tables:
            self.identities.update(dict.fromkeys((table.business_object, *table.aliases), set()))
        self.label_hash: str | None = None
        self.original_label_hash: str | None = None
        self.original_tables: dict[str, str | None] = {}
        self.table_hashes: dict[str, str] = {}
        self.state = "uninitialized"
        self.cleaned = False
        self.writes_attempted = False
        self.write_operations: list[dict] = []
        self._write_requests: dict[Request, dict] = {}
        self.writers = [deployment.adapter]
        self.observed_pages: set[int] = set()
        self.token: Token | None = None
        self.business_journal_format = "absent"

    @classmethod
    def discover(cls, deployment: RuntimeDeployment) -> FixtureRecovery | None:
        bindings: dict[tuple[str, str], FixtureTable] = {}
        for artifact in deployment.inventory.xml_artifacts:
            if artifact.root_type != "BusinessObject" or artifact.root is None:
                continue
            values = {local_name(child.tag): (child.text or "").strip() for child in artifact.root}
            name, key = values.get("DataTable"), values.get("UniqueIDColumn")
            if not name:
                continue
            if not key:
                raise _ProbeFailure("RUNTIME_FIXTURE_BINDING", "A mutable business object has no stable primary key.")
            parts = name.split(".")
            if len(parts) > 2:
                raise _ProbeFailure("RUNTIME_FIXTURE_BINDING", "Cross-database fixture tables are not supported.")
            schema, table = parts if len(parts) == 2 else ("dbo", name)
            schema, table, key = (value.strip("[]") for value in (schema, table, key))
            previous = bindings.get((schema, table))
            if previous is not None:
                if previous.key != key:
                    raise _ProbeFailure("RUNTIME_FIXTURE_BINDING", "Business objects disagree about their table primary key.")
                bindings[schema, table] = replace(previous, aliases=(*previous.aliases, artifact.name))
            else:
                bindings[schema, table] = FixtureTable(table, key, artifact.name, (), schema)
        if not bindings:
            return None
        recovery = cls(deployment, tuple(bindings.values()), "s4_" + uuid4().hex + "_")
        recovery.original_label_hash = recovery._fingerprint_labels()
        for table in recovery.tables:
            recovery.original_tables[table.qualified] = recovery._snapshot_table(table)
        recovery.state = "prepared"
        recovery.journal()
        return recovery

    def _query(self, statement: str) -> dict:
        return _query_sql_json(self.deployment.adapter, statement)

    @property
    def _label_hash(self) -> str:
        return (
            "CONVERT(varchar(64),HASHBYTES('SHA2_256',CONVERT(varbinary(max),"
            "COALESCE((SELECT * FROM dbo.FSYS_LabelLookup "
            "ORDER BY TableName,FieldName,Lang,LookupID,Department FOR JSON PATH,INCLUDE_NULL_VALUES),N'[]'))),2)"
        )

    def _fingerprint_labels(self) -> str:
        return self._checked_hash(self._query(
            f"SET NOCOUNT ON; SELECT {self._label_hash} AS sha256 FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;"
        ))

    @staticmethod
    def _checked_hash(result: dict) -> str:
        value = result.get("sha256")
        if not isinstance(value, str) or not re.fullmatch(r"[0-9A-Fa-f]{64}", value):
            raise _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "SQL baseline fingerprint is unavailable.")
        return value

    @staticmethod
    def _table_hash(table: FixtureTable, condition: str = "1=1") -> str:
        return ("CONVERT(varchar(64),HASHBYTES('SHA2_256',CONVERT(varbinary(max),COALESCE(("
                f"SELECT * FROM {table.qualified} WHERE {condition} ORDER BY {_identifier(table.key)} "
                "FOR JSON PATH,INCLUDE_NULL_VALUES),N'[]'))),2)")

    def _snapshot_table(self, table: FixtureTable) -> str | None:
        result = self._query(
            f"SELECT CASE WHEN OBJECT_ID({_literal(table.qualified)},'U') IS NULL THEN 0 ELSE 1 END AS present "
            "FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;"
        )
        if result == {"present": 0} and type(result["present"]) is int:
            return None
        if result != {"present": 1} or type(result["present"]) is not int:
            raise _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "Business-table metadata is unavailable.")
        return self._checked_hash(self._query(
            f"SELECT {self._table_hash(table)} AS sha256 FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;"
        ))

    def journal(self) -> None:
        path = self.deployment.directory / "fixture-recovery.json"
        payload = {
            "state": self.state, "prefix": self.prefix, "label_sha256": self.label_hash,
            "run_id": self.deployment.run_id,
            "business_journal_format": self.business_journal_format,
            "writes_attempted": self.writes_attempted,
            "write_operations": self.write_operations,
            "original_label_sha256": self.original_label_hash, "original_tables": self.original_tables,
            "table_baselines": self.table_hashes,
            "tables": [
                {**asdict(table), "response_ids": sorted(self.identities[table.business_object])}
                for table in self.tables
            ],
        }
        _atomic_json(path, payload)

    def initialize(self) -> None:
        tables = []
        dependencies: dict[str, set[str]] = {}
        for table in self.tables:
            result = self._query(f"""
SELECT JSON_QUERY(COALESCE((SELECT c.name FROM sys.columns c JOIN sys.types t ON c.system_type_id=t.user_type_id
 WHERE c.object_id=OBJECT_ID({_literal(table.qualified)}) AND t.name IN ('varchar','nvarchar','char','nchar')
 ORDER BY c.column_id FOR JSON PATH),N'[]')) AS markers,
 JSON_QUERY(COALESCE((SELECT c.name,t.name AS type_name FROM sys.indexes i
 JOIN sys.index_columns ic ON ic.object_id=i.object_id AND ic.index_id=i.index_id
 JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
 JOIN sys.types t ON c.system_type_id=t.user_type_id
 WHERE i.object_id=OBJECT_ID({_literal(table.qualified)}) AND i.is_primary_key=1
 ORDER BY ic.key_ordinal FOR JSON PATH),N'[]')) AS primary_key,
 JSON_QUERY(COALESCE((SELECT OBJECT_SCHEMA_NAME(referenced_object_id) AS schema_name,
 OBJECT_NAME(referenced_object_id) AS table_name FROM sys.foreign_keys
 WHERE parent_object_id=OBJECT_ID({_literal(table.qualified)}) FOR JSON PATH),N'[]')) AS parents
FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;
""")
            primary_key = result.get("primary_key")
            if (not isinstance(primary_key, list) or len(primary_key) != 1 or not isinstance(primary_key[0], dict) or
                    primary_key[0].get("name") != table.key or
                    primary_key[0].get("type_name") not in _KEY_TYPES):
                raise _ProbeFailure("RUNTIME_FIXTURE_BINDING", "A business table requires a single integer or GUID primary key.")
            markers, parents = result.get("markers"), result.get("parents")
            if not isinstance(markers, list) or not isinstance(parents, list):
                raise _ProbeFailure("RUNTIME_FIXTURE_BINDING", "Fixture column or dependency metadata is unavailable.")
            bound = replace(table, marker_columns=tuple(row["name"] for row in markers),
                            key_type=primary_key[0]["type_name"])
            tables.append(bound)
            dependencies[bound.qualified] = {
                _identifier(row["schema_name"]) + "." + _identifier(row["table_name"]) for row in parents
            } - {bound.qualified}
            fingerprint = self._snapshot_table(bound)
            if fingerprint is None:
                raise _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "A deployed business table is missing.")
            self.table_hashes[bound.qualified] = fingerprint
        ordered = []
        while tables:
            parents = set().union(*(dependencies[table.qualified] for table in tables))
            leaves = [table for table in tables if table.qualified not in parents]
            if not leaves:
                raise _ProbeFailure("RUNTIME_FIXTURE_BINDING", "Cyclic business-table dependencies require an explicit reversible SQL strategy.")
            ordered.extend(leaves)
            tables = [table for table in tables if table not in leaves]
        self.tables = tuple(ordered)
        self.label_hash = self._fingerprint_labels()
        self.state = "tracking"
        self.journal()
        self.token = _active_recovery.set(self)
        observe_runtime_page(self.deployment.adapter)

    def deactivate(self) -> None:
        if self.token is not None:
            _active_recovery.reset(self.token)
            self.token = None

    def _observe_event(self, operation: str, callback, value) -> None:
        try:
            with self.deployment._operation(operation, phase="runtime"):
                callback(value)
        except Exception:
            raise RuntimeError("Native runtime observation failed; inspect saved deployment diagnostics.") from None

    def observe_request(self, request: Request) -> None:
        operation = urlsplit(request.url).path.rstrip("/").rsplit("/", 1)[-1]
        if (request.method not in {"POST", "PUT", "PATCH", "DELETE"}
                or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,100}", operation)
                or operation.lower().startswith("get")):
            return
        if request in self._write_requests:
            return
        error = None
        try:
            business_object = _request_business_object(request.post_data_json, operation)
        except Exception as caught:
            error = caught
            business_object = None
        if not isinstance(business_object, str) or business_object not in self.identities:
            if operation.lower() not in {"createformdata", "savedata"}:
                return
            business_object = None
        entry = {"id": len(self.write_operations) + 1, "operation": operation,
                 "business_object": business_object,
                 "state": "send_started" if business_object is not None else "uncertain", "response_ids": []}
        self.write_operations.append(entry)
        self._write_requests[request] = entry
        self.writes_attempted = True
        if business_object is None:
            self.deployment.recovery_required = True
        self.journal()
        if business_object is None:
            self.deployment.journal()
            if error is not None:
                raise error
            raise _ProbeFailure("RUNTIME_FIXTURE_BINDING", "A native write has no registered business-object binding.")

    def observe_request_failed(self, request: Request) -> None:
        entry = self._write_requests.get(request)
        if entry is not None and entry["state"] != "resolved":
            entry["state"] = "uncertain"
            self.journal()

    def observe_response(self, response: Response) -> None:
        self.observe_request(response.request)
        entry = self._write_requests.get(response.request)
        if entry is None:
            return
        entry["http_status"] = response.status
        try:
            identities = self.capture(response, entry["business_object"])
            entry["response_ids"] = sorted(identities)
            entry["state"] = "acknowledged" if identities else "uncertain"
            if not identities and 200 <= response.status < 300 and entry["operation"].lower() == "savedata":
                payload = response.request.post_data_json
                if isinstance(payload, dict) and "requestJson" in payload:
                    payload = _decode_envelope(payload["requestJson"])
                actions = payload.get("Actions") if isinstance(payload, dict) else None
                if isinstance(actions, list) and len(actions) == 1:
                    table = next(table for table in self.tables
                                 if entry["business_object"] in (table.business_object, *table.aliases))
                    identity = _identity(actions[0]["BusinessObject"].get("BusinessObjectID"), table.key_type)
                    if identity in self.identities[entry["business_object"]]:
                        entry["state"] = "acknowledged"
        except BaseException:
            entry["state"] = "uncertain"
            raise
        finally:
            self.journal()

    def capture(self, response: Response, business_object: str) -> set[int | str]:
        table = next((table for table in self.tables if business_object in (table.business_object, *table.aliases)), None)
        if table is None:
            raise ValueError("Unregistered business object.")
        identities = response_identity(response, business_object, table.key, table.key_type)
        if identities - self.identities[business_object]:
            self.identities[business_object].update(identities)
            self.journal()
        return identities

    def _business_journal(self) -> dict | None:
        path = self.deployment.directory / "business-journal.json"
        if not path.is_file():
            self.business_journal_format = "absent"
            return None
        if path.stat().st_size > 16 * 1024 * 1024:
            raise _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "Business journal exceeds the size bound.")
        payload = json.loads(path.read_bytes())
        if not isinstance(payload, dict):
            raise _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "Business journal is invalid.")
        if "prefix" not in payload:
            self.business_journal_format = "external"
            return None
        prefix = payload["prefix"]
        if not isinstance(prefix, str) or not re.fullmatch(r"s4_[0-9a-f]{32}_", prefix):
            raise _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "Business journal has an invalid run marker.")
        if self.deployment.session_manifest is not None and prefix != self.prefix:
            raise _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "Business journal belongs to another recovery run.")
        if not isinstance(payload.get("pending"), bool):
            raise _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "Business journal is invalid.")
        self.business_journal_format = "shared"
        return payload

    def cleanup(self) -> None:
        legacy = self._business_journal()
        if legacy is not None:
            self.prefix = legacy["prefix"]
        if self.label_hash is None:
            raise _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "Fixture recovery baseline was not established.")
        statements = [
            "SET NOCOUNT ON; SET XACT_ABORT ON; BEGIN TRANSACTION; DECLARE @Count BIGINT;",
            "IF COALESCE(HAS_PERMS_BY_NAME(DB_NAME(),'DATABASE','VIEW DEFINITION'),0)<>1 "
            "THROW 51000,'Fixture metadata is not visible',1;",
        ]
        objects = ",".join(f"OBJECT_ID({_literal(table.qualified)})" for table in self.tables)
        statements.append(
            "IF EXISTS(SELECT 1 FROM sys.triggers WHERE is_disabled=0 AND "
            f"(parent_class=0 OR parent_id=OBJECT_ID('dbo.FSYS_LabelLookup') OR parent_id IN ({objects}))) "
            "THROW 51000,'Fixture triggers changed',1;"
        )
        statements.append(
            f"IF EXISTS(SELECT 1 FROM sys.foreign_keys WHERE referenced_object_id IN ({objects}) "
            f"AND parent_object_id NOT IN ({objects})) THROW 51000,'External fixture reference',1;"
        )
        deletes = []
        for table in self.tables:
            statements.append(f"SELECT @Count=COUNT_BIG(*) FROM {table.qualified} WITH(TABLOCKX,HOLDLOCK);")
        statements.append(
            "SELECT @Count=COUNT_BIG(*) FROM dbo.FSYS_LabelLookup WITH(UPDLOCK,HOLDLOCK); "
            f"IF {self._label_hash}<>{_literal(self.label_hash)} THROW 51000,'Installed fixture labels changed',1;"
        )
        for table in self.tables:
            captured = self.identities[table.business_object]
            if len(captured) > 10000:
                raise _ProbeFailure("RUNTIME_FIXTURE_BOUND", "Fixture identity evidence exceeds the reviewed bound.")
            identities = sorted(_identity_sql(value, table.key_type) for value in captured)
            known = f"{_identifier(table.key)} IN ({','.join(identities)})" if identities else "1=0"
            markers = " OR ".join(
                f"CONVERT(varbinary(max),LEFT(COALESCE(CONVERT(nvarchar(max),{_identifier(column)}),N''),{len(self.prefix)}))"
                f"=CONVERT(varbinary(max),{_literal(self.prefix)})"
                for column in table.marker_columns
            ) or "1=0"
            baseline_hash = self.table_hashes[table.qualified]
            statements.append(
                f"IF {self._table_hash(table, f'NOT ({known} OR {markers})')}<>{_literal(baseline_hash)} "
                "THROW 51000,'Unowned or changed baseline row; preserve recovery lock',1;"
            )
            deletes.append(f"DELETE FROM {table.qualified} WHERE {known} OR {markers};")
        statements.extend(deletes)
        for table in self.tables:
            statements.append(f"IF {self._table_hash(table)}<>{_literal(self.table_hashes[table.qualified])} "
                              "THROW 51000,'Fixture baseline verification failed',1;")
        statements.append("COMMIT; SELECT 0 AS remaining FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;")
        self.state = "cleanup_pending"
        self.journal()
        self.deployment.sql_uncertain = True
        self.deployment.journal()
        result = self._query("\n".join(statements))
        if result != {"remaining": 0} or type(result.get("remaining")) is not int:
            raise _ProbeFailure("RUNTIME_FIXTURE_CLEANUP", "Fixture cleanup completion was not confirmed.")
        self.confirm_cleaned()

    def verify_original(self) -> None:
        if self.original_label_hash is not None and self._fingerprint_labels() != self.original_label_hash:
            raise _ProbeFailure("RUNTIME_RESTORE", "Original label baseline differs after SQL restoration.")
        for table in self.tables:
            if self._snapshot_table(table) != self.original_tables.get(table.qualified):
                raise _ProbeFailure("RUNTIME_RESTORE", "Original business-table baseline differs after SQL restoration.")

    def verify_installed(self) -> None:
        if self._fingerprint_labels() != self.label_hash:
            raise _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "Installed labels changed during cleanup.")
        for table in self.tables:
            if self._snapshot_table(table) != self.table_hashes[table.qualified]:
                raise _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "Fixture baseline could not be independently verified.")

    def confirm_cleaned(self) -> None:
        path = self.deployment.directory / "business-journal.json"
        legacy = self._business_journal()
        if legacy is not None:
            if legacy["prefix"] != self.prefix:
                raise _ProbeFailure("RUNTIME_FIXTURE_BASELINE", "Business journal run marker changed during recovery.")
            legacy["pending"] = False
            if "entity" in legacy:
                legacy["entity"] = None
            _atomic_json(path, legacy)
        self.state = "cleaned"
        for entry in self.write_operations:
            entry["state"] = "resolved"
        self.journal()
        self.deployment.sql_uncertain = False
        self.deployment.journal()
        self.cleaned = True


def runtime_fixture_prefix() -> str | None:
    recovery = _active_recovery.get()
    return recovery.prefix if recovery is not None else None


def observe_runtime_page(adapter: ReadOnlyRuntimeAdapter) -> None:
    recovery = _active_recovery.get()
    if recovery is None or adapter.page is None:
        return
    expected = recovery.deployment.adapter.environment.config.target.model_dump_json()
    if adapter.environment.config.target.model_dump_json() != expected:
        return
    if not any(writer is adapter for writer in recovery.writers):
        recovery.writers.append(adapter)
    if id(adapter.page) not in recovery.observed_pages:
        adapter.page.on("request", partial(recovery._observe_event, "observe_native_request", recovery.observe_request))
        adapter.page.on("requestfailed", partial(recovery._observe_event, "observe_native_request_failed", recovery.observe_request_failed))
        adapter.page.on("response", partial(recovery._observe_event, "observe_native_response", recovery.observe_response))
        recovery.observed_pages.add(id(adapter.page))
