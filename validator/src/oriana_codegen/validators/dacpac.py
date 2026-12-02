"""Verify producer build evidence without building SQL or changing its inputs."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Annotated, Literal
from uuid import uuid4
from zipfile import BadZipFile, ZipFile
from zlib import error as ZlibError

from lxml import etree
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from oriana_codegen.validators.inventory import PackageInventory


Sha256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class BuildFile(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    file: Annotated[str, Field(min_length=1)]
    sha256: Sha256


class SqlBuildManifest(BaseModel):
    """Paths are relative to the manifest, or absolute; references include build imports."""

    model_config = ConfigDict(extra="forbid", strict=True)

    format_version: Literal["1"]
    build_id: Annotated[str, Field(min_length=1)]
    status: Literal["PASS"]
    returncode: Annotated[int, Field(ge=0, le=0)]
    command: list[Annotated[str, Field(min_length=1)]] = Field(min_length=1)
    project: BuildFile
    sources: list[BuildFile]
    references: list[BuildFile]
    dacpacs: list[BuildFile] = Field(min_length=1)


class BuildEvidenceError(ValueError):
    pass


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_dacpac(path: Path) -> None:
    """Check container/XML structure; DacFx semantic validation remains the Validator's job."""
    try:
        with ZipFile(path) as archive:
            for name, root in (
                ("[Content_Types].xml", "Types"),
                ("DacMetadata.xml", "DacType"),
                ("model.xml", "DataSchemaModel"),
            ):
                info = archive.getinfo(name)
                if info.file_size > 64 * 1024 * 1024:
                    raise BuildEvidenceError("DACPAC model exceeds the supported size.")
                document = etree.fromstring(
                    archive.read(name),
                    etree.XMLParser(resolve_entities=False, no_network=True),
                )
                if etree.QName(document).localname != root:
                    raise BuildEvidenceError(f"DACPAC entry {name} has an unexpected root.")
    except (BadZipFile, KeyError, etree.XMLSyntaxError, RuntimeError, EOFError, ZlibError) as exc:
        raise BuildEvidenceError(f"DACPAC is not a readable model package: {path.name}") from exc


def _resolve(reference: BuildFile, base: Path) -> Path:
    path = Path(reference.file).expanduser()
    return (path if path.is_absolute() else base / path).resolve()


def verify_build_manifest(
    manifest_path: Path, inventory: PackageInventory, dacpac_dir: Path,
) -> SqlBuildManifest:
    try:
        manifest = SqlBuildManifest.model_validate(json.loads(manifest_path.read_bytes()))
    except (ValidationError, ValueError, UnicodeError) as exc:
        raise BuildEvidenceError("Build manifest is invalid or does not certify a successful build.") from exc
    base = manifest_path.parent
    if Path(manifest.project.file).suffix.lower() != ".sqlproj":
        raise BuildEvidenceError("Build evidence must identify an SQL database project.")
    groups = [manifest.sources, manifest.references, manifest.dacpacs]
    for group in groups:
        paths = [_resolve(item, base) for item in group]
        if len(set(paths)) != len(paths):
            raise BuildEvidenceError("Build manifest contains duplicate input or output paths.")
    expected_sources = {item.path.resolve(): item.content_hash for item in inventory.sql_artifacts}
    sources = {_resolve(item, base): item.sha256 for item in manifest.sources}
    if sources != expected_sources:
        raise BuildEvidenceError("Build SQL sources do not match the current package.")
    actual_dacpacs = {path.resolve() for path in dacpac_dir.rglob("*.dacpac") if path.is_file()}
    declared_dacpacs = {_resolve(item, base) for item in manifest.dacpacs}
    if declared_dacpacs != actual_dacpacs:
        raise BuildEvidenceError("DACPAC directory does not match the certified build outputs.")
    for item in [manifest.project, *manifest.sources, *manifest.references, *manifest.dacpacs]:
        path = _resolve(item, base)
        if file_sha256(path) != item.sha256:
            raise BuildEvidenceError(f"Build input or output changed: {path.name}")
    for path in declared_dacpacs:
        check_dacpac(path)
    return manifest


def write_build_manifest(
    destination: Path, inventory: PackageInventory, project: Path,
    references: list[Path], dacpacs: list[Path], command: list[str], returncode: int,
) -> SqlBuildManifest:
    """Producer hook: call only after building an immutable source snapshot successfully."""
    if returncode != 0:
        raise BuildEvidenceError("An unsuccessful build cannot produce PASS evidence.")
    destination = destination.resolve()
    package = inventory.package.resolve()
    if destination == package or package in destination.parents:
        raise BuildEvidenceError("Build evidence must be stored outside the validated package.")
    if not inventory.matches_current():
        raise BuildEvidenceError("SQL package changed during the build.")
    if not dacpacs:
        raise BuildEvidenceError("A successful build must have DACPAC output.")
    parents = {path.resolve().parent for path in dacpacs}
    if len(parents) != 1:
        raise BuildEvidenceError("Build outputs must share one DACPAC directory.")

    def describe(path: Path) -> BuildFile:
        path = path.resolve()
        return BuildFile(file=str(path), sha256=file_sha256(path))

    manifest = SqlBuildManifest(
        format_version="1", build_id=uuid4().hex, status="PASS", returncode=0,
        command=command, project=describe(project),
        sources=[describe(item.path) for item in inventory.sql_artifacts],
        references=[describe(path) for path in references],
        dacpacs=[describe(path) for path in dacpacs],
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + "." + uuid4().hex + ".tmp")
    try:
        with temporary.open("x", encoding="utf-8") as handle:
            handle.write(manifest.model_dump_json(indent=2))
            handle.flush()
            os.fsync(handle.fileno())
        verify_build_manifest(temporary, inventory, next(iter(parents)))
        # Refuse to overwrite evidence from an earlier build.
        with destination.open("x", encoding="utf-8") as handle:
            handle.write(manifest.model_dump_json(indent=2))
            handle.flush()
            os.fsync(handle.fileno())
    finally:
        temporary.unlink(missing_ok=True)
    return manifest
