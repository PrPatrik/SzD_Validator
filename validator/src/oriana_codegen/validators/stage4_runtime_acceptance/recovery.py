"""Shared restoration orchestration and compatible recovery exports."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path
from typing import TYPE_CHECKING

from oriana_codegen.validators.stage4_runtime_acceptance.connection import (
    _ProbeFailure, _query_sql_json,
)
from oriana_codegen.validators.stage4_runtime_acceptance.diagnostics import DeploymentDiagnostic
from oriana_codegen.validators.stage4_runtime_acceptance.evidence import (
    replace_file as _replace_local_file, write_json as _atomic_json,
)
from oriana_codegen.validators.inventory import PackageInventory

if TYPE_CHECKING:
    from oriana_codegen.validators.stage4_runtime_acceptance.connection import ReadOnlyRuntimeAdapter
    from oriana_codegen.validators.stage4_runtime_acceptance.deployment import RuntimeDeployment

from oriana_codegen.validators.stage4_runtime_acceptance.recovery_fixtures import (
    FixtureRecovery, FixtureTable, _active_recovery, _KEY_TYPES, _GUID,
    _identifier, _literal, _identity, _identity_sql, _decode_envelope,
    response_identity, runtime_fixture_prefix, observe_runtime_page,
)
from oriana_codegen.validators.stage4_runtime_acceptance.recovery_state import (
    RecoveryBaselines, deployment_journal_path, recovery_evidence_sha256,
    load_recovery_session, recovery_main, write_deployment_journal,
)


def close_browser_writers(deployment: RuntimeDeployment) -> None:
    recovery = deployment.business_recovery
    writers = recovery.writers if recovery is not None else [deployment.adapter]
    for adapter in writers:
        with deployment._operation("close_browser_writers", phase="restore"):
            if adapter.context is not None:
                try:
                    with deployment._operation("close_browser_context"):
                        adapter.context.close()
                except Exception:
                    if adapter.browser is None:
                        raise
                    with deployment._operation("close_browser"):
                        adapter.browser.close()
                adapter.context = None
            elif adapter.browser is not None:
                adapter.browser.close()
            elif adapter.page is not None:
                raise _ProbeFailure("RUNTIME_FIXTURE_WRITERS", "Browser writer closure could not be verified.")
            adapter.page = None


def reconcile_business_writes(deployment: RuntimeDeployment) -> None:
    recovery = deployment.business_recovery
    if recovery is None or recovery.cleaned or recovery.state not in {"tracking", "cleanup_pending"}:
        return
    close_browser_writers(deployment)
    if recovery.state == "cleanup_pending" and deployment.sql_uncertain:
        recovery.verify_installed()
        recovery.confirm_cleaned()
        return
    try:
        with deployment._operation("reconcile_business_writes", phase="restore"):
            recovery.cleanup()
    except (OSError, EOFError):
        raise
    except Exception:
        if recovery.state != "cleanup_pending":
            raise
        with deployment._operation("verify_fixture_baseline_after_cleanup_error", phase="restore"):
            recovery.verify_installed()
            recovery.confirm_cleaned()


def restore_deployment(deployment: RuntimeDeployment) -> None:
    for attempt in range(2):
        deployment.restore_attempts = attempt + 1
        try:
            with deployment._operation("restore", phase="restore"):
                restore_once(deployment)
            return
        except (OSError, EOFError):
            if attempt == 1 or not deployment.locked or deployment.sql_uncertain or deployment.recovery_required:
                raise


def restore_once(deployment: RuntimeDeployment) -> None:
    if not deployment.locked:
        return
    assert deployment.sftp is not None
    deployment.verify_owner()
    deployment.verify_frozen_inputs()
    recovery = deployment.business_recovery
    if recovery is None or deployment.recovery_required or recovery.state not in {"tracking", "cleanup_pending"}:
        close_browser_writers(deployment)
    approved_xml = {f"{deployment.root}/{item.platform_folder}/{item.path.name}": hashlib.sha256(item.content).hexdigest()
                    for item in deployment.inventory.xml_artifacts}
    for entry in deployment.files:
        content = deployment._read(str(entry["remote"]))
        digest = hashlib.sha256(content).hexdigest() if content is not None else None
        if digest not in {entry["original_sha256"], approved_xml.get(str(entry["remote"]))}:
            message = ("Previously restored XML changed; preserve recovery evidence." if entry["restored"]
                       else "Unowned XML drift; preserve the recovery lock.")
            raise _ProbeFailure("RUNTIME_RESTORE", message)
    phase = "restoring" if deployment.sql_restored else "installed"
    if deployment.sql_restored and deployment.session_manifest is not None and not any(
        entry.get("phase") == "restoring" for entry in deployment.baselines.entries
    ):
        raise _ProbeFailure("RUNTIME_RESTORE_BASELINE", "A completed inverse has no verified recovery checkpoint.")
    if deployment.recovery_required and deployment.recovery_reason == "restore_failure":
        if recovery is not None and recovery.state == "cleanup_pending":
            reconcile_business_writes(deployment)
        if not deployment.sql_uncertain:
            deployment.baselines.verify(phase)
            deployment.recovery_required = False
            deployment.recovery_reason = None
            deployment.journal()
    if not deployment.recovery_required:
        reconcile_business_writes(deployment)
    if deployment.sql_uncertain or deployment.recovery_required:
        raise _ProbeFailure(
            "RUNTIME_SQL_UNCERTAIN",
            "Mutation outcome is uncertain; retain the lock and reconcile the target before recovery.",
        )
    deployment.baselines.verify(phase)
    try:
        with deployment._operation("restore_xml"):
            deployment._restore_xml()
    finally:
        for index in reversed(range(deployment.sql_attempts)):
            if index not in deployment.sql_restored:
                deployment._sql(deployment.sql[index][1], f"restore-{index}")
    try:
        with deployment._operation("verify_restored_baseline"):
            if deployment.business_recovery is not None:
                deployment.business_recovery.verify_original()
            deployment.verify_baselines()
    except (OSError, EOFError):
        raise
    except Exception:
        deployment.recovery_required = True
        deployment.recovery_reason = "baseline_mismatch"
        deployment.journal()
        raise
    deployment.journal()
    for path in deployment.scripts:
        if deployment._read(path) is not None:
            with deployment._operation("remove_sql_script", path=path):
                deployment.sftp.remove(path)
    if deployment.owner_content is not None:
        deployment.verify_owner()
        deployment.release_pending = True
        deployment.journal()
        if deployment._read(deployment.lock + "/owner.json") is not None:
            deployment.sftp.remove(deployment.lock + "/owner.json")
    try:
        with deployment._operation("release_deployment_lock", path=deployment.lock):
            deployment.sftp.rmdir(deployment.lock)
    except OSError:
        try:
            deployment.sftp.lstat(deployment.lock)
        except FileNotFoundError:
            pass
        else:
            raise
    deployment.locked = False
    deployment.journal()


def restore_xml(deployment: RuntimeDeployment) -> None:
    assert deployment.sftp is not None
    for entry in reversed(deployment.files):
        path = str(entry["remote"])
        if entry["restored"]:
            content = deployment._read(path)
            digest = hashlib.sha256(content).hexdigest() if content is not None else None
            if digest != entry["original_sha256"]:
                raise _ProbeFailure("RUNTIME_RESTORE", "Previously restored XML changed; preserve recovery evidence.")
            continue
        if entry["backup"] is None:
            if deployment._read(path) is not None:
                with deployment._operation("remove_deployed_xml", path=path):
                    deployment.sftp.remove(path)
            if deployment._read(path) is not None:
                raise _ProbeFailure("RUNTIME_RESTORE", "New XML resource remains after restoration.")
        else:
            with deployment._operation("read_xml_backup", path=deployment.directory / str(entry["backup"])):
                content = (deployment.directory / str(entry["backup"])).read_bytes()
            if hashlib.sha256(content).hexdigest() != entry["original_sha256"]:
                raise _ProbeFailure("RUNTIME_BACKUP", "XML backup changed; manual recovery is required.")
            deployment._write(path, content)
        entry["restored"] = True
        deployment.journal()


def finalize_runtime(
    adapter: ReadOnlyRuntimeAdapter, deployment: RuntimeDeployment | None, inventory: PackageInventory,
    result: dict, directory: Path, diagnostics: list[DeploymentDiagnostic] | None = None,
) -> None:
    errors = list(diagnostics or [])
    checks = result.setdefault("checks", {})

    def record(error: BaseException, operation: str, field: str = "restore_error") -> None:
        diagnostic = (DeploymentDiagnostic.from_error(error, phase="restore", operation=operation)
                      if isinstance(error, Exception) else DeploymentDiagnostic(
                          phase="restore", operation=operation, exception_type=type(error).__name__,
                          message="Restoration interrupted.", suggested_fix="Reconcile the saved recovery journal.",
                      ))
        errors.append(diagnostic)
        result.setdefault("exception_type", type(error).__name__)
        result.setdefault(field, diagnostic.model_dump(exclude_none=True))
        result["status"] = "ERROR"

    interrupt = None

    def close(resource, operation: str, check: str) -> None:
        nonlocal interrupt
        try:
            findings = resource.close()
            checks[check] = "PASS"
            if check == "connection_close" and findings:
                checks[check] = "ERROR"
                result["connection_findings"] = [finding.model_dump(mode="json") for finding in findings]
        except BaseException as error:
            record(error, operation)
            checks[check] = "ERROR"
            if interrupt is None and isinstance(error, (KeyboardInterrupt, SystemExit)):
                interrupt = error

    if deployment is not None:
        was_locked = deployment.locked
        try:
            deployment.restore()
            result["restore"] = "PASS" if was_locked or deployment.files or deployment.sql_attempts else "SKIPPED"
            checks["baseline_restored"] = "PASS"
            recovery = deployment.business_recovery
            checks["fixture_cleanup"] = "PASS" if recovery is not None and recovery.cleaned else "SKIPPED"
        except BaseException as error:
            record(error, "restore_deployment")
            if not deployment.recovery_required:
                deployment.recovery_reason = "restore_failure"
            deployment.recovery_required = True
            result.update(restore="MANUAL_REQUIRED", recovery_required=True)
            checks["baseline_restored"] = "ERROR"
            try:
                deployment.journal()
            except BaseException as journal_error:
                record(journal_error, "write_recovery_journal", "evidence_error")
                checks["recovery_journal"] = "ERROR"
                if interrupt is None and isinstance(journal_error, (KeyboardInterrupt, SystemExit)):
                    interrupt = journal_error
            if isinstance(error, (KeyboardInterrupt, SystemExit)):
                interrupt = error
        finally:
            result["deployment_performed"] = bool(deployment.files or deployment.sql_attempts)
            result["lock_retained"] = deployment.locked
            if deployment.business_recovery is not None:
                result["business_writes_attempted"] = deployment.business_recovery.writes_attempted
            close(deployment, "close_deployment_connection", "deployment_close")
    close(adapter, "close_runtime_connections", "connection_close")
    checks["package_unchanged"] = "PASS" if inventory.matches_current() else "ERROR"
    if any(value == "ERROR" for value in checks.values()):
        result["status"] = "ERROR"
    all_diagnostics = (deployment.diagnostics if deployment is not None else []) + errors
    if all_diagnostics:
        restore_verified = (
            deployment is not None and result.get("restore") == "PASS"
            and checks.get("baseline_restored") == "PASS" and not deployment.locked
            and not deployment.sql_uncertain and not deployment.recovery_required
            and not result.get("recovery_required", False)
        )
        for item in all_diagnostics:
            if item.phase == "restore" and restore_verified:
                continue
            result["status"] = "ERROR"
            key = "restore_error" if item.phase == "restore" else "execution_error"
            result.setdefault(key, item.model_dump(exclude_none=True))
            result.setdefault("exception_type", item.exception_type)
        result["diagnostics"] = [item.model_dump(exclude_none=True) for item in all_diagnostics]
        _atomic_json(directory / "deployment-diagnostics.json", result["diagnostics"])
    from oriana_codegen.validators.stage4_runtime_acceptance.application_errors import (
        update_runtime_application_diagnostics,
    )

    update_runtime_application_diagnostics(result, directory)
    result["full_acceptance"] = (
        result["status"] == "PASS" and result.get("restore") == "PASS" and not result.get("lock_retained", False)
        and bool(result.get("cases"))
        and all(case["status"] == "PASS" for case in result.get("cases", []))
        and all(value in {"PASS", "SKIPPED"} for value in checks.values())
    )
    _atomic_json(directory / "cases.json", result.get("cases", []))
    if interrupt is not None:
        raise interrupt
