"""Opt-in integration smoke tests for a caller-supplied Oriana XML corpus.

Set ORIANA_TRAINING_PACKAGE to a local corpus directory to enable these tests.
The schema test also requires ORIANA_XSD_DIR; ORIANA_BASELINE_DIR is optional.
No deployment, browser login or business writes are performed. These tests check
inventory/validation result consistency, not that the supplied corpus passes every
validation rule. Artifact counts come from the supplied corpus, not Betanulo.
"""

import os
from pathlib import Path

import pytest

from oriana_codegen.validators.inventory import build_inventory
from oriana_codegen.validators.stage1_static_integrity.static_integrity import validate_package
from oriana_codegen.validators.stage2_schema_conformance.schema_conformance import SchemaConformanceValidator


@pytest.fixture(scope="module")
def training_package():
    configured = os.environ.get("ORIANA_TRAINING_PACKAGE")
    if not configured:
        pytest.skip("Set ORIANA_TRAINING_PACKAGE to enable corpus integration tests.")
    package = Path(configured).expanduser().resolve()
    if not package.is_dir():
        pytest.fail("ORIANA_TRAINING_PACKAGE must identify an existing directory.")
    return package


@pytest.fixture(scope="module")
def training_inventory(training_package):
    inventory = build_inventory(training_package)
    if not inventory.xml_artifacts:
        pytest.fail("The configured corpus must contain at least one XML artifact.")
    return inventory


def test_training_package_inventory_contains_real_artifacts(training_inventory):
    assert all(item.read_error is None for item in training_inventory.artifacts)
    assert all(item.parse_error is None for item in training_inventory.xml_artifacts)
    assert all(item.root_type for item in training_inventory.xml_artifacts)


def test_training_package_static_stage_returns_structured_findings(training_package, training_inventory):
    result = validate_package(training_package)

    assert result.metadata["xml_count"] == len(training_inventory.xml_artifacts)
    assert result.metadata["sql_count"] == len(training_inventory.sql_artifacts)
    assert all(finding.layer.value == "static_integrity" for finding in result.findings)
    assert all(finding.rule_id for finding in result.findings)


def test_training_package_schema_stage_returns_structured_findings(training_package, training_inventory):
    configured = os.environ.get("ORIANA_XSD_DIR")
    if not configured:
        pytest.skip("Set ORIANA_XSD_DIR to enable the corpus schema integration test.")
    xsd_dir = Path(configured).expanduser().resolve()
    baseline = os.environ.get("ORIANA_BASELINE_DIR")
    baseline_dir = Path(baseline).expanduser().resolve() if baseline else None
    if not xsd_dir.is_dir() or (baseline_dir is not None and not baseline_dir.is_dir()):
        pytest.fail("Configured XSD and baseline paths must identify existing directories.")
    result = SchemaConformanceValidator(xsd_dir, baseline_dir).validate_package(training_package)

    assert result.metadata["xsd_dir"] == str(xsd_dir)
    assert result.metadata["xml_total"] == len(training_inventory.xml_artifacts)
    assert result.metadata["xml_checked"] + result.metadata["xml_unprocessed"] == len(training_inventory.xml_artifacts)
    assert all(finding.layer.value == "schema_conformance" for finding in result.findings)
    assert all(finding.rule_id in {
        "SCHEMA_XSD_PATTERN_ANCHORS",
        "SCHEMA_PATTERN",
        "SCHEMA_FILE_MISSING",
        "SCHEMA_NAMESPACE",
        "SCHEMA_STRUCTURE",
        "SCHEMA_UNKNOWN_ROOT",
        "SCHEMA_XML_NOT_WELL_FORMED",
        "SCHEMA_ARTIFACT_UNREADABLE",
        "SCHEMA_CONFIGURATION",
        "SCHEMA_LOAD_ERROR",
        "SCHEMA_EXECUTION_ERROR",
    } for finding in result.findings)
