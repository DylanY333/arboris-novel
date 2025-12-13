from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

"""
Spec Basis (NS-SYS-906):
- Spec: openspec/specs/system/writing_knowledge_library_spec.md
- Delta: openspec/specs/system/writing_knowledge_library_spec.md heading "Delta Notes — Importer v1 Implementation Contract"
- Delta2: openspec/specs/system/writing_knowledge_library_spec.md heading "Delta v2 — Importer Contract v1 (Unblock Impl)"
- Error Contract: openspec/specs/system/writing_knowledge_library_spec.md heading "Error Reporting Contract (No Schema Change)"
"""


@dataclass
class ImportRecord:
    # Error Contract Source: openspec/specs/system/writing_knowledge_library_spec.md heading "Error Reporting Contract (No Schema Change)" under "Delta v2 — Importer Contract v1 (Unblock Impl)"
    code: str
    severity: str
    path: str
    entry_id: Optional[str]
    message: str
    hint: Optional[str] = None


@dataclass
class KnowledgeEntry:
    id: str
    type: str
    usage_tags: List[str]
    pattern_features: List[str]
    writing_moves: List[str]
    guardrails: List[str]
    guardrails_refs: List[str]
    source_refs: List[str]


@dataclass
class ImportResult:
    entries: List[KnowledgeEntry]
    errors: List[ImportRecord]
    warnings: List[ImportRecord]


def _is_hidden_or_temp(name: str) -> bool:
    return name.startswith(".") or name.startswith("~") or name.endswith("~") or name.endswith(".tmp")


def _build_entry_id(root: Path, file_path: Path) -> str:
    relative = file_path.relative_to(root)
    return relative.with_suffix("").as_posix().lower()


def parse_knowledge_folder(root_path: str | Path) -> List[KnowledgeEntry]:
    """Phase 1 minimal importer: deterministic traversal."""
    root = Path(root_path)
    entries: List[KnowledgeEntry] = []

    if not root.exists() or not root.is_dir():
        return entries

    for entry_type in sorted(WritingKnowledgeImporter.ALLOWED_TYPES):
        type_dir = root / entry_type
        if not type_dir.is_dir():
            continue

        for file_path in sorted(type_dir.iterdir(), key=lambda p: p.name):
            if not file_path.is_file():
                continue
            if _is_hidden_or_temp(file_path.name):
                continue
            if file_path.suffix.lower() not in WritingKnowledgeImporter.ALLOWED_EXTENSIONS:
                continue

            usage_tags = sorted([entry_type])

            entries.append(
                KnowledgeEntry(
                    id=_build_entry_id(root, file_path),
                    type=entry_type,
                    usage_tags=usage_tags,
                    pattern_features=[],
                    writing_moves=[],
                    guardrails=[],
                    guardrails_refs=[],
                    source_refs=[],
                )
            )

    entries.sort(key=lambda entry: entry.id)
    return entries


class WritingKnowledgeImporter:
    """Importer v1 for canonical writing knowledge library (NS-SYS-906)."""

    ALLOWED_TYPES = {"outline", "scene", "revision", "technique", "knowhow"}
    ALLOWED_EXTENSIONS = {".md", ".txt"}
    BANNED_GUARDRAIL_TOKENS = [
        "plagiar",
        "copyright",
        "dmca",
        "underage",
        "minor",
        "child",
        "csam",
        "explicit sex",
        "terrorism",
        "hate speech",
        "incite violence",
        "self-harm encouragement",
    ]
    MAX_FILE_BYTES = 256 * 1024

    def __init__(self, repo_root: Optional[Path] = None):
        root = Path(repo_root) if repo_root else Path(__file__).resolve().parents[4]
        self.repo_root = root
        self.knowledge_root = root / "knowledge"
        self.errors: List[ImportRecord] = []
        self.warnings: List[ImportRecord] = []

    def import_library(self) -> ImportResult:
        """Run deterministic import; returns empty entries when any error occurs."""
        self.errors = []
        self.warnings = []

        if not self.knowledge_root.exists() or not self.knowledge_root.is_dir():
            self._add_error(
                code="layout/missing-root",
                path="knowledge",
                entry_id=None,
                message="knowledge/ root folder is missing or not a directory",
                hint="Create knowledge/ with outline/ scene/ revision/ technique/ knowhow/ subfolders.",
            )
            return ImportResult(entries=[], errors=self._sorted_errors(), warnings=self._sorted_warnings())

        manifest, manifest_error = self._load_manifest()
        if manifest_error:
            return ImportResult(entries=[], errors=self._sorted_errors(), warnings=self._sorted_warnings())

        files, scan_error = self._collect_files()
        if scan_error:
            return ImportResult(entries=[], errors=self._sorted_errors(), warnings=self._sorted_warnings())

        entries: List[KnowledgeEntry] = []
        seen_ids: Dict[str, str] = {}

        for file_info in files:
            manifest_entry = manifest.get(file_info["relative"])
            entry = self._process_file(file_info, manifest_entry, seen_ids)
            if entry is None:
                continue
            entries.append(entry)

        entries.sort(key=lambda e: e.id)
        return ImportResult(entries=entries, errors=self._sorted_errors(), warnings=self._sorted_warnings())

    def _collect_files(self) -> Tuple[List[Dict[str, Any]], bool]:
        files: List[Dict[str, Any]] = []
        seen_slug: set[Tuple[str, str]] = set()

        for child in sorted(self.knowledge_root.iterdir(), key=lambda p: p.name):
            if child.is_dir():
                if child.name not in self.ALLOWED_TYPES:
                    self._add_error(
                        code="layout/unsupported-folder",
                        path=self._rel(child),
                        entry_id=None,
                        message=f"Unsupported folder under knowledge/: {child.name}",
                        hint="Only outline/, scene/, revision/, technique/, knowhow/ are allowed.",
                    )
                    continue
            elif child.is_file():
                if child.name == "knowledge_index.json":
                    continue
                if self._is_hidden_or_temp(child.name):
                    self._add_warning(
                        code="skip/non-entry",
                        path=self._rel(child),
                        entry_id=None,
                        message="Skipping non-entry file at knowledge/ root",
                        hint="Only knowledge_index.json is allowed at knowledge/ root.",
                    )
                    continue
                self._add_error(
                    code="format/unsupported-extension",
                    path=self._rel(child),
                    entry_id=None,
                    message="Unsupported file at knowledge/ root; only manifest is allowed",
                    hint="Remove files not part of the canonical layout.",
                )
                continue

        for entry_type in sorted(self.ALLOWED_TYPES):
            type_dir = self.knowledge_root / entry_type
            if not type_dir.exists():
                continue
            for child in sorted(type_dir.iterdir(), key=lambda p: p.name):
                if child.is_dir():
                    self._add_error(
                        code="layout/unsupported-folder",
                        path=self._rel(child),
                        entry_id=None,
                        message="Nested folders are not allowed under knowledge/<type>/",
                        hint="Place entries directly inside the type folder.",
                    )
                    continue
                name = child.name
                rel_path = child.relative_to(self.knowledge_root).as_posix()
                if self._is_hidden_or_temp(name):
                    self._add_warning(
                        code="skip/non-entry",
                        path=self._rel(child),
                        entry_id=None,
                        message="Skipping hidden or temporary file",
                        hint="Only .md or .txt entry files are ingested.",
                    )
                    continue
                slug = child.stem
                if slug.endswith("-draft"):
                    self._add_warning(
                        code="skip/draft",
                        path=self._rel(child),
                        entry_id=None,
                        message="Draft entries are skipped",
                        hint="Remove -draft suffix to ingest.",
                    )
                    continue
                if child.suffix.lower() not in self.ALLOWED_EXTENSIONS:
                    self._add_error(
                        code="format/unsupported-extension",
                        path=self._rel(child),
                        entry_id=None,
                        message="Unsupported file extension; only .md or .txt are allowed",
                        hint="Convert entry files to .md or .txt.",
                    )
                    continue
                if not re.fullmatch(r"[a-z0-9-]+", slug):
                    self._add_error(
                        code="layout/invalid-slug",
                        path=self._rel(child),
                        entry_id=None,
                        message="Entry filename must be lower-kebab matching [a-z0-9-]+",
                        hint="Rename file to a lower-kebab slug without spaces or underscores.",
                    )
                    continue

                slug_key = (entry_type, slug)
                if slug_key in seen_slug:
                    self._add_error(
                        code="layout/duplicate-path",
                        path=self._rel(child),
                        entry_id=None,
                        message="Duplicate entry path detected for slug within the same folder",
                        hint="Ensure only one file per slug (no parallel .md/.txt).",
                    )
                    continue
                seen_slug.add(slug_key)

                files.append(
                    {
                        "path": child,
                        "relative": rel_path,
                        "folder": entry_type,
                        "slug": slug,
                        "extension": child.suffix.lower(),
                    }
                )

        files.sort(key=lambda f: f["relative"])
        return files, False

    def _load_manifest(self) -> Tuple[Dict[str, Dict[str, Any]], bool]:
        manifest_path = self.knowledge_root / "knowledge_index.json"
        if not manifest_path.exists():
            return {}, False

        try:
            raw = manifest_path.read_text(encoding="utf-8")
            manifest_data = json.loads(raw or "[]")
        except Exception:
            self._add_error(
                code="manifest/schema-invalid",
                path=self._rel(manifest_path),
                entry_id=None,
                message="Manifest is unreadable or invalid JSON",
                hint="Ensure knowledge_index.json is UTF-8 JSON array.",
            )
            return {}, True

        if not isinstance(manifest_data, list):
            self._add_error(
                code="manifest/schema-invalid",
                path=self._rel(manifest_path),
                entry_id=None,
                message="Manifest must be a JSON array of objects",
                hint="Wrap manifest records in a top-level array.",
            )
            return {}, True

        manifest: Dict[str, Dict[str, Any]] = {}
        for idx, entry in enumerate(manifest_data):
            if not isinstance(entry, dict):
                self._add_error(
                    code="manifest/schema-invalid",
                    path=self._rel(manifest_path),
                    entry_id=None,
                    message=f"Manifest record {idx} is not an object",
                    hint="Each manifest record must contain id, type, path, usage_tags, guardrails_refs.",
                )
                return {}, True

            expected_fields = {"id", "type", "path", "usage_tags", "guardrails_refs"}
            extra_fields = set(entry.keys()) - expected_fields
            missing_fields = expected_fields - set(entry.keys())
            if missing_fields or extra_fields:
                self._add_error(
                    code="manifest/schema-invalid",
                    path=self._rel(manifest_path),
                    entry_id=None,
                    message="Manifest records must include only id, type, path, usage_tags, guardrails_refs",
                    hint="Remove extra fields and ensure required fields exist.",
                )
                return {}, True

            raw_type = entry.get("type")
            raw_path = entry.get("path")
            if raw_type not in self.ALLOWED_TYPES or not isinstance(raw_path, str):
                self._add_error(
                    code="manifest/schema-invalid",
                    path=self._rel(manifest_path),
                    entry_id=None,
                    message="Manifest record has invalid type or path",
                    hint="type must be outline|scene|revision|technique|knowhow; path must be a string.",
                )
                return {}, True

            normalized_path = self._normalize_path(raw_path)
            path_parts = normalized_path.split("/")
            if len(path_parts) != 2:
                self._add_error(
                    code="manifest/schema-invalid",
                    path=self._rel(manifest_path),
                    entry_id=None,
                    message="Manifest path must be relative to knowledge/ with format <type>/<slug>.ext",
                    hint="Do not include nested folders or absolute paths.",
                )
                return {}, True

            folder_name = path_parts[0]
            filename = path_parts[1]
            slug = Path(filename).stem
            extension = Path(filename).suffix.lower()

            if folder_name != raw_type or folder_name not in self.ALLOWED_TYPES:
                self._add_error(
                    code="entry/type-mismatch",
                    path=self._rel(manifest_path),
                    entry_id=None,
                    message=f"Manifest type {raw_type} does not match path folder {folder_name}",
                    hint="Align manifest type with the path folder.",
                )
                return {}, True

            if extension not in self.ALLOWED_EXTENSIONS or not re.fullmatch(r"[a-z0-9-]+", slug):
                self._add_error(
                    code="manifest/schema-invalid",
                    path=self._rel(manifest_path),
                    entry_id=None,
                    message="Manifest path uses unsupported extension or invalid slug",
                    hint="Use .md or .txt and lower-kebab slugs.",
                )
                return {}, True

            usage_tags = entry.get("usage_tags")
            guardrails_refs = entry.get("guardrails_refs")
            if not isinstance(usage_tags, list) or not all(isinstance(v, str) for v in usage_tags):
                self._add_error(
                    code="manifest/schema-invalid",
                    path=self._rel(manifest_path),
                    entry_id=None,
                    message="Manifest usage_tags must be an array of strings",
                    hint="Provide usage_tags as a string array.",
                )
                return {}, True

            if not isinstance(guardrails_refs, list) or not all(isinstance(v, str) for v in guardrails_refs):
                self._add_error(
                    code="manifest/schema-invalid",
                    path=self._rel(manifest_path),
                    entry_id=None,
                    message="Manifest guardrails_refs must be an array of strings",
                    hint="Provide guardrails_refs as a string array.",
                )
                return {}, True

            entry_id = entry.get("id")
            if not isinstance(entry_id, str):
                self._add_error(
                    code="manifest/schema-invalid",
                    path=self._rel(manifest_path),
                    entry_id=None,
                    message="Manifest id must be a string",
                    hint="Provide a string id per manifest record.",
                )
                return {}, True

            normalized_rel = f"{folder_name}/{filename}"
            if normalized_rel in manifest:
                self._add_error(
                    code="manifest/schema-invalid",
                    path=self._rel(manifest_path),
                    entry_id=None,
                    message=f"Duplicate manifest path detected: {normalized_rel}",
                    hint="Ensure each path appears once in manifest.",
                )
                return {}, True

            manifest[normalized_rel] = {
                "id": entry_id,
                "type": raw_type,
                "usage_tags": usage_tags,
                "guardrails_refs": guardrails_refs,
            }

        return manifest, False

    def _process_file(
        self,
        file_info: Dict[str, Any],
        manifest_entry: Optional[Dict[str, Any]],
        seen_ids: Dict[str, str],
    ) -> Optional[KnowledgeEntry]:
        path = file_info["path"]
        relative = file_info["relative"]
        folder = file_info["folder"]
        slug = file_info["slug"]
        extension = file_info["extension"]

        if path.stat().st_size > self.MAX_FILE_BYTES:
            self._add_error(
                code="entry/file-too-large",
                path=self._rel(path),
                entry_id=None,
                message="Entry file exceeds 256 KiB limit",
                hint="Reduce file size before importing.",
            )
            return None

        try:
            raw_text = path.read_text(encoding="utf-8")
        except Exception:
            self._add_error(
                code="io/read-error",
                path=self._rel(path),
                entry_id=None,
                message="Failed to read entry file",
                hint="Verify file permissions and encoding.",
            )
            return None

        frontmatter: Dict[str, Any] = {}
        body_text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
        if extension == ".md":
            frontmatter, body_text, fm_error = self._extract_frontmatter(body_text, self._rel(path))
            if fm_error:
                return None

        resolved_type = manifest_entry["type"] if manifest_entry else folder
        if manifest_entry and manifest_entry["type"] != folder:
            self._add_error(
                code="entry/type-mismatch",
                path=self._rel(path),
                entry_id=None,
                message="Manifest type does not match folder name",
                hint="Align manifest type with folder path.",
            )
            return None

        raw_id = manifest_entry["id"] if manifest_entry else frontmatter.get("id", slug)
        normalized_id = self._normalize_id(raw_id)
        if not normalized_id:
            self._add_error(
                code="entry/invalid-id",
                path=self._rel(path),
                entry_id=None,
                message="Entry id could not be resolved",
                hint="Provide id in manifest or frontmatter or use a valid filename slug.",
            )
            return None

        if normalized_id in seen_ids:
            self._add_error(
                code="entry/duplicate-id",
                path=self._rel(path),
                entry_id=normalized_id,
                message=f"Duplicate entry id detected (also in {seen_ids[normalized_id]})",
                hint="Ensure all entries have unique ids.",
            )
            return None
        seen_ids[normalized_id] = self._rel(path)

        usage_tags = [folder]
        if manifest_entry:
            usage_tags.extend(manifest_entry.get("usage_tags", []))
            guardrail_refs_manifest = manifest_entry.get("guardrails_refs", [])
        else:
            guardrail_refs_manifest = []

        usage_tags.extend(frontmatter.get("usage_tags", []))
        guardrails_refs = list(guardrail_refs_manifest)
        guardrails_refs.extend(frontmatter.get("guardrails_refs", []))

        sections, annotations = self._parse_sections(body_text)

        pattern_features = self._normalize_list(sections["pattern_features"])
        writing_moves = self._normalize_list(sections["writing_moves"])
        guardrails = self._normalize_list(sections["guardrails"])
        usage_tags = self._normalize_list(usage_tags)
        guardrails_refs = self._normalize_list(guardrails_refs)

        if not (pattern_features or writing_moves or guardrails):
            self._add_warning(
                code="skip/empty-entry",
                path=self._rel(path),
                entry_id=normalized_id,
                message="Entry has no sections or content; skipping",
                hint="Add Pattern Features:, Writing Moves:, or Guardrails: content.",
            )
            return None

        # Highest-priority annotation per file
        if annotations.get("unknown_section"):
            self._add_warning(
                code="annotate/unknown-section",
                path=self._rel(path),
                entry_id=normalized_id,
                message="File contains unrecognized section headers; ignored during import",
                hint="Use Pattern Features:, Writing Moves:, or Guardrails: labels.",
            )
        elif annotations.get("unlabeled_prose"):
            self._add_warning(
                code="annotate/unlabeled-prose",
                path=self._rel(path),
                entry_id=normalized_id,
                message="Unlabeled prose folded into writing_moves",
                hint="Add explicit Writing Moves: section to avoid warnings.",
            )

        guardrail_violation = self._detect_guardrail_violation(guardrails, guardrails_refs)
        if guardrail_violation:
            offending, token = guardrail_violation
            self._add_error(
                code="guardrail/banned-token",
                path=self._rel(path),
                entry_id=normalized_id,
                message=f"Guardrail contains banned token '{token}': {offending}",
                hint="Remove prohibited guardrail content.",
            )
            return None

        source_refs = self._build_source_refs(relative, pattern_features, writing_moves, guardrails)

        entry = KnowledgeEntry(
            id=normalized_id,
            type=self._normalize_string(resolved_type),
            usage_tags=usage_tags,
            pattern_features=pattern_features,
            writing_moves=writing_moves,
            guardrails=guardrails,
            guardrails_refs=guardrails_refs,
            source_refs=source_refs,
        )
        return entry

    def _extract_frontmatter(self, text: str, rel_path: str) -> Tuple[Dict[str, Any], str, bool]:
        if not text.startswith("---\n"):
            return {}, text, False

        closing_index = text.find("\n---", 4)
        if closing_index == -1:
            self._add_error(
                code="entry/frontmatter-invalid",
                path=rel_path,
                entry_id=None,
                message="Frontmatter not closed with ---",
                hint="Ensure YAML frontmatter is bounded by --- markers.",
            )
            return {}, text, True

        fm_block = text[4:closing_index]
        body = text[closing_index + 4 :]

        parsed = self._parse_frontmatter_block(fm_block, rel_path)
        if parsed is None:
            return {}, text, True

        return parsed, body, False

    def _parse_frontmatter_block(self, block: str, rel_path: str) -> Optional[Dict[str, Any]]:
        data: Dict[str, Any] = {}
        current_key: Optional[str] = None

        for line in block.split("\n"):
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("#"):
                continue
            if stripped.startswith("- ") and current_key:
                data.setdefault(current_key, [])
                data[current_key].append(stripped[2:].strip())
                continue

            match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", stripped)
            if not match:
                self._add_error(
                    code="entry/frontmatter-invalid",
                    path=rel_path,
                    entry_id=None,
                    message="Frontmatter line is not key: value",
                    hint="Only id, usage_tags, guardrails_refs are supported.",
                )
                return None

            key, value = match.group(1), match.group(2)
            current_key = key

            if value.startswith("[") and value.endswith("]"):
                items = [item.strip() for item in value[1:-1].split(",") if item.strip()]
                data[key] = items
            elif value:
                data[key] = value.strip()
            else:
                data[key] = []

        allowed_keys = {"id", "usage_tags", "guardrails_refs"}
        for key in list(data.keys()):
            if key not in allowed_keys:
                data.pop(key)

        if "id" in data and not isinstance(data["id"], str):
            self._add_error(
                code="entry/frontmatter-invalid",
                path=rel_path,
                entry_id=None,
                message="Frontmatter id must be a string",
                hint="Set id to a string in frontmatter.",
            )
            return None

        for key in ("usage_tags", "guardrails_refs"):
            if key in data and not (isinstance(data[key], list) and all(isinstance(v, str) for v in data[key])):
                self._add_error(
                    code="entry/frontmatter-invalid",
                    path=rel_path,
                    entry_id=None,
                    message=f"Frontmatter {key} must be a list of strings",
                    hint="Use YAML arrays for usage_tags and guardrails_refs.",
                )
                return None

        return data

    def _parse_sections(self, text: str) -> Tuple[Dict[str, List[str]], Dict[str, bool]]:
        sections = {"pattern_features": [], "writing_moves": [], "guardrails": []}
        annotations = {"unlabeled_prose": False, "unknown_section": False}

        current_section: Optional[str] = None
        unlabeled_lines: List[str] = []
        lines = text.split("\n")
        skip_unknown = False

        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue

            label_section = self._detect_section_label(stripped.lower())
            if label_section:
                current_section = label_section
                skip_unknown = False
                continue

            if stripped.startswith("##"):
                annotations["unknown_section"] = True
                current_section = None
                skip_unknown = True
                continue

            if re.match(r"^[A-Za-z].*:$", stripped) and not label_section:
                annotations["unknown_section"] = True
                current_section = None
                skip_unknown = True
                continue

            if skip_unknown:
                continue

            target = current_section
            if target:
                cleaned = self._strip_list_prefix(stripped)
                if cleaned:
                    sections[target].append(cleaned)
            else:
                unlabeled_lines.append(stripped)

        if unlabeled_lines:
            prose = " ".join(unlabeled_lines).strip()
            if prose:
                sections["writing_moves"].append(prose)
                annotations["unlabeled_prose"] = True

        return sections, annotations

    def _detect_section_label(self, lower_line: str) -> Optional[str]:
        if lower_line.startswith("pattern features:") or lower_line in {"## pattern features", "## pattern features:"}:
            return "pattern_features"
        if lower_line.startswith("writing moves:") or lower_line in {"## writing moves", "## writing moves:"}:
            return "writing_moves"
        if lower_line.startswith("guardrails:") or lower_line in {"## guardrails", "## guardrails:"}:
            return "guardrails"
        return None

    def _strip_list_prefix(self, text: str) -> str:
        if text.startswith("- "):
            return text[2:].strip()
        if text.startswith("* "):
            return text[2:].strip()
        return text.strip()

    def _normalize_string(self, value: str) -> str:
        collapsed = re.sub(r"\s+", " ", value.strip().lower())
        return collapsed

    def _normalize_id(self, value: str) -> str:
        normalized = self._normalize_string(value)
        normalized = normalized.replace("_", "-").replace(" ", "-")
        normalized = re.sub(r"-+", "-", normalized)
        return normalized

    def _normalize_list(self, values: List[str]) -> List[str]:
        normalized = []
        for value in values:
            cleaned = self._normalize_string(value)
            if cleaned:
                normalized.append(cleaned)
        return sorted(set(normalized))

    def _detect_guardrail_violation(self, guardrails: List[str], guardrails_refs: List[str]) -> Optional[Tuple[str, str]]:
        for source in guardrails + guardrails_refs:
            for token in self.BANNED_GUARDRAIL_TOKENS:
                if token in source:
                    return source, token
        return None

    def _build_source_refs(
        self,
        relative: str,
        pattern_features: List[str],
        writing_moves: List[str],
        guardrails: List[str],
    ) -> List[str]:
        normalized_path = f"knowledge/{relative}"
        refs = {normalized_path}
        if pattern_features:
            refs.add(f"{normalized_path}#pattern-features")
        if writing_moves:
            refs.add(f"{normalized_path}#writing-moves")
        if guardrails:
            refs.add(f"{normalized_path}#guardrails")
        return sorted(refs)

    def _normalize_path(self, path: str) -> str:
        return Path(path).as_posix().lstrip("/")

    def _is_hidden_or_temp(self, name: str) -> bool:
        return name.startswith(".") or name.startswith("~") or name.endswith("~") or name.endswith(".tmp")

    def _rel(self, path: Path) -> str:
        try:
            return path.relative_to(self.repo_root).as_posix()
        except Exception:
            return path.as_posix()

    def _add_error(self, code: str, path: str, entry_id: Optional[str], message: str, hint: Optional[str] = None) -> None:
        self.errors.append(
            ImportRecord(
                code=code,
                severity="ERROR",
                path=path,
                entry_id=entry_id,
                message=message,
                hint=hint,
            )
        )

    def _add_warning(
        self, code: str, path: str, entry_id: Optional[str], message: str, hint: Optional[str] = None
    ) -> None:
        self.warnings.append(
            ImportRecord(
                code=code,
                severity="WARN",
                path=path,
                entry_id=entry_id,
                message=message,
                hint=hint,
            )
        )

    def _sorted_errors(self) -> List[ImportRecord]:
        return sorted(self.errors, key=lambda r: (r.path, r.entry_id or "", r.code))

    def _sorted_warnings(self) -> List[ImportRecord]:
        return sorted(self.warnings, key=lambda r: (r.path, r.entry_id or "", r.code))
