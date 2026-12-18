"""Explicit, read-only environment diagnostics, not application acceptance tests."""

from __future__ import annotations

import re
import time
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, computed_field

from oriana_codegen.domain.models import FindingCategory, ValidationFinding
from oriana_codegen.validators.stage4_runtime_acceptance.preflight import (
    PreparedRuntimeEnvironment,
    _finding,
    _local_path,
    prepare_runtime_environment,
)
from oriana_codegen.validators.stage4_runtime_acceptance.remote_connection import (
    _READBACK_VALUE_FUNCTION as _READBACK_VALUE_FUNCTION,
)
from oriana_codegen.validators.stage4_runtime_acceptance.remote_connection import (
    _REMOTE_PHASE_MARKER as _REMOTE_PHASE_MARKER,
)
from oriana_codegen.validators.stage4_runtime_acceptance.remote_connection import (
    RemoteRuntimeAdapter,
)
from oriana_codegen.validators.stage4_runtime_acceptance.remote_connection import (
    _ProbeFailure as _ProbeFailure,
)
from oriana_codegen.validators.stage4_runtime_acceptance.remote_connection import (
    _ps_literal as _ps_literal,
)
from oriana_codegen.validators.stage4_runtime_acceptance.remote_connection import (
    _query_sql_json as _query_sql_json,
)
from oriana_codegen.validators.stage4_runtime_acceptance.remote_connection import (
    _RemoteCommandTimeout as _RemoteCommandTimeout,
)
from oriana_codegen.validators.stage4_runtime_acceptance.remote_connection import (
    _sql_connection_auth as _sql_connection_auth,
)
from oriana_codegen.validators.stage4_runtime_acceptance.remote_connection import (
    _sqlcmd_auth as _sqlcmd_auth,
)

if TYPE_CHECKING:
    from playwright.sync_api import Browser, BrowserContext, Page, Playwright, Route


ProbeName = Literal["ssh", "xml", "sql", "spa", "login", "cleanup"]
PROBE_NAMES: tuple[ProbeName, ...] = ("ssh", "xml", "sql", "spa", "login", "cleanup")

class ConnectionCheck(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: ProbeName
    status: Literal["PASS", "ERROR", "SKIPPED"]
    duration_ms: float = 0


class RuntimeConnectionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scope: Literal["readonly_runtime_connection"] = "readonly_runtime_connection"
    status: Literal["CONNECTED", "BLOCKED", "ERROR"] = "BLOCKED"
    target_id: str | None = None
    business_tests_executed: Literal[False] = False
    deployment_performed: Literal[False] = False
    checks: list[ConnectionCheck] = Field(default_factory=list)
    findings: list[ValidationFinding] = Field(default_factory=list)
    duration_ms: float = 0

    @computed_field  # type: ignore[prop-decorator]  # known mypy/pydantic-plugin limitation for computed_field
    @property
    def connected(self) -> bool:
        return self.status == "CONNECTED"


def _origin(url: str) -> tuple[str, str | None, int | None]:
    parsed = urlsplit(url)
    return parsed.scheme, parsed.hostname, parsed.port or (443 if parsed.scheme == "https" else 80)


class ReadOnlyRuntimeAdapter(RemoteRuntimeAdapter):
    """Only fixed environment probes are exposed; no deploy or arbitrary SQL operation."""

    def __init__(self, environment: PreparedRuntimeEnvironment, known_hosts: Path):
        super().__init__(environment, known_hosts)
        self.playwright: Playwright | None = None
        self.browser: Browser | None = None
        self.context: BrowserContext | None = None
        self.page: Page | None = None
        from oriana_codegen.validators.stage4_runtime_acceptance.application_errors import ApplicationErrorCollector

        self.application_errors = ApplicationErrorCollector(self)

    def _route_same_origin(self, route: Route) -> None:
        if _origin(route.request.url) == _origin(self.environment.config.target.spa_url):
            route.continue_()
        else:
            route.abort()

    def _assert_application_url(self) -> None:
        assert self.page is not None
        expected = self.environment.config.target.spa_url
        path = urlsplit(self.page.url).path.rstrip("/")
        base = urlsplit(expected).path.rstrip("/")
        if _origin(self.page.url) != _origin(expected) or not (
            path.casefold() == base.casefold() or path.casefold().startswith(base.casefold() + "/")
        ):
            raise _ProbeFailure("RUNTIME_SPA_TARGET", "Browser navigation left the configured application.")

    def open_application(self) -> None:
        from playwright.sync_api import sync_playwright

        config = self.environment.config
        self.playwright = sync_playwright().start()
        executable = _local_path(config.browser_executable, self.environment.directory)
        self.browser = self.playwright.chromium.launch(
            executable_path=str(executable), headless=True, timeout=config.timeout_seconds * 1000,
        )
        self.context = self.browser.new_context(service_workers="block")
        self.context.set_default_timeout(config.timeout_seconds * 1000)
        self.context.set_default_navigation_timeout(config.timeout_seconds * 1000)
        self.context.route("**/*", self._route_same_origin)
        self.page = self.context.new_page()
        self.application_errors.observe_page(self)
        from oriana_codegen.validators.stage4_runtime_acceptance.recovery import observe_runtime_page

        observe_runtime_page(self)
        response = self.page.goto(config.target.spa_url, wait_until="domcontentloaded")
        if response is None or response.status != 200:
            raise _ProbeFailure("RUNTIME_SPA_HTTP", "SPA navigation did not return HTTP 200.")
        self._assert_application_url()
        self.page.locator("input[name=username]").wait_for(state="visible")
        self.page.locator("input[name=password]").wait_for(state="visible")

    def login(self) -> None:
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

        assert self.page is not None
        selector = self.environment.config.authenticated_selector
        assert selector is not None
        marker = self.page.locator(selector)
        if marker.is_visible():
            raise _ProbeFailure(
                "RUNTIME_LOGIN_MARKER", "Authenticated-state marker is already visible before login.",
            )
        self._assert_application_url()

        probes = self.application_errors.login_probes(self.page)

        def check_login_errors() -> None:
            for failure in self.application_errors.errors:
                if failure.operation.casefold() == "login" and not any(failure is probe for probe in probes):
                    raise _ProbeFailure(
                        "RUNTIME_LOGIN_HTTP" if failure.http_status >= 400 else "RUNTIME_LOGIN_APPLICATION",
                        f"Login API reported a failure (HTTP {failure.http_status}); authentication was not verified.",
                    )

        check_login_errors()
        deadline = time.monotonic() + min(self.environment.config.timeout_seconds, 30)

        def remaining() -> float:
            milliseconds = (deadline - time.monotonic()) * 1000
            if milliseconds <= 0:
                raise PlaywrightTimeoutError("Login exceeded the bounded authentication wait.")
            return milliseconds

        credentials = self.environment.credentials
        username = self.page.locator("input[name=username]")
        username.fill(credentials.app_user, timeout=remaining())
        password = self.page.locator("input[name=password]")
        password.fill(credentials.app_pass.get_secret_value(), timeout=remaining())
        password.press("Enter", timeout=remaining())
        while True:
            check_login_errors()
            try:
                marker.wait_for(state="visible", timeout=min(250, remaining()))
                break
            except PlaywrightTimeoutError:
                remaining()
        check_login_errors()
        username.wait_for(state="hidden", timeout=remaining())
        password.wait_for(state="hidden", timeout=remaining())
        self._assert_application_url()
        check_login_errors()
        self.application_errors.resolve_login_probes(probes)

    def open_screen(self, screen_path: str, ready_selector: str) -> None:
        """Navigate to an explicit two-segment screen and wait for its unique marker."""
        if not re.fullmatch(r"[A-Za-z0-9_-]+/Screen[A-Za-z0-9_-]+", screen_path) or not ready_selector.strip():
            raise ValueError("A local two-segment screen path and non-empty marker are required.")
        assert self.page is not None
        self._assert_application_url()
        url = self.environment.config.target.spa_url.rstrip("/") + "/" + screen_path
        response = self.page.goto(url, wait_until="domcontentloaded")
        if response is None or response.status != 200:
            raise _ProbeFailure("RUNTIME_SCREEN_HTTP", "Screen navigation did not return HTTP 200.")
        self._assert_application_url()
        self.page.locator(ready_selector).wait_for(state="visible")
        self._assert_application_url()
        if urlsplit(self.page.url).path != urlsplit(url).path:
            raise _ProbeFailure("RUNTIME_SCREEN_TARGET", "Navigation did not reach the requested screen.")

    def close(self) -> list[ValidationFinding]:
        from paramiko import SSHException
        from playwright.sync_api import Error as PlaywrightError

        closers: list[Callable[[], object]] = []
        if self.context is not None:
            closers.append(self.context.close)
        if self.browser is not None:
            closers.append(self.browser.close)
        if self.playwright is not None:
            closers.append(self.playwright.stop)
        if self.ssh is not None:
            closers.append(self.ssh.close)
        findings = self.application_errors.finish(self)
        for close in closers:
            try:
                close()
            except (SSHException, PlaywrightError, OSError, EOFError):
                findings.append(_finding(
                    "RUNTIME_CONNECTION_CLEANUP",
                    "A connection resource could not be closed cleanly.",
                    FindingCategory.EXECUTION,
                ))
        self.context = self.browser = self.playwright = self.ssh = self.page = None
        return findings


def run_readonly_connection(
    config_file: str | Path, *, allow_readonly_connect: bool = False,
) -> RuntimeConnectionResult:
    """Require explicit permission, validate locally, then run fixed, bounded probes."""
    started = time.perf_counter()
    result = RuntimeConnectionResult()
    if not allow_readonly_connect:
        result.findings.append(_finding(
            "RUNTIME_CONNECTION_APPROVAL",
            "Read-only connection and login require --allow-readonly-connect.",
        ))
    else:
        environment, known_hosts, findings = prepare_readonly_connection(config_file)
        result.findings.extend(findings)
        if environment is not None:
            result.target_id = environment.config.target.target_id
            if not result.findings and known_hosts is not None:
                _execute_probes(environment, known_hosts, result)
    _complete_connection_result(result, started)
    return result


def prepare_readonly_connection(
    config_file: str | Path,
) -> tuple[PreparedRuntimeEnvironment | None, Path | None, list[ValidationFinding]]:
    environment, findings = prepare_runtime_environment(config_file)
    known_hosts: Path | None = None
    if environment is not None:
        try:
            filename = environment.config.known_hosts_file
            if filename is None:
                raise ValueError("Missing host keys.")
            known_hosts = _local_path(filename, environment.directory)
            if not known_hosts.read_bytes().strip():
                raise ValueError("Empty host keys.")
        except (OSError, ValueError):
            findings.append(_finding(
                "RUNTIME_SSH_HOST_KEYS",
                "A readable, non-empty local known_hosts file is required; unknown hosts are never trusted.",
            ))
        if environment.config.authenticated_selector is None:
            findings.append(_finding(
                "RUNTIME_AUTHENTICATED_SELECTOR",
                "Configure a unique visible marker that identifies the authenticated application.",
            ))
    return environment, known_hosts, findings


def _complete_connection_result(result: RuntimeConnectionResult, started: float) -> None:
    completed = {check.name for check in result.checks}
    for name in PROBE_NAMES:
        if name not in completed:
            result.checks.append(ConnectionCheck(name=name, status="SKIPPED"))
    result.checks.sort(key=lambda check: PROBE_NAMES.index(check.name))
    result.duration_ms = (time.perf_counter() - started) * 1000


def _execute_probes(
    environment: PreparedRuntimeEnvironment, known_hosts: Path, result: RuntimeConnectionResult,
    *, after_login: Callable[[ReadOnlyRuntimeAdapter], None] | None = None,
) -> None:
    try:
        from paramiko import SSHException
        from playwright.sync_api import Error as PlaywrightError
    except (ImportError, OSError):
        result.findings.append(_finding(
            "RUNTIME_DEPENDENCY_IMPORT", "Runtime dependency could not be loaded.", FindingCategory.ENVIRONMENT,
        ))
        return
    adapter = ReadOnlyRuntimeAdapter(environment, known_hosts)
    steps: tuple[tuple[ProbeName, Callable[[], None]], ...] = (
        ("ssh", adapter.connect_ssh),
        ("xml", adapter.check_xml_directory),
        ("sql", adapter.check_sql),
        ("spa", adapter.open_application),
        ("login", adapter.login),
    )
    result.status = "ERROR"
    try:
        for name, operation in steps:
            started = time.perf_counter()
            try:
                operation()
            except _ProbeFailure as exc:
                result.findings.append(_finding(exc.rule_id, str(exc), FindingCategory.EXECUTION))
            except (SSHException, PlaywrightError, OSError, EOFError, UnicodeError):
                result.findings.append(_finding(
                    f"RUNTIME_CONNECTION_{name.upper()}",
                    f"The {name} connection check failed; raw exception details are withheld.",
                    FindingCategory.EXECUTION,
                ))
            else:
                result.checks.append(ConnectionCheck(
                    name=name, status="PASS", duration_ms=(time.perf_counter() - started) * 1000,
                ))
                continue
            result.checks.append(ConnectionCheck(
                name=name, status="ERROR", duration_ms=(time.perf_counter() - started) * 1000,
            ))
            break
        else:
            if after_login is not None:
                after_login(adapter)
    finally:
        started = time.perf_counter()
        cleanup_findings = adapter.close()
        result.findings.extend(cleanup_findings)
        result.checks.append(ConnectionCheck(
            name="cleanup", status="ERROR" if cleanup_findings else "PASS",
            duration_ms=(time.perf_counter() - started) * 1000,
        ))
    if not result.findings and len(result.checks) == len(PROBE_NAMES):
        result.status = "CONNECTED"
