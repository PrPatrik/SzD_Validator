"""Scan a package once and build normalized metadata for each artifact.

The inventory builder reads XML and SQL files, identifies artifact names, XML roots,
namespaces, and platform folders, and records parse failures. Later static checks use
this shared inventory instead of independently rediscovering the package contents.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET


ROOT_TO_NAMESPACE = {
    "BusinessObject": "http://effector.hu/schema/ns/businessobject",
    "DataDefinition": "http://effector.hu/schema/ns/datadefinition",
    "ComboDefinition": "http://effector.hu/schema/ns/combodefinition",
    "DisplayDefinition": "http://effector.hu/schema/ns/displaydefinition",
    "Form": "http://effector.hu/schema/ns/form",
    "Screen": "http://effector.hu/schema/ns/screen",
    "Component": "http://effector.hu/schema/ns/component",
    "Workflow": "http://effector.hu/schema/ns/workflow",
    "Fragment": "http://effector.hu/schema/ns/fragment",
    "FragmentList": "http://effector.hu/schema/ns/fragmentlist",
    "Profile": "http://effector.hu/schema/ns/profile",
    "Chart": "http://effector.hu/schema/ns/chart",
    "DocumentStoreSettings": "http://effector.hu/schema/ns/documentstoresettings",
    "MinorMenu": "http://effector.hu/schema/ns/minormenu",
    "LastVersions": "http://effector.hu/schema/ns/resourcehandler",
    "Workflows": "http://effector.hu/schema/ns/workflows",
}

ROOT_TO_PLATFORM_FOLDER = {
    "Form": "EditForm",
    "BusinessObject": "BusinessObject",
    "DataDefinition": "DataDefinition",
    "ComboDefinition": "ComboDefinition",
    "DisplayDefinition": "DisplayDefinition",
    "Screen": "Screen",
    "Component": "Component",
    "Workflow": "Workflow",
    "Fragment": "EditForm",
    "FragmentList": "FragmentList",
    "Profile": "Profile",
    "Chart": "Chart",
    "DocumentStoreSettings": "DocumentStoreSettings",
    "MinorMenu": "MinorMenu",
    "LastVersions": "ResourceHandler",
    "Workflows": "Workflows",
}

FILENAME_PREFIX_TO_ROOT = (
    ("BusinessObject", "BusinessObject"),
    ("DataDefinition", "DataDefinition"),
    ("ComboDefinition", "ComboDefinition"),
    ("DisplayDefinition", "DisplayDefinition"),
    ("EditForm", "Form"),
    ("Form", "Form"),
    ("FragmentList", "FragmentList"),
    ("Fragment", "Fragment"),
    ("Workflows", "Workflows"),
    ("Workflow", "Workflow"),
    ("Component", "Component"),
    ("Screen", "Screen"),
    ("Profile", "Profile"),
    ("Chart", "Chart"),
    ("DocumentStoreSettings", "DocumentStoreSettings"),
    ("MinorMenu", "MinorMenu"),
    ("ResourceHandler", "LastVersions"),
)


@dataclass(frozen=True)
class ArtifactInfo:
    name: str
    path: Path
    relative_path: str
    extension: str
    artifact_type: str
    size_bytes: int
    content_hash: str | None
    content: bytes = field(repr=False)
    root_type: str | None = None
    namespace: str | None = None
    platform_folder: str | None = None
    root: ET.Element | None = None
    parse_error: str | None = None
    read_error: str | None = None

    @property
    def resource_name(self) -> str:
        return self.name


@dataclass(frozen=True)
class PackageInventory:
    package: Path
    artifacts: tuple[ArtifactInfo, ...]
    package_hash: str

    @property
    def by_name(self) -> dict[str, tuple[ArtifactInfo, ...]]:
        grouped: dict[str, list[ArtifactInfo]] = {}
        for artifact in self.artifacts:
            grouped.setdefault(artifact.name, []).append(artifact)
        return {name: tuple(items) for name, items in grouped.items()}

    @property
    def xml_artifacts(self) -> tuple[ArtifactInfo, ...]:
        return tuple(item for item in self.artifacts if item.extension == ".xml")

    @property
    def sql_artifacts(self) -> tuple[ArtifactInfo, ...]:
        return tuple(item for item in self.artifacts if item.extension == ".sql")

    def matches_current(self) -> bool:
        return build_inventory(self.package).package_hash == self.package_hash


def expected_root_from_name(name: str) -> str | None:
    for prefix, root in FILENAME_PREFIX_TO_ROOT:
        if name.startswith(prefix):
            return root
    return None


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def namespace_of(tag: str) -> str:
    return tag[1:].split("}", 1)[0] if tag.startswith("{") else ""


def build_inventory(package_dir: str | Path) -> PackageInventory:
    package = Path(package_dir)
    artifacts: list[ArtifactInfo] = []
    for path in sorted(package.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".xml", ".sql"}:
            continue
        name = path.stem
        extension = path.suffix.lower()
        relative_path = path.relative_to(package).as_posix()
        try:
            content = path.read_bytes()
        except OSError as exc:
            artifacts.append(ArtifactInfo(
                name=name,
                path=path,
                relative_path=relative_path,
                extension=extension,
                artifact_type=extension.removeprefix("."),
                size_bytes=0,
                content_hash=None,
                content=b"",
                read_error=str(exc),
            ))
            continue
        content_hash = hashlib.sha256(content).hexdigest()
        if extension == ".sql":
            artifacts.append(ArtifactInfo(
                name=name,
                path=path,
                relative_path=relative_path,
                extension=extension,
                artifact_type="sql",
                size_bytes=len(content),
                content_hash=content_hash,
                content=content,
                platform_folder="SQL",
            ))
            continue
        try:
            root = ET.fromstring(content)
        except (ET.ParseError, LookupError, ValueError) as exc:
            artifacts.append(ArtifactInfo(
                name=name,
                path=path,
                relative_path=relative_path,
                extension=extension,
                artifact_type="xml",
                size_bytes=len(content),
                content_hash=content_hash,
                content=content,
                parse_error=str(exc),
            ))
            continue
        root_type = local_name(root.tag)
        artifacts.append(ArtifactInfo(
            name=name,
            path=path,
            relative_path=relative_path,
            extension=extension,
            artifact_type=root_type,
            size_bytes=len(content),
            content_hash=content_hash,
            content=content,
            root_type=root_type,
            namespace=namespace_of(root.tag),
            platform_folder=ROOT_TO_PLATFORM_FOLDER.get(root_type),
            root=root,
        ))
    manifest = "\n".join(
        f"{item.relative_path}\0{item.content_hash or 'unreadable:' + (item.read_error or '')}"
        for item in artifacts
    )
    package_hash = hashlib.sha256(manifest.encode("utf-8")).hexdigest()
    return PackageInventory(package=package, artifacts=tuple(artifacts), package_hash=package_hash)
