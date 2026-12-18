import pytest

from oriana_codegen import config


@pytest.fixture(autouse=True)
def isolate_from_local_env_file(monkeypatch, tmp_path_factory):
    """Keep a developer's local .env from changing test settings."""
    monkeypatch.setattr(config, "DEFAULT_ENV_FILE", tmp_path_factory.getbasetemp() / "no-local.env")
