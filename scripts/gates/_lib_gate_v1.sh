#!/usr/bin/env bash
set -euo pipefail

# ============================================================
# Gate Lib v1 (ASCII-only, repo-local)
# SSOT inside this lib:
# - IGNORE_PATTERNS (cache/noise)
# - TAG_RULE: tag MUST resolve to HEAD commit (tag_commit == head)
# ============================================================

# Cache/noise ignore list SSOT (user-approved)
# NOTE: these are path patterns checked against git-status paths.
IGNORE_PATTERNS=(
  '^artifacts/'
  '^_git_reclone/'
  '/__pycache__/'
  '\.pyc$'
  '(^|/)\.DS_Store$'
)

die() { echo "FAIL: $*" >&2; exit 1; }

repo_root() {
  git rev-parse --show-toplevel
}

require_on_main() {
  test "$(git branch --show-current)" = "main" || die "not on main"
}

require_clean_repo() {
  local st
  st="$(git status --porcelain || true)"
  test -z "${st}" || { echo "${st}" >&2; die "repo not clean"; }
}

# List changed paths (tracked+untracked) from porcelain.
# Handles: "M file", "A file", "?? file", "R  old -> new" (takes last field).
list_changed_paths() {
  git status --porcelain | awk '{
    # For rename, last field is new path; for others, $2 is path.
    if ($1 ~ /^R/) { print $NF; }
    else { print $2; }
  }' | sed 's/^"//; s/"$//' | sort -u
}

# Filter out ignored cache/noise paths.
filter_ignored_paths() {
  local p
  while IFS= read -r p; do
    [[ -z "$p" ]] && continue
    local ignored=0
    for re in "${IGNORE_PATTERNS[@]}"; do
      if echo "$p" | rg -n --pcre2 "$re" >/dev/null 2>&1; then
        ignored=1
        break
      fi
    done
    [[ $ignored -eq 0 ]] && echo "$p"
  done
}

# Enforce allowed file list exactly (file-level).
# Usage: scope_guard_allow_exact allowed_file1 allowed_file2 ...
scope_guard_allow_exact() {
  local allowed=("$@")
  local changed
  changed="$(list_changed_paths | filter_ignored_paths || true)"

  echo "changed:"
  if [[ -z "${changed}" ]]; then
    echo "  (none)"
    return 0
  fi
  echo "${changed}" | sed 's/^/  - /'

  local bad=()
  while IFS= read -r f; do
    [[ -z "$f" ]] && continue
    local ok=0
    for a in "${allowed[@]}"; do
      [[ "$f" == "$a" ]] && ok=1 && break
    done
    [[ $ok -eq 0 ]] && bad+=("$f")
  done <<< "${changed}"

  if [[ ${#bad[@]} -ne 0 ]]; then
    echo "BAD: files outside scope detected:"
    printf "  - %s\n" "${bad[@]}"
    return 1
  fi
  echo "OK: scope clean"
  return 0
}

require_files_exist() {
  local f
  for f in "$@"; do
    [[ -f "$f" ]] || die "missing required file: $f"
    echo "OK: exists: $f"
  done
}

# Required token hits (rg). Each regex MUST hit at least once in given file(s).
rg_must_hit() {
  local pattern="$1"; shift
  local target="$1"; shift || true
  rg -n --pcre2 "$pattern" "$target" >/dev/null 2>&1 || die "required token missing: pattern=$pattern file=$target"
  rg -n --pcre2 "$pattern" "$target" | head -n 20
}

# Forbidden tokens in Python NON-COMMENT/NON-STRING code (avoids self-collide in docstrings/comments)
# Usage: py_forbidden_noncomment <file.py> <pcre_regex>
py_forbidden_noncomment() {
  local f="$1"
  local re="$2"
  python - <<'PY' "$f" "$re"
import io, re, sys, tokenize
path = sys.argv[1]
pattern = re.compile(sys.argv[2])
src = open(path, "r", encoding="utf-8").read()
out = []
try:
  for tok in tokenize.generate_tokens(io.StringIO(src).readline):
    ttype, tstr, _, _, _ = tok
    if ttype in (tokenize.COMMENT, tokenize.STRING):
      continue
    out.append(tstr)
except tokenize.TokenError:
  # If tokenize fails, treat as failure at caller level (py_compile should catch too)
  pass
code = " ".join(out)
m = pattern.search(code)
if m:
  print(f"FAIL: forbidden token in non-comment code: {m.group(0)}")
  sys.exit(1)
print("OK: forbidden tokens 0 hits (non-comment/non-string)")
sys.exit(0)
PY
}

# Tag rule SSOT: tag MUST resolve to HEAD commit (tag_commit == head)
assert_tag_points_to_head() {
  local tag="$1"
  local head tag_commit
  head="$(git rev-parse --short HEAD)"
  tag_commit="$(git rev-parse --short "refs/tags/${tag}^{}")"
  if [[ "$head" != "$tag_commit" ]]; then
    echo "head=${head}"
    echo "tag_commit=${tag_commit}"
    die "tag does not point to HEAD: ${tag}"
  fi
  echo "OK: tag points to HEAD: ${tag}"
}
