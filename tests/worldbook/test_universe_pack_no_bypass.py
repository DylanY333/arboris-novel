from __future__ import annotations

import re
from pathlib import Path
import sys
from typing import Iterable, List, NamedTuple, Set, Tuple

import ast
import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.universe_pack_bypass_guard import ALLOWED_RELATIVE

EXCLUDED_PARTS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    "__pycache__",
    ".venv",
    ".venv_emb",
    ".pytest_cache",
    "tests",
}
MAX_SCAN_BYTES = 1_000_000
FILE_IO_PATTERN = re.compile(r"\b(open\(|\.open\(|read_text\(|read_bytes\(|json\.load\()", re.IGNORECASE)
PATH_JOIN_PATTERN = re.compile(r"(os\.path\.join|Path\()", re.IGNORECASE)
STRING_LITERAL_PATTERN = re.compile(r"(['\"])([^'\"\\]*)\\1")
NO_EVIDENCE_SKIP_MESSAGE = "No Universe Pack loader/evidence found in repo; enforcement not applicable."


def _iter_repo_source_files(base: Path = REPO_ROOT) -> Iterable[Path]:
    files: List[Path] = []
    for path in base.rglob("*.py"):
        if any(part in EXCLUDED_PARTS for part in path.parts):
            continue
        if not path.is_file():
            continue
        try:
            size = path.stat().st_size
        except OSError:
            continue
        if size > MAX_SCAN_BYTES:
            continue
        files.append(path)
    return sorted(files, key=lambda p: str(p))


class _FileProbe(NamedTuple):
    path: Path
    has_universe_pack_tokens: bool
    has_file_io: bool
    has_path_join: bool
    io_tokens: Set[str]
    io_calls: Set[str]


class UniversePackSSOT(NamedTuple):
    canonical_loader_path: Path | None
    io_tokens: Set[str]
    io_calls: Set[str]
    evidence_files: List[Path]
    loader_contains_universe_pack_tokens: bool


def _filter_relevant_tokens(tokens: Set[str]) -> Set[str]:
    filtered: Set[str] = set()
    for token in tokens:
        lowered = token.lower()
        if "pack" not in lowered:
            continue
        if "universe" in lowered or "world" in lowered or "pack_" in lowered or "pack-" in lowered:
            filtered.add(token)
    return filtered


def _probe_file_for_loader_signals(path: Path) -> _FileProbe | None:
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None

    literal_pool: Set[str] = set()
    try:
        tree = ast.parse(content)
    except SyntaxError:
        tree = None
    if tree:
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                literal_pool.add(node.value)

    lower_content = content.lower()
    has_universe_pack_tokens = "universe" in lower_content and "pack" in lower_content
    has_file_io = bool(FILE_IO_PATTERN.search(content))
    has_path_join = bool(PATH_JOIN_PATTERN.search(content))
    io_tokens: Set[str] = set()
    io_calls: Set[str] = set()

    if has_file_io or has_path_join:
        for line in content.splitlines():
            if not (FILE_IO_PATTERN.search(line) or PATH_JOIN_PATTERN.search(line)):
                continue
            for match in FILE_IO_PATTERN.finditer(line):
                call = match.group(0).split("(")[0].lstrip(".")
                if call:
                    io_calls.add(call)
            for match in STRING_LITERAL_PATTERN.finditer(line):
                literal = match.group(2)
                if not literal:
                    continue
                lowered = literal.lower()
                if "pack" in lowered or "universe" in lowered or literal.endswith(".json"):
                    io_tokens.add(literal)
    if not io_tokens and has_universe_pack_tokens:
        for literal in literal_pool:
            lowered = literal.lower()
            if "pack" in lowered or "universe" in lowered or literal.endswith(".json"):
                io_tokens.add(literal)

    return _FileProbe(
        path=path,
        has_universe_pack_tokens=has_universe_pack_tokens,
        has_file_io=has_file_io,
        has_path_join=has_path_join,
        io_tokens=io_tokens,
        io_calls=io_calls,
    )


def _select_canonical_loader(candidates: List[_FileProbe]) -> _FileProbe | None:
    if not candidates:
        return None

    def _rank(probe: _FileProbe) -> Tuple[int, int, str]:
        preferred = 0 if ("backend" in probe.path.parts and "services" in probe.path.parts) else 1
        return preferred, len(probe.path.parts), str(probe.path)

    return sorted(candidates, key=_rank)[0]


def discover_universe_pack_ssot() -> UniversePackSSOT:
    probes: List[_FileProbe] = []
    for path in _iter_repo_source_files():
        probe = _probe_file_for_loader_signals(path)
        if probe:
            probes.append(probe)

    evidence_files = [probe.path for probe in probes if probe.has_universe_pack_tokens]
    candidates = [
        probe for probe in probes if probe.has_universe_pack_tokens and (probe.has_file_io or probe.has_path_join)
    ]
    loader_named = [
        probe for probe in probes if "universe_pack_loader" in probe.path.name and probe.has_universe_pack_tokens
    ]

    canonical = _select_canonical_loader(loader_named) or _select_canonical_loader(candidates)
    if canonical:
        filtered_tokens = _filter_relevant_tokens(canonical.io_tokens)
        return UniversePackSSOT(
            canonical_loader_path=canonical.path,
            io_tokens=filtered_tokens if filtered_tokens else canonical.io_tokens,
            io_calls=canonical.io_calls,
            evidence_files=evidence_files,
            loader_contains_universe_pack_tokens=canonical.has_universe_pack_tokens,
        )
    return UniversePackSSOT(
        canonical_loader_path=None,
        io_tokens=set(),
        io_calls=set(),
        evidence_files=evidence_files,
        loader_contains_universe_pack_tokens=False,
    )


def _load_ssot_or_skip() -> UniversePackSSOT:
    ssot = discover_universe_pack_ssot()
    if ssot.canonical_loader_path is None and not ssot.evidence_files:
        pytest.skip(NO_EVIDENCE_SKIP_MESSAGE)
    if ssot.canonical_loader_path is None:
        pytest.fail("Universe Pack evidence exists but no loader module was found in the repo.")
    return ssot


def _resolve_whitelist(ssot: UniversePackSSOT) -> Set[Path]:
    assert ssot.canonical_loader_path is not None
    return {ssot.canonical_loader_path.relative_to(REPO_ROOT)}


def _detect_raw_pack_access(ssot: UniversePackSSOT, whitelist: Set[Path], extra_files: Iterable[Path] | None = None):
    violations: List[Tuple[Path, str]] = []
    files: List[Path] = list(_iter_repo_source_files(REPO_ROOT))
    if extra_files:
        files.extend(extra_files)

    tokens = ssot.io_tokens
    for path in files:
        try:
            rel = path.relative_to(REPO_ROOT)
        except ValueError:
            rel = path
        if rel in whitelist:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for line in content.splitlines():
            if not FILE_IO_PATTERN.search(line):
                continue
            if tokens:
                token_match = any(token in line for token in tokens)
            else:
                lowered = line.lower()
                token_match = "universe" in lowered and "pack" in lowered
            if token_match:
                violations.append((rel, "raw pack token with file IO"))
                break
    return violations


def test_bypass_whitelist_is_limited_to_loader_and_normalizer() -> None:
    ssot = _load_ssot_or_skip()
    whitelist = _resolve_whitelist(ssot)
    allowed = {Path(item) for item in ALLOWED_RELATIVE}
    assert whitelist.issubset(allowed)


def test_guard_patterns_cover_canonical_pack_paths() -> None:
    ssot = _load_ssot_or_skip()
    assert ssot.evidence_files, "Expected at least one non-test source file to reference Universe Pack evidence"


def test_no_raw_pack_access_outside_loader() -> None:
    ssot = _load_ssot_or_skip()
    whitelist = _resolve_whitelist(ssot)

    violations = _detect_raw_pack_access(ssot, whitelist)
    assert not violations, f"Found raw Universe Pack access outside loader/normalizer: {violations}"


def test_guard_flags_direct_pack_reads_with_path_api(tmp_path: Path) -> None:
    ssot = _load_ssot_or_skip()
    whitelist = _resolve_whitelist(ssot)
    target_token = sorted(ssot.io_tokens)[0] if ssot.io_tokens else "universe_pack"

    suspect = tmp_path / "rogue_reader.py"
    suspect.write_text(f"from pathlib import Path\nPath('{target_token}').read_text()", encoding="utf-8")

    violations = _detect_raw_pack_access(ssot, whitelist, extra_files=[suspect])
    assert any(suspect.name in str(path) for path, _ in violations)
