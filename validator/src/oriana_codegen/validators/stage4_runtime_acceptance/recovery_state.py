"""Frozen recovery baselines and approved durable session loading."""

from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from typing import TYPE_CHECKING

from oriana_codegen.validators.inventory import PackageInventory
from oriana_codegen.validators.stage4_runtime_acceptance.connection import _ProbeFailure, _query_sql_json
from oriana_codegen.validators.stage4_runtime_acceptance.evidence import (
    replace_file as _replace_local_file, write_json as _atomic_json,
)
from oriana_codegen.validators.stage4_runtime_acceptance.recovery_fixtures import (
    FixtureRecovery, FixtureTable, _identity_sql,
)

if TYPE_CHECKING:
    from oriana_codegen.validators.stage4_runtime_acceptance.deployment import RuntimeDeployment


class RecoveryBaselines:
    CATALOG_QUERIES = (
        "SELECT s.name AS schema_name,o.name,o.type,COALESCE(m.definition,OBJECT_DEFINITION(o.object_id)) AS definition,"
        "tr.is_disabled AS trigger_disabled,cc.is_disabled AS check_disabled,cc.is_not_trusted AS check_untrusted "
        "FROM sys.objects o JOIN sys.schemas s ON s.schema_id=o.schema_id "
        "LEFT JOIN sys.sql_modules m ON m.object_id=o.object_id LEFT JOIN sys.triggers tr ON tr.object_id=o.object_id "
        "LEFT JOIN sys.check_constraints cc ON cc.object_id=o.object_id "
        "WHERE o.is_ms_shipped=0 ORDER BY s.name,o.name FOR JSON PATH,INCLUDE_NULL_VALUES",
        "SELECT s.name AS schema_name,t.name AS table_name,c.name AS column_name,TYPE_NAME(c.user_type_id) AS type_name,c.max_length,"
        "c.precision,c.scale,c.is_nullable,c.is_identity,c.collation_name,OBJECT_DEFINITION(c.default_object_id) AS defaults "
        "FROM sys.tables t JOIN sys.schemas s ON s.schema_id=t.schema_id JOIN sys.columns c ON c.object_id=t.object_id "
        "WHERE t.is_ms_shipped=0 ORDER BY s.name,t.name,c.column_id FOR JSON PATH,INCLUDE_NULL_VALUES",
        "SELECT s.name AS schema_name,t.name AS table_name,i.name,i.type,i.is_unique,i.is_primary_key,i.is_disabled,"
        "i.filter_definition,c.name AS column_name,ic.key_ordinal,ic.is_descending_key,ic.is_included_column "
        "FROM sys.tables t JOIN sys.schemas s ON s.schema_id=t.schema_id JOIN sys.indexes i ON i.object_id=t.object_id "
        "LEFT JOIN sys.index_columns ic ON ic.object_id=i.object_id AND ic.index_id=i.index_id "
        "LEFT JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id "
        "WHERE t.is_ms_shipped=0 ORDER BY s.name,t.name,i.name,ic.index_column_id FOR JSON PATH,INCLUDE_NULL_VALUES",
        "SELECT OBJECT_SCHEMA_NAME(f.parent_object_id) AS source_schema,OBJECT_NAME(f.parent_object_id) AS source_table,"
        "f.name,COL_NAME(fc.parent_object_id,fc.parent_column_id) AS source_column,"
        "OBJECT_SCHEMA_NAME(f.referenced_object_id) AS target_schema,OBJECT_NAME(f.referenced_object_id) AS target_table,"
        "COL_NAME(fc.referenced_object_id,fc.referenced_column_id) AS target_column,f.is_disabled,f.is_not_trusted,"
        "f.delete_referential_action,f.update_referential_action FROM sys.foreign_keys f "
        "JOIN sys.foreign_key_columns fc ON fc.constraint_object_id=f.object_id "
        "ORDER BY source_schema,source_table,f.name,fc.constraint_column_id FOR JSON PATH,INCLUDE_NULL_VALUES",
        "SELECT p.class_desc,OBJECT_SCHEMA_NAME(p.major_id) AS schema_name,OBJECT_NAME(p.major_id) AS object_name,"
        "COL_NAME(p.major_id,p.minor_id) AS column_name,USER_NAME(p.grantee_principal_id) AS grantee,"
        "USER_NAME(p.grantor_principal_id) AS grantor,p.permission_name,p.state_desc FROM sys.database_permissions p "
        "ORDER BY p.class,p.major_id,p.minor_id,p.grantee_principal_id,p.permission_name FOR JSON PATH,INCLUDE_NULL_VALUES",
        "SELECT * FROM dbo.FSYS_LabelLookup ORDER BY TableName,FieldName,Lang,LookupID,Department "
        "FOR JSON PATH,INCLUDE_NULL_VALUES",
    )

    def __init__(self, deployment: RuntimeDeployment):
        self.deployment = deployment
        self.entries: list[dict[str, str]] = []

    def _query(self, statement: str) -> dict:
        return _query_sql_json(self.deployment.adapter, statement)

    @staticmethod
    def _digest(payload: dict) -> str:
        if not isinstance(payload, dict) or not payload:
            raise _ProbeFailure("RUNTIME_RESTORE_BASELINE", "A recovery baseline must return a nonempty JSON object.")
        return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"),
                                         allow_nan=False).encode("utf-8")).hexdigest()

    def capture(self, statement: str, *, phase: str = "original") -> None:
        if not isinstance(statement, str) or not statement.strip() or len(statement) > 16384:
            raise _ProbeFailure("RUNTIME_RESTORE_BASELINE", "Invalid recovery baseline query.")
        digest = self._digest(self._query(statement))
        self.entries.append({"statement": statement, "sha256": digest, "phase": phase})
        self.save()

    @classmethod
    def _catalog_statements(cls) -> tuple[str, ...]:
        return tuple("SELECT CONVERT(varchar(64),HASHBYTES('SHA2_256',CONVERT(varbinary(max),COALESCE((" +
                     query + "),N'[]'))),2) AS sha256 FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;"
                     for query in cls.CATALOG_QUERIES)

    def _catalog_payloads(self, statements: tuple[str, ...]) -> list[dict]:
        columns = ", ".join(f"JSON_QUERY(({statement.removesuffix(';')})) AS [baseline_{index}]"
                            for index, statement in enumerate(statements))
        result = self._query(
            "IF COALESCE(HAS_PERMS_BY_NAME(DB_NAME(),'DATABASE','VIEW DEFINITION'),0)=1 "
            f"BEGIN SELECT 1 AS visible, {columns} FOR JSON PATH,WITHOUT_ARRAY_WRAPPER; END "
            "ELSE SELECT 0 AS visible FOR JSON PATH,WITHOUT_ARRAY_WRAPPER;"
        )
        if not isinstance(result, dict) or type(result.get("visible")) is not int or result["visible"] != 1:
            raise _ProbeFailure("RUNTIME_RESTORE_BASELINE", "Complete SQL metadata visibility is required.")
        if set(result) != {"visible", *(f"baseline_{index}" for index in range(len(statements)))}:
            raise _ProbeFailure("RUNTIME_RESTORE_BASELINE", "A complete catalog fingerprint is required.")
        payloads = [result[f"baseline_{index}"] for index in range(len(statements))]
        for payload in payloads:
            if (not isinstance(payload, dict) or set(payload) != {"sha256"}
                    or not isinstance(payload["sha256"], str) or not re.fullmatch(r"[0-9A-Fa-f]{64}", payload["sha256"])):
                raise _ProbeFailure("RUNTIME_RESTORE_BASELINE", "A complete catalog fingerprint is required.")
        return payloads

    def capture_catalog(self, *, phase: str = "original") -> None:
        statements = self._catalog_statements()
        payloads = self._catalog_payloads(statements)
        entries = [{"statement": statement, "sha256": self._digest(payload), "phase": phase}
                   for statement, payload in zip(statements, payloads, strict=True)]
        if phase == "restoring":
            self.entries = [entry for entry in self.entries if entry.get("phase") != phase]
        self.entries.extend(entries)
        self.save()

    def verify(self, phase: str = "original") -> None:
        entries = [entry for entry in self.entries if entry.get("phase", "original") == phase]
        catalog = set(self._catalog_statements())
        statements = tuple(dict.fromkeys(entry["statement"] for entry in entries if entry["statement"] in catalog))
        payloads = {}
        for entry in entries:
            if entry["statement"] in catalog:
                if not payloads:
                    payloads = dict(zip(statements, self._catalog_payloads(statements), strict=True))
                payload = payloads[entry["statement"]]
            else:
                payload = self._query(entry["statement"])
            if self._digest(payload) != entry["sha256"]:
                raise _ProbeFailure("RUNTIME_RESTORE_BASELINE", "A recorded recovery baseline differs after restoration.")

    def save(self) -> None:
        _atomic_json(self.deployment.directory / "recovery-baselines.json", self.entries)


def deployment_journal_path(directory: Path) -> Path:
    recovery = directory / "restoration-journal.json"
    return recovery if recovery.exists() else directory / "deployment-journal.json"


def recovery_evidence_sha256(directory: Path) -> str:
    digest = hashlib.sha256()
    paths = [directory / "deployment-inputs.json", deployment_journal_path(directory),
             directory / "recovery-baselines.json", directory / "fixture-recovery.json"]
    for path in paths:
        if path.is_file():
            if path.stat().st_size > 16 * 1024 * 1024:
                raise _ProbeFailure("RUNTIME_RECOVERY_INPUT", "Recovery evidence exceeds its size bound.")
            content = path.read_bytes()
            digest.update(path.name.encode("utf-8") + b"\0" + str(len(content)).encode("ascii") + b"\0" + content)
    return digest.hexdigest()


def load_recovery_session(deployment_type, adapter, inventory: PackageInventory, directory: Path,
                          approved_run_id: str, approved_evidence_sha256: str) -> RuntimeDeployment:
    directory = directory.resolve()

    def reject(message: str) -> None:
        raise _ProbeFailure("RUNTIME_RECOVERY_INPUT", message)

    if (not re.fullmatch(r"[0-9a-f]{32}", approved_run_id)
            or not re.fullmatch(r"[0-9a-f]{64}", approved_evidence_sha256)
            or recovery_evidence_sha256(directory) != approved_evidence_sha256):
        reject("Exact run and recovery evidence approval is required.")
    try:
        manifest_path = directory / "deployment-inputs.json"
        manifest = json.loads(manifest_path.read_bytes())
        record = json.loads(deployment_journal_path(directory).read_bytes())
        target_hash = hashlib.sha256(adapter.environment.config.target.model_dump_json().encode()).hexdigest()
        manifest_hash = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
        if (manifest["format_version"] != "1" or manifest["run_id"] != approved_run_id
                or record["run_id"] != approved_run_id or manifest["package_hash"] != inventory.package_hash
                or manifest["target_sha256"] != target_hash or record["manifest_sha256"] != manifest_hash
                or not inventory.matches_current() or type(manifest["deploy"]) is not bool):
            reject("Recovery package, target or frozen manifest differs from approval.")
        pairs = []
        for index, entry in enumerate(manifest["sql"]):
            pair = []
            for kind in ("forward", "rollback"):
                if entry[kind] != f"sql-{kind}-{index}.sql":
                    reject("Invalid frozen SQL path.")
                content = (directory / entry[kind]).read_bytes()
                if hashlib.sha256(content).hexdigest() != entry[kind + "_sha256"]:
                    reject("Frozen SQL bytes changed.")
                pair.append(content)
            pairs.append(tuple(pair))
        deployment = deployment_type(adapter, inventory, directory, pairs, deploy=manifest["deploy"])
        if record["lock"] != deployment.lock or record["target"] != adapter.environment.config.target.target_id:
            reject("Recovery lock target differs.")
        for field in ("locked", "sql_uncertain", "recovery_required"):
            if type(record[field]) is not bool:
                reject("Invalid recovery state.")
        attempts, restored = record["sql_attempts"], record["sql_restored"]
        if (type(attempts) is not int or not 0 <= attempts <= len(pairs) or not isinstance(restored, list)
                or any(type(index) is not int or not 0 <= index < attempts for index in restored)
                or len(set(restored)) != len(restored)):
            reject("Invalid SQL completion evidence.")
        if len(record["files"]) != len(manifest["files"]):
            reject("Incomplete XML recovery manifest.")
        expected = {f"{deployment.root}/{item.platform_folder}/{item.path.name}" for item in inventory.xml_artifacts}
        destinations = set()
        for index, (entry, frozen) in enumerate(zip(record["files"], manifest["files"], strict=True)):
            if ({key: entry[key] for key in ("remote", "backup", "original_sha256")} != frozen
                    or entry["remote"] not in expected or entry["remote"] in destinations
                    or entry["backup"] not in (None, f"xml-backup-{index}.bin")
                    or type(entry["restored"]) is not bool):
                reject("Invalid XML recovery binding.")
            destinations.add(entry["remote"])
            if entry["backup"] is not None:
                if hashlib.sha256((directory / entry["backup"]).read_bytes()).hexdigest() != entry["original_sha256"]:
                    reject("XML backup changed.")
        if attempts and destinations != expected:
            reject("Mutation has no complete XML backup manifest.")
        baseline_path = directory / "recovery-baselines.json"
        if manifest["baselines_sha256"] is not None:
            if hashlib.sha256(baseline_path.read_bytes()).hexdigest() != manifest["baselines_sha256"]:
                reject("Recovery baseline queries changed.")
            baselines = json.loads(baseline_path.read_bytes())
            if not isinstance(baselines, list) or any(
                not isinstance(entry, dict) or not isinstance(entry.get("statement"), str)
                or not 0 < len(entry["statement"]) <= 16384
                or not re.fullmatch(r"[0-9a-f]{64}", entry.get("sha256", ""))
                or entry.get("phase") not in {"original", "installed", "restoring"} for entry in baselines
            ):
                reject("Invalid recovery baseline evidence.")
            deployment.baselines.entries = baselines
        elif attempts:
            reject("Mutation has no frozen baseline evidence.")
        fixture_path = directory / "fixture-recovery.json"
        if fixture_path.is_file():
            fixture = json.loads(fixture_path.read_bytes())
            if fixture["run_id"] != approved_run_id:
                reject("Fixture evidence belongs to another run.")
            tables = tuple(FixtureTable(
                table=item["table"], schema=item["schema"], key=item["key"], key_type=item["key_type"],
                business_object=item["business_object"], aliases=tuple(item["aliases"]),
                marker_columns=tuple(item["marker_columns"]),
            ) for item in fixture["tables"])
            recovery = FixtureRecovery(deployment, tables, fixture["prefix"])
            if fixture["state"] not in {"prepared", "tracking", "cleanup_pending", "cleaned"}:
                reject("Invalid fixture recovery state.")
            recovery.state = fixture["state"]
            recovery.cleaned = recovery.state == "cleaned"
            recovery.label_hash = fixture["label_sha256"]
            recovery.original_label_hash = fixture["original_label_sha256"]
            recovery.original_tables = fixture["original_tables"]
            recovery.table_hashes = fixture["table_baselines"]
            recovery.writes_attempted = fixture["writes_attempted"]
            recovery.write_operations = fixture["write_operations"]
            for table, item in zip(tables, fixture["tables"], strict=True):
                for value in item["response_ids"]:
                    _identity_sql(value, table.key_type)
                    recovery.identities[table.business_object].add(value)
            deployment.business_recovery = recovery
        deployment.run_id = approved_run_id
        deployment.session_manifest = manifest
        deployment.manifest_sha256 = manifest_hash
        deployment.owner_content = json.dumps({"run_id": approved_run_id, "package_hash": inventory.package_hash,
                                              "target_sha256": target_hash, "manifest_sha256": manifest_hash},
                                             sort_keys=True).encode("utf-8")
        deployment.locked = record["locked"]
        deployment.files = record["files"]
        deployment.sql_attempts = attempts
        deployment.sql_restored = restored
        deployment.sql_uncertain = record["sql_uncertain"]
        deployment.recovery_required = record["recovery_required"]
        deployment.recovery_reason = record.get("recovery_reason")
        if deployment.recovery_reason not in {None, "restore_failure", "baseline_mismatch"}:
            reject("Invalid recovery blocking reason.")
        deployment.release_pending = record.get("release_pending", False)
        if type(deployment.release_pending) is not bool:
            reject("Invalid recovery release state.")
        deployment.scripts = record["scripts"]
        allowed = {deployment.lock + f"/apply-{index}.sql" for index in range(len(pairs))}
        if not isinstance(deployment.scripts, list) or any(path not in allowed for path in deployment.scripts):
            reject("Invalid remote SQL evidence path.")
    except (KeyError, TypeError, ValueError, OSError):
        reject("Recovery evidence is incomplete or invalid; preserve the existing target lock.")
    if adapter.ssh is None:
        adapter.connect_ssh()
    deployment.sftp = adapter.ssh.open_sftp()
    try:
        if deployment.locked:
            deployment.verify_owner()
        for path in deployment.scripts:
            content = deployment._read(path)
            index = int(path.rsplit("apply-", 1)[1].removesuffix(".sql"))
            if content is not None and content != deployment.sql[index][0]:
                reject("Remote SQL bytes changed; preserve the existing target lock.")
        if not deployment.locked:
            if (deployment.sql_uncertain or deployment.recovery_required or len(restored) != attempts
                    or any(not entry["restored"] for entry in deployment.files)):
                reject("An unlocked recovery journal has incomplete restoration evidence.")
            try:
                deployment.sftp.lstat(deployment.lock)
            except FileNotFoundError:
                pass
            else:
                reject("A new target lock exists; completed recovery cannot adopt or remove it.")
            deployment.verify_baselines()
            if deployment.business_recovery is not None:
                deployment.business_recovery.verify_original()
            for entry in deployment.files:
                content = deployment._read(str(entry["remote"]))
                digest = hashlib.sha256(content).hexdigest() if content is not None else None
                if digest != entry["original_sha256"]:
                    reject("Completed recovery XML baseline changed.")
    except BaseException:
        deployment.sftp.close()
        raise
    return deployment


def recovery_main(argv: list[str] | None = None) -> int:
    import argparse
    from oriana_codegen.validators.stage4_runtime_acceptance.recovery import finalize_runtime
    from oriana_codegen.validators.stage4_runtime_acceptance.connection import (
        ReadOnlyRuntimeAdapter, prepare_readonly_connection,
    )
    from oriana_codegen.validators.stage4_runtime_acceptance.deployment import RuntimeDeployment
    from oriana_codegen.validators.inventory import build_inventory

    parser = argparse.ArgumentParser(description="Restore an approved, owned shared runtime session")
    for name in ("package", "config", "evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("target", "target-sha256", "package-sha256", "run-id", "evidence-sha256"):
        parser.add_argument("--approved-" + name, required=True)
    parser.add_argument("--allow-recovery", action="store_true")
    args = parser.parse_args(argv)
    package, evidence, directory = args.package.resolve(), args.evidence.resolve(), args.output.resolve()
    if (not args.allow_recovery or not package.is_dir() or not evidence.is_dir() or directory.exists()
            or directory == package or package in directory.parents
            or directory == evidence or evidence in directory.parents):
        parser.error("Recovery requires explicit approval and a new output directory outside package and evidence.")
    inventory = build_inventory(package)
    environment, hosts, findings = prepare_readonly_connection(args.config)
    if environment is None or hosts is None or findings:
        parser.error("Runtime configuration is invalid; credential details withheld.")
    target = environment.config.target
    target_hash = hashlib.sha256(target.model_dump_json().encode()).hexdigest()
    if (inventory.package_hash != args.approved_package_sha256 or not inventory.xml_artifacts
            or target.target_id != args.approved_target or target_hash != args.approved_target_sha256
            or recovery_evidence_sha256(evidence) != args.approved_evidence_sha256):
        parser.error("Exact package, target and recovery evidence approval is required.")
    directory.mkdir(parents=True, exist_ok=False)
    adapter = ReadOnlyRuntimeAdapter(environment, hosts)
    deployment = None
    result = {"status": "ERROR", "phase": "recovery", "restore": "MANUAL_REQUIRED", "cases": [], "checks": {},
              "package_hash": inventory.package_hash, "target_sha256": target_hash, "full_acceptance": False,
              "approved_run_id": args.approved_run_id, "approved_evidence_sha256": args.approved_evidence_sha256}
    try:
        deployment = RuntimeDeployment.resume(adapter, inventory, evidence, approved_run_id=args.approved_run_id,
                                              approved_evidence_sha256=args.approved_evidence_sha256)
        result["status"] = "PASS"
    except Exception as error:
        result.update(exception_type=type(error).__name__, message="Recovery inputs or ownership could not be verified.")
    finally:
        try:
            finalize_runtime(adapter, deployment, inventory, result, directory)
        finally:
            _atomic_json(directory / "recovery-report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "restore", "full_acceptance")}))
    return 0 if result["status"] == "PASS" and result["restore"] == "PASS" else 1


def write_deployment_journal(deployment: RuntimeDeployment) -> None:
    path = deployment_journal_path(deployment.directory)
    payload = {
        "target": deployment.adapter.environment.config.target.target_id,
        "lock": deployment.lock, "locked": deployment.locked, "files": deployment.files,
        "sql_attempts": deployment.sql_attempts, "sql_restored": deployment.sql_restored,
        "sql_restore_order": [index for index in reversed(range(deployment.sql_attempts))
                              if index not in deployment.sql_restored],
        "scripts": deployment.scripts, "sql_uncertain": deployment.sql_uncertain,
        "recovery_required": deployment.recovery_required,
        "recovery_reason": deployment.recovery_reason,
    }
    if deployment.session_manifest is not None:
        payload.update(run_id=deployment.run_id, manifest_sha256=deployment.manifest_sha256,
                       release_pending=deployment.release_pending)
    paths = [path]
    if deployment._phase == "restore" and path.name != "restoration-journal.json":
        paths.append(deployment.directory / "restoration-journal.json")
    for path in paths:
        try:
            temporary = path.with_suffix(".tmp")
            with deployment._operation("write_local_journal", path=temporary):
                with temporary.open("w", encoding="utf-8") as handle:
                    json.dump(payload, handle, indent=2)
                    handle.flush()
                    os.fsync(handle.fileno())
            with deployment._operation("replace_local_journal", path=path):
                _replace_local_file(temporary, path)
            return
        except OSError:
            if path == paths[-1]:
                raise
