"""Reversible, explicitly approved deployment into an isolated acceptance target."""

from __future__ import annotations

import hashlib
import json
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path, PureWindowsPath
from typing import TYPE_CHECKING
from uuid import uuid4

if TYPE_CHECKING:
    from paramiko import SFTPClient

from oriana_codegen.validators.inventory import PackageInventory
from oriana_codegen.validators.stage4_runtime_acceptance.evidence import write_json
from oriana_codegen.validators.stage4_runtime_acceptance.connection import (
    ReadOnlyRuntimeAdapter, _ProbeFailure, _ps_literal, _sqlcmd_auth,
)
from oriana_codegen.validators.stage4_runtime_acceptance.diagnostics import (
    DeploymentDiagnostic, Phase,
)
from oriana_codegen.validators.stage4_runtime_acceptance.recovery import (
    FixtureRecovery, RecoveryBaselines, deployment_journal_path as deployment_journal_path, reconcile_business_writes, restore_deployment,
    restore_xml, write_deployment_journal,
)
from oriana_codegen.validators.stage4_runtime_acceptance.application_errors import (
    begin_application_reporting, end_application_reporting,
)


class RuntimeDeployment:
    """Keep the target locked until XML and approved SQL changes are restored."""

    def __init__(
        self, adapter: ReadOnlyRuntimeAdapter, inventory: PackageInventory,
        directory: Path, sql: list[tuple[bytes, bytes]], *, deploy: bool,
    ):
        self.adapter = adapter
        self.inventory = inventory
        self.directory = directory
        self.sql = sql
        self.deploy_enabled = deploy
        self.root = PureWindowsPath(adapter.environment.config.target.xml_root).as_posix()
        self.lock = self.root + "/.oriana-codegen-lock"
        self.sftp: SFTPClient | None = None
        self.locked = False
        self.files: list[dict[str, str | bool | None]] = []
        self.sql_attempts = 0
        self.sql_restored: list[int] = []
        self.scripts: list[str] = []
        self.sql_uncertain = False
        self.recovery_required = False
        self.recovery_reason: str | None = None
        self.restore_attempts = 0
        self.diagnostics: list[DeploymentDiagnostic] = []
        self._phase: Phase = "runtime"
        self._sql_index: int | None = None
        self._last_error: tuple[Exception, Phase, int] | None = None
        self.business_recovery: FixtureRecovery | None = None
        self.baselines = RecoveryBaselines(self)
        self.run_id = uuid4().hex
        self.session_manifest: dict | None = None
        self.manifest_sha256: str | None = None
        self.owner_content: bytes | None = None
        self.release_pending = False
        self._application_reporting_token = None

    def capture_baseline(self, statement: str) -> None:
        self.baselines.capture(statement)

    def capture_fixture_baseline(self, statement: str) -> None:
        self.baselines.capture(statement, phase="installed")
        self._save_manifest()
        self.journal()

    def verify_baselines(self) -> None:
        self.baselines.verify()

    def _save_manifest(self) -> None:
        if self.locked:
            self.verify_owner()
        if self.session_manifest is None:
            raise _ProbeFailure("RUNTIME_RECOVERY_INPUT", "A managed recovery manifest is required.")
        self.session_manifest["files"] = [{key: entry[key] for key in ("remote", "backup", "original_sha256")}
                                          for entry in self.files]
        baseline_path = self.directory / "recovery-baselines.json"
        self.session_manifest["baselines_sha256"] = (
            hashlib.sha256(baseline_path.read_bytes()).hexdigest() if baseline_path.is_file() else None
        )
        path = self.directory / "deployment-inputs.json"
        write_json(path, self.session_manifest)
        self.manifest_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
        self.owner_content = json.dumps({
            "run_id": self.run_id, "package_hash": self.inventory.package_hash,
            "target_sha256": self.session_manifest["target_sha256"], "manifest_sha256": self.manifest_sha256,
        }, sort_keys=True).encode("utf-8")
        if self.locked:
            self._write(self.lock + "/owner.json", self.owner_content)

    def _prepare_manifest(self) -> None:
        if any((self.directory / name).exists() for name in
               ("deployment-inputs.json", "deployment-journal.json", "restoration-journal.json")):
            raise _ProbeFailure("RUNTIME_RECOVERY_INPUT", "Do not overwrite an existing run; use approved shared recovery.")
        target_hash = hashlib.sha256(self.adapter.environment.config.target.model_dump_json().encode()).hexdigest()
        self.owner_content = json.dumps({"run_id": self.run_id, "package_hash": self.inventory.package_hash,
                                         "target_sha256": target_hash}, sort_keys=True).encode("utf-8")
        entries = []
        for index, (forward, rollback) in enumerate(self.sql):
            entry = {}
            for kind, content in (("forward", forward), ("rollback", rollback)):
                name = f"sql-{kind}-{index}.sql"
                (self.directory / name).write_bytes(content)
                entry[kind] = name
                entry[kind + "_sha256"] = hashlib.sha256(content).hexdigest()
            entries.append(entry)
        self.session_manifest = {
            "format_version": "1", "run_id": self.run_id, "package_hash": self.inventory.package_hash,
            "target_sha256": target_hash, "deploy": self.deploy_enabled, "sql": entries,
        }
        self._save_manifest()

    def verify_owner(self) -> None:
        if self.owner_content is not None and self._read(self.lock + "/owner.json") != self.owner_content:
            if not (self.release_pending and self._read(self.lock + "/owner.json") is None):
                raise _ProbeFailure("RUNTIME_RECOVERY_OWNER", "The target lock does not belong to this recovery run.")

    def verify_frozen_inputs(self) -> None:
        if self.session_manifest is None:
            return
        manifest_path = self.directory / "deployment-inputs.json"
        if hashlib.sha256(manifest_path.read_bytes()).hexdigest() != self.manifest_sha256:
            raise _ProbeFailure("RUNTIME_RECOVERY_INPUT", "Frozen recovery manifest changed.")
        for pair, entry in zip(self.sql, self.session_manifest["sql"], strict=True):
            for kind, content in zip(("forward", "rollback"), pair, strict=True):
                if (hashlib.sha256(content).hexdigest() != entry[kind + "_sha256"]
                        or (self.directory / entry[kind]).read_bytes() != content):
                    raise _ProbeFailure("RUNTIME_RECOVERY_INPUT", "Frozen recovery SQL changed.")
        expected = self.session_manifest["baselines_sha256"]
        if expected is not None and hashlib.sha256((self.directory / "recovery-baselines.json").read_bytes()).hexdigest() != expected:
            raise _ProbeFailure("RUNTIME_RECOVERY_INPUT", "Frozen recovery baselines changed.")
        for entry in self.session_manifest["files"]:
            if entry["backup"] is not None:
                content = (self.directory / entry["backup"]).read_bytes()
                if hashlib.sha256(content).hexdigest() != entry["original_sha256"]:
                    raise _ProbeFailure("RUNTIME_RECOVERY_INPUT", "Frozen XML backup changed.")

    @classmethod
    def resume(cls, adapter: ReadOnlyRuntimeAdapter, inventory: PackageInventory,
               directory: Path, *, approved_run_id: str, approved_evidence_sha256: str) -> RuntimeDeployment:
        from oriana_codegen.validators.stage4_runtime_acceptance.recovery import load_recovery_session

        return load_recovery_session(cls, adapter, inventory, directory, approved_run_id, approved_evidence_sha256)

    def reconcile_business_writes(self) -> None:
        reconcile_business_writes(self)

    @contextmanager
    def _operation(
        self, operation: str, *, path: str | Path | None = None,
        phase: Phase | None = None, sql_index: int | None = None,
    ) -> Iterator[None]:
        previous = self._phase, self._sql_index
        if phase is not None:
            self._phase = phase
        if sql_index is not None:
            self._sql_index = sql_index
        try:
            yield
        except Exception as error:
            attempt = max(1, self.restore_attempts) if self._phase == "restore" else 1
            failure = error, self._phase, attempt
            if failure != self._last_error:
                self._last_error = failure
                artifact = next((
                    item.path.name for item in self.inventory.sql_artifacts
                    if self._sql_index is not None and item.content == self.sql[self._sql_index][0]
                ), None)
                self.diagnostics.append(DeploymentDiagnostic.from_error(
                    error, phase=self._phase, operation=operation, path=str(path) if path is not None else None,
                    sql_index=self._sql_index, sql_artifact=artifact, attempt=attempt,
                ))
                diagnostic_path = self.directory / "deployment-diagnostics.json"
                try:
                    write_json(diagnostic_path, [
                        item.model_dump(exclude_none=True) for item in self.diagnostics
                    ])
                except OSError as persistence_error:
                    self.diagnostics.append(DeploymentDiagnostic.from_error(
                        persistence_error, phase=self._phase, operation="write_diagnostics", path=str(diagnostic_path),
                    ))
            raise
        finally:
            self._phase, self._sql_index = previous

    def journal(self) -> None:
        write_deployment_journal(self)

    def _read(self, path: str) -> bytes | None:
        with self._operation("read_remote_file", path=path):
            assert self.sftp is not None
            try:
                attributes = self.sftp.lstat(path)
            except FileNotFoundError:
                return None
            if attributes.st_mode is None or not stat.S_ISREG(attributes.st_mode):
                raise _ProbeFailure("RUNTIME_DEPLOY_FILE", "Deployment target is not a regular file.")
            if attributes.st_size is None or attributes.st_size > 16 * 1024 * 1024:
                raise _ProbeFailure("RUNTIME_DEPLOY_SIZE", "Deployment backup exceeds its size limit.")
            with self.sftp.open(path, "rb") as handle:
                return handle.read()

    def _write(self, path: str, content: bytes) -> None:
        with self._operation("write_remote_file", path=path):
            assert self.sftp is not None
            with self.sftp.open(path, "wb") as handle:
                handle.write(content)
            if self._read(path) != content:
                raise _ProbeFailure("RUNTIME_DEPLOY_VERIFY", "Remote file content did not match the written bytes.")

    def _sql(self, content: bytes, name: str) -> None:
        if self.session_manifest is not None:
            self.verify_owner()
            self.verify_frozen_inputs()
        index = int(name.split("-")[-1]) if name.startswith(("apply-", "restore-")) else None
        restoring = name.startswith("restore-")
        path = str(self.directory / f"sql-rollback-{index}.sql") if restoring else self.lock + "/" + name + ".sql"
        with self._operation("execute_sql", path=path, sql_index=index):
            if not restoring:
                self.scripts.append(path)
                self.journal()
                self._write(path, content)
            target = self.adapter.environment.config.target
            timeout = self.adapter.environment.config.timeout_seconds
            input_text = content.decode("utf-8-sig") if restoring else None
            source = "[Console]::In.ReadToEnd() | " if restoring else ""
            input_file = "" if restoring else "-i " + _ps_literal(str(PureWindowsPath(path)))
            previous_state = self.sql_attempts, self.sql_uncertain
            if name.startswith("apply-") and index is not None:
                self.sql_attempts = index + 1
            self.sql_uncertain = True
            try:
                self.journal()
            except BaseException:
                # No SQL was sent if its write-ahead journal could not be saved.
                self.sql_attempts, self.sql_uncertain = previous_state
                raise
            auth_setup, auth_switch = _sqlcmd_auth(target.sql_auth)
            try:
                output = self.adapter._command(
                    "$ErrorActionPreference = 'Stop'; "
                    "$OutputEncoding = New-Object System.Text.UTF8Encoding($false); " + auth_setup +
                    "$ErrorActionPreference = 'Continue'; " + source +
                    f"& sqlcmd -S {_ps_literal(target.sql_server)} {auth_switch} "
                    f"-d {_ps_literal(target.sql_database)} {input_file} "
                    f"-I -f 65001 -b -r 1 -l {timeout} -t {timeout} | Out-Null; "
                    "$sqlExitCode = $LASTEXITCODE; $ErrorActionPreference = 'Stop'; "
                    "if ($sqlExitCode -ne 0) { Write-Output ('ORIANA_SQL_EXIT=' + $sqlExitCode); exit $sqlExitCode }; "
                    "Write-Output 'ORIANA_SQL_APPLIED'",
                    use_sql_auth=target.sql_auth == "sql",
                    input_text=input_text,
                )
            except _ProbeFailure as error:
                if name.startswith("apply-") and error.rule_id == "RUNTIME_REMOTE_COMMAND" and error.sql_exit_code is not None:
                    self.sql_uncertain = False
                raise
            if output != "ORIANA_SQL_APPLIED":
                raise _ProbeFailure("RUNTIME_SQL_EXECUTION", "SQL completion was not confirmed.")
            if restoring and index not in self.sql_restored:
                self.sql_restored.append(int(name.removeprefix("restore-")))
            self.sql_uncertain = False
            self.journal()
            if restoring and self.session_manifest is not None:
                self.baselines.capture_catalog(phase="restoring")
                self._save_manifest()
                self.journal()

    def begin(self) -> None:
        with self._operation("deploy", phase="deploy"):
            self._prepare_manifest()
            assert self.adapter.ssh is not None
            with self._operation("check_xml_directory", path=self.root):
                self.adapter.check_xml_directory()
            with self._operation("check_sql_connection"):
                self.adapter.check_sql()
            with self._operation("open_sftp"):
                self.sftp = self.adapter.ssh.open_sftp()
            # mkdir is the cross-process exclusion primitive; never remove an existing lock.
            with self._operation("acquire_deployment_lock", path=self.lock):
                self.sftp.mkdir(self.lock)
            self.locked = True
            self._write(self.lock + "/owner.json", self.owner_content)
            self.journal()
            self._application_reporting_token = begin_application_reporting(self.adapter, self.directory)
            with self._operation("discover_recovery_baseline"):
                self.baselines.capture_catalog()
                self.business_recovery = FixtureRecovery.discover(self)
            destinations: set[str] = set()
            for index, artifact in enumerate(self.inventory.xml_artifacts):
                if artifact.platform_folder is None or artifact.parse_error or artifact.read_error:
                    raise _ProbeFailure("RUNTIME_DEPLOY_ARTIFACT", "Unsupported or unreadable XML deployment artifact.")
                path = f"{self.root}/{artifact.platform_folder}/{artifact.path.name}"
                if path.casefold() in destinations:
                    raise _ProbeFailure("RUNTIME_DEPLOY_COLLISION", "XML artifacts map to the same remote resource.")
                destinations.add(path.casefold())
                with self._operation("check_remote_folder", path=f"{self.root}/{artifact.platform_folder}"):
                    parent = self.sftp.lstat(f"{self.root}/{artifact.platform_folder}")
                if parent.st_mode is None or not stat.S_ISDIR(parent.st_mode):
                    raise _ProbeFailure("RUNTIME_DEPLOY_FOLDER", "Platform folder is missing or is not a directory.")
                original = self._read(path)
                if not self.deploy_enabled:
                    if original != artifact.content:
                        raise _ProbeFailure("RUNTIME_INSTALLED_PACKAGE", "Installed XML differs from the validated package.")
                    self.files.append({"remote": path, "backup": None,
                                       "original_sha256": hashlib.sha256(artifact.content).hexdigest(), "restored": True})
                    continue
                backup = self.directory / f"xml-backup-{index}.bin"
                if original is not None:
                    with self._operation("backup_xml", path=backup):
                        backup.write_bytes(original)
                        if backup.read_bytes() != original:
                            raise _ProbeFailure("RUNTIME_BACKUP", "XML backup verification failed.")
                self.files.append({
                    "remote": path, "backup": backup.name if original is not None else None,
                    "original_sha256": hashlib.sha256(original).hexdigest() if original is not None else None,
                    "restored": False,
                })
            if not self.inventory.matches_current():
                raise _ProbeFailure("RUNTIME_PACKAGE_CHANGED", "Package changed before deployment.")
            self._save_manifest()
            self.journal()
            if self.deploy_enabled:
                for index, (forward, rollback) in enumerate(self.sql):
                    self._sql(forward, f"apply-{index}")
                for entry, artifact in zip(self.files, self.inventory.xml_artifacts, strict=True):
                    self.journal()
                    self._write(str(entry["remote"]), artifact.content)
            if self.business_recovery is not None:
                with self._operation("initialize_fixture_recovery"):
                    self.business_recovery.initialize()
            self.baselines.capture_catalog(phase="installed")
            self._save_manifest()
            self.journal()

    def restore(self) -> None:
        restore_deployment(self)

    def _restore_xml(self) -> None:
        restore_xml(self)

    def close(self) -> None:
        try:
            if self.sftp is not None:
                self.sftp.close()
        finally:
            try:
                if self.business_recovery is not None:
                    self.business_recovery.deactivate()
            finally:
                end_application_reporting(self._application_reporting_token)
                self._application_reporting_token = None
