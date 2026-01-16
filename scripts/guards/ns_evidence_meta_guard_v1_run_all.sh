#!/usr/bin/env bash
set -euo pipefail

echo "=== NS-EVIDENCE-META-GUARD-v1 | RUN_ALL ==="
ROOT="$(git rev-parse --show-toplevel)"
echo "root=$ROOT"
cd "$ROOT"

# Non-blocking by default; set EVIDENCE_GUARD_BLOCK=1 to fail on gaps.
BLOCK="${EVIDENCE_GUARD_BLOCK:-0}"

SSOT="docs/contract/evidence_tag_policy_v1.md"
test -f "$SSOT" || { echo "FAIL: missing SSOT: $SSOT"; exit 2; }

# Read SSOT lines: ModuleKey: glob,glob...
# Return 0 if ANY matching tag exists, else 1.
tag_ok_for_module() {
  local module_key="$1"
  local line globs g tag

  line="$(rg -n "^${module_key}:" "$SSOT" 2>/dev/null | head -n 1 | sed -E 's/^[0-9]+://')"
  [[ -n "$line" ]] || return 1

  globs="$(echo "$line" | sed -E 's/^[^:]+:\s*//')"
  [[ -n "$globs" ]] || return 1

  IFS=',' read -r -a arr <<< "$globs"
  for g in "${arr[@]}"; do
    g="$(echo "$g" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')"
    [[ -n "$g" ]] || continue
    while IFS= read -r tag; do
      [[ -n "$tag" ]] || continue
      return 0
    done < <(git tag --list "$g" | sort)
  done
  return 1
}

# Guard existence: we treat "guard=yes" if any ns_* guard exists for that module family.
guard_exists() {
  local pattern="$1"
  find scripts/guards -maxdepth 1 -type f -name "$pattern" >/dev/null 2>&1
}

# Snapshot existence: reconciliation docs exist (module maps), plus optional append script.
snapshot_exists() {
  local doc="$1"
  test -f "$doc"
}

echo "--- evidence gaps ---"

# Module key SSOT names (must match SSOT left column exactly)
# For snapshots, we use reconciliation docs where present.
declare -a rows=(
  "Module1-Data|docs/module_maps/module1_data_reconciliation_v1.md|ns_rag_*"
  "Module2-Template|docs/module_maps/module2_template_reconciliation_v1.md|ns_rag_*"
  "Module3-Orchestrator|docs/module_maps/module3_orchestrator_reconciliation_v1.md|ns_rag_*"
  "Module4-StoryEngine|docs/module_maps/module4_storyengine_reconciliation_v1.md|ns_se_*"
  "Module5-Evaluator|docs/module_maps/module5_evaluator_reconciliation_v1.md|ns_eval_*"
  "Module6-PromptEngine|docs/module_maps/module6_promptengine_reconciliation_v1.md|ns_pe_*"
  "Module7-Character|docs/module_maps/module7_character_reconciliation_v1.md|ns_char_*"
  "Module8-Worldbook|docs/module_maps/module8_worldbook_reconciliation_v1.md|ns_wb_*"
  "Module9-Debug|docs/module_maps/module9_debug_reconciliation_v1.md|ns_rag_*"
  "Module10-DBQA|docs/module_maps/module10_dbqa_reconciliation_v1.md|ns_qa_db_*"
  "Module11-MultiChat|docs/module_maps/module11_multichat_reconciliation_v1.md|ns_sys_*"
  "Module12-WritingDesk|docs/module_maps/module12_writingdesk_reconciliation_v1.md|ns_ux_*"
)

fail_count=0

for r in "${rows[@]}"; do
  IFS='|' read -r mod doc gpat <<< "$r"

  tag="no"
  guard="no"
  snap="no"

  if tag_ok_for_module "$mod"; then tag="yes"; fi
  if guard_exists "$gpat"; then guard="yes"; fi
  if snapshot_exists "$doc"; then snap="yes"; fi

  # report only if any gap remains
  if [[ "$tag" != "yes" || "$guard" != "yes" || "$snap" != "yes" ]]; then
    echo "${mod} | tag=${tag} | guard=${guard} | snapshot=${snap}"
    ((fail_count+=1)) || true
  fi
done

if [[ "$fail_count" -eq 0 ]]; then
  echo "OK: no evidence gaps"
fi

# Governance regression guard: freeze_task must not invoke evidence_reply_pack.
if ! bash scripts/guards/ns_gov_freeze_task_no_reply_pack_v1_run_all.sh >/dev/null; then
  echo "FAIL: freeze_task regression guard failed"
  ((fail_count+=1)) || true
fi

echo
echo "--- policy sweep ---"
P2_VALIDATOR="scripts/guards/ns_ops_read_latest_p2_validator_v1_run_all.sh"
P3_VALIDATOR="scripts/guards/ns_ops_read_latest_p3_validator_v1_run_all.sh"
TAGMAP_VALIDATOR="scripts/guards/ns_ops_tag_to_module_mapping_validator_v1_run_all.sh"
NSUX200_VALIDATOR="scripts/guards/ns_ops_ns_ux_200_language_guard_v1_run_all.sh"
NSUX201_VALIDATOR="scripts/guards/ns_ops_ns_ux_201_validator_v1_run_all.sh"
NSUX202_VALIDATOR="scripts/guards/ns_ops_ns_ux_202_validator_v1_run_all.sh"
NSUX203_VALIDATOR="scripts/guards/ns_ops_ns_ux_203_validator_v1_run_all.sh"
MODTAG_VALIDATOR="scripts/guards/ns_ops_module_tag_coverage_validator_v1_run_all.sh"

if [[ ! -f "$P2_VALIDATOR" ]]; then
  echo "FAIL: missing validator guard: $P2_VALIDATOR"
  exit 2
fi
if [[ ! -f "$P3_VALIDATOR" ]]; then
  echo "FAIL: missing validator guard: $P3_VALIDATOR"
  exit 2
fi

if bash "$P2_VALIDATOR"; then
  echo "POLICY_SWEEP_P2=PASS"
else
  echo "POLICY_SWEEP_P2=FAIL"
fi

if bash "$P3_VALIDATOR"; then
  echo "POLICY_SWEEP_P3=PASS"
else
  echo "POLICY_SWEEP_P3=FAIL"
fi

echo
echo "=== TAG → MODULE MAPPING (OBSERVE) ==="
if [[ -x "$TAGMAP_VALIDATOR" ]]; then
  tagmap_out="$("$TAGMAP_VALIDATOR")"
  tagmap_exit=$?
  echo "$tagmap_out"
  unmapped_line="$(echo "$tagmap_out" | rg -m1 "^UNMAPPED_TAGS=" || true)"
  unmapped_count="${unmapped_line#UNMAPPED_TAGS=}"
  if [[ "$tagmap_exit" -ne 0 || -z "$unmapped_line" ]]; then
    echo "POLICY_TAGMAP=FAIL"
    echo "BLOCKED_BY_TAGMAP_UNMAPPED=1"
    exit 1
  fi
  if [[ "$unmapped_count" != "0" ]]; then
    echo "POLICY_TAGMAP=FAIL"
    echo "BLOCKED_BY_TAGMAP_UNMAPPED=1"
    exit 1
  fi
  echo "POLICY_TAGMAP=PASS"
else
  echo "POLICY_TAGMAP=FAIL"
  echo "WARN: missing TAGMAP guard runner"
fi

echo
echo "=== NS-UX-200 Language Boundary (OBSERVE) ==="
if [[ -x "$NSUX200_VALIDATOR" ]]; then
  if "$NSUX200_VALIDATOR"; then
    echo "POLICY_NSUX200=PASS"
  else
    echo "POLICY_NSUX200=FAIL"
  fi
else
  echo "POLICY_NSUX200=FAIL"
  echo "WARN: missing NSUX200 guard runner"
fi

echo
echo "=== NS-UX-201 Advice Granularity (OBSERVE) ==="
if [[ -x "$NSUX201_VALIDATOR" ]]; then
  if "$NSUX201_VALIDATOR"; then
    echo "POLICY_NSUX201=PASS"
  else
    echo "POLICY_NSUX201=FAIL"
  fi
else
  echo "POLICY_NSUX201=FAIL"
  echo "WARN: missing NSUX201 guard runner"
fi

echo
echo "=== NS-UX-202 Advice/Explain/Revision Boundary (BLOCKING) ==="
if [[ -x "$NSUX202_VALIDATOR" ]]; then
  if "$NSUX202_VALIDATOR"; then
    echo "POLICY_NSUX202=PASS"
  else
    echo "POLICY_NSUX202=FAIL"
    echo "BLOCKED_BY_NSUX202_GOVERNANCE"
    exit 1
  fi
else
  echo "POLICY_NSUX202=FAIL"
  echo "FAIL: missing NSUX202 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-203 Advice Exit Conditions (BLOCKING) ==="
if [[ -x "$NSUX203_VALIDATOR" ]]; then
  if "$NSUX203_VALIDATOR"; then
    echo "POLICY_NSUX203=PASS"
  else
    echo "POLICY_NSUX203=FAIL"
    echo "BLOCKED_BY_NSUX203_GOVERNANCE"
    exit 1
  fi
else
  echo "POLICY_NSUX203=FAIL"
  echo "FAIL: missing NSUX203 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-204 Advice Output Boundary (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_204_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_204_validator_v1_run_all.sh; then
    echo "POLICY_NSUX204=PASS"
  else
    echo "POLICY_NSUX204=FAIL"
    echo "BLOCKED_BY_NSUX204_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX204 guard runner"
  exit 1
fi

echo

echo
echo "=== NS-UX-205 Advice Granularity (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_205_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_205_validator_v1_run_all.sh; then
    echo "POLICY_NSUX205=PASS"
  else
    echo "POLICY_NSUX205=FAIL"
    echo "BLOCKED_BY_NSUX205_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX205 guard runner"
  exit 1
fi


echo
echo "=== NS-UX-206 Advice Accumulation (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_206_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_206_validator_v1_run_all.sh; then
    echo "POLICY_NSUX206=PASS"
  else
    echo "POLICY_NSUX206=FAIL"
    echo "BLOCKED_BY_NSUX206_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX206 guard runner"
  exit 1
fi


echo
echo "=== NS-UX-207 Revision Write Boundary (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_207_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_207_validator_v1_run_all.sh; then
    echo "POLICY_NSUX207=PASS"
  else
    echo "POLICY_NSUX207=FAIL"
    echo "BLOCKED_BY_NSUX207_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX207 guard runner"
  exit 1
fi


echo
echo "=== NS-UX-208 Implicit Action Boundary (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_208_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_208_validator_v1_run_all.sh; then
    echo "POLICY_NSUX208=PASS"
  else
    echo "POLICY_NSUX208=FAIL"
    echo "BLOCKED_BY_NSUX208_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX208 guard runner"
  exit 1
fi


echo
echo "=== NS-UX-209 Preview / Simulation Boundary (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_209_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_209_validator_v1_run_all.sh; then
    echo "POLICY_NSUX209=PASS"
  else
    echo "POLICY_NSUX209=FAIL"
    echo "BLOCKED_BY_NSUX209_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX209 guard runner"
  exit 1
fi


echo
echo "=== NS-UX-210 Multi-Option Steering (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_210_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_210_validator_v1_run_all.sh; then
    echo "POLICY_NSUX210=PASS"
  else
    echo "POLICY_NSUX210=FAIL"
    echo "BLOCKED_BY_NSUX210_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX210 guard runner"
  exit 1
fi


echo
echo "=== NS-UX-211 Author Override Boundary (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_211_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_211_validator_v1_run_all.sh; then
    echo "POLICY_NSUX211=PASS"
  else
    echo "POLICY_NSUX211=FAIL"
    echo "BLOCKED_BY_NSUX211_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX211 guard runner"
  exit 1
fi


echo
echo "=== NS-UX-212 Governance Exhaust Boundary (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_212_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_212_validator_v1_run_all.sh; then
    echo "POLICY_NSUX212=PASS"
  else
    echo "POLICY_NSUX212=FAIL"
    echo "BLOCKED_BY_NSUX212_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX212 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-213 Advice Trigger Boundary (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_213_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_213_validator_v1_run_all.sh; then
    echo "POLICY_NSUX213=PASS"
  else
    echo "POLICY_NSUX213=FAIL"
    echo "BLOCKED_BY_NSUX213_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX213 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-214 Advice Scope Boundary (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_214_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_214_validator_v1_run_all.sh; then
    echo "POLICY_NSUX214=PASS"
  else
    echo "POLICY_NSUX214=FAIL"
    echo "BLOCKED_BY_NSUX214_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX214 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-215 Advice Termination Boundary (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_215_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_215_validator_v1_run_all.sh; then
    echo "POLICY_NSUX215=PASS"
  else
    echo "POLICY_NSUX215=FAIL"
    echo "BLOCKED_BY_NSUX215_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX215 guard runner"
  exit 1
fi
echo
echo "=== NS-UX-216 Advice Entry Preconditions (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_216_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_216_validator_v1_run_all.sh; then
    echo "POLICY_NSUX216=PASS"
  else
    echo "POLICY_NSUX216=FAIL"
    echo "BLOCKED_BY_NSUX216_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX216 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-217 Advice Context Completeness (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_217_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_217_validator_v1_run_all.sh; then
    echo "POLICY_NSUX217=PASS"
  else
    echo "POLICY_NSUX217=FAIL"
    echo "BLOCKED_BY_NSUX217_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX217 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-218 Advice Mode Lock (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_218_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_218_validator_v1_run_all.sh; then
    echo "POLICY_NSUX218=PASS"
  else
    echo "POLICY_NSUX218=FAIL"
    echo "BLOCKED_BY_NSUX218_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX218 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-219 Advice Exhaust Declaration (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_219_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_219_validator_v1_run_all.sh; then
    echo "POLICY_NSUX219=PASS"
  else
    echo "POLICY_NSUX219=FAIL"
    echo "BLOCKED_BY_NSUX219_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX219 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-220 Advice Exit Safety (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_220_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_220_validator_v1_run_all.sh; then
    echo "POLICY_NSUX220=PASS"
  else
    echo "POLICY_NSUX220=FAIL"
    echo "BLOCKED_BY_NSUX220_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX220 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-221 Advice Structural Unit (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_221_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_221_validator_v1_run_all.sh; then
    echo "POLICY_NSUX221=PASS"
  else
    echo "POLICY_NSUX221=FAIL"
    echo "BLOCKED_BY_NSUX221_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX221 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-222 Advice Fragment Boundary (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_222_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_222_validator_v1_run_all.sh; then
    echo "POLICY_NSUX222=PASS"
  else
    echo "POLICY_NSUX222=FAIL"
    echo "BLOCKED_BY_NSUX222_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX222 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-223 Advice Reference Model (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_223_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_223_validator_v1_run_all.sh; then
    echo "POLICY_NSUX223=PASS"
  else
    echo "POLICY_NSUX223=FAIL"
    echo "BLOCKED_BY_NSUX223_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX223 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-224 Advice Scope Binding (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_224_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_224_validator_v1_run_all.sh; then
    echo "POLICY_NSUX224=PASS"
  else
    echo "POLICY_NSUX224=FAIL"
    echo "BLOCKED_BY_NSUX224_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX224 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-225 Accept/Reject Semantics (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_225_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_225_validator_v1_run_all.sh; then
    echo "POLICY_NSUX225=PASS"
  else
    echo "POLICY_NSUX225=FAIL"
    echo "BLOCKED_BY_NSUX225_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX225 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-226 Advice Application Trace (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_226_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_226_validator_v1_run_all.sh; then
    echo "POLICY_NSUX226=PASS"
  else
    echo "POLICY_NSUX226=FAIL"
    echo "BLOCKED_BY_NSUX226_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX226 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-227 Advice Drift Detection (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_227_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_227_validator_v1_run_all.sh; then
    echo "POLICY_NSUX227=PASS"
  else
    echo "POLICY_NSUX227=FAIL"
    echo "BLOCKED_BY_NSUX227_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX227 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-228 Advice Audit & Liability (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_228_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_228_validator_v1_run_all.sh; then
    echo "POLICY_NSUX228=PASS"
  else
    echo "POLICY_NSUX228=FAIL"
    echo "BLOCKED_BY_NSUX228_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX228 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-229 Author Action Replay (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_229_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_229_validator_v1_run_all.sh; then
    echo "POLICY_NSUX229=PASS"
  else
    echo "POLICY_NSUX229=FAIL"
    echo "BLOCKED_BY_NSUX229_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX229 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-230 Advice Replay (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_230_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_230_validator_v1_run_all.sh; then
    echo "POLICY_NSUX230=PASS"
  else
    echo "POLICY_NSUX230=FAIL"
    echo "BLOCKED_BY_NSUX230_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX230 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-231 Advice Accumulation (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_231_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_231_validator_v1_run_all.sh; then
    echo "POLICY_NSUX231=PASS"
  else
    echo "POLICY_NSUX231=FAIL"
    echo "BLOCKED_BY_NSUX231_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX231 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-232 Advice Layering (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_232_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_232_validator_v1_run_all.sh; then
    echo "POLICY_NSUX232=PASS"
  else
    echo "POLICY_NSUX232=FAIL"
    echo "BLOCKED_BY_NSUX232_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX232 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-233 Automatic Advice Trigger (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_233_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_233_validator_v1_run_all.sh; then
    echo "POLICY_NSUX233=PASS"
  else
    echo "POLICY_NSUX233=FAIL"
    echo "BLOCKED_BY_NSUX233_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX233 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-234 Conditional Auto Advice (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_234_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_234_validator_v1_run_all.sh; then
    echo "POLICY_NSUX234=PASS"
  else
    echo "POLICY_NSUX234=FAIL"
    echo "BLOCKED_BY_NSUX234_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX234 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-235 Advice Importance Ranking (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_235_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_235_validator_v1_run_all.sh; then
    echo "POLICY_NSUX235=PASS"
  else
    echo "POLICY_NSUX235=FAIL"
    echo "BLOCKED_BY_NSUX235_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX235 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-236 Advice Priority Resolution (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_236_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_236_validator_v1_run_all.sh; then
    echo "POLICY_NSUX236=PASS"
  else
    echo "POLICY_NSUX236=FAIL"
    echo "BLOCKED_BY_NSUX236_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX236 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-237 Author-Requested Termination (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_237_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_237_validator_v1_run_all.sh; then
    echo "POLICY_NSUX237=PASS"
  else
    echo "POLICY_NSUX237=FAIL"
    echo "BLOCKED_BY_NSUX237_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX237 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-238 System-Judged Termination (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_238_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_238_validator_v1_run_all.sh; then
    echo "POLICY_NSUX238=PASS"
  else
    echo "POLICY_NSUX238=FAIL"
    echo "BLOCKED_BY_NSUX238_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX238 guard runner"
  exit 1
fi

echo
echo "=== NS-UX-239 Advice Self-Justification (BLOCKING) ==="
if [[ -x scripts/guards/ns_ops_ns_ux_239_validator_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_ns_ux_239_validator_v1_run_all.sh; then
    echo "POLICY_NSUX239=PASS"
  else
    echo "POLICY_NSUX239=FAIL"
    echo "BLOCKED_BY_NSUX239_GOVERNANCE=1"
    exit 1
  fi
else
  echo "FAIL: missing NSUX239 guard runner"
  exit 1
fi

echo

echo
echo "=== P4 Phase 4 Wiring (BLOCKING) ==="

# Gate core
if [[ -x scripts/guards/ns_ops_p4_author_visible_gate_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_p4_author_visible_gate_v1_run_all.sh; then
    echo "POLICY_P4_WIRING_GATE=PASS"
  else
    echo "POLICY_P4_WIRING_GATE=FAIL"
    echo "BLOCKED_BY_P4_WIRING_GATE=1"
    exit 1
  fi
else
  echo "POLICY_P4_WIRING_GATE=MISSING"
  echo "BLOCKED_BY_P4_WIRING_GATE=1"
  exit 1
fi

# WritingDesk
if [[ -x scripts/guards/ns_ops_p4_writingdesk_gate_smoke_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_p4_writingdesk_gate_smoke_v1_run_all.sh; then
    echo "POLICY_P4_WIRING_WRITINGDESK=PASS"
  else
    echo "POLICY_P4_WIRING_WRITINGDESK=FAIL"
    echo "BLOCKED_BY_P4_WIRING_WRITINGDESK=1"
    exit 1
  fi
else
  echo "POLICY_P4_WIRING_WRITINGDESK=MISSING"
  echo "BLOCKED_BY_P4_WIRING_WRITINGDESK=1"
  exit 1
fi

# Chat
if [[ -x scripts/guards/ns_ops_p4_chat_gate_smoke_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_p4_chat_gate_smoke_v1_run_all.sh; then
    echo "POLICY_P4_WIRING_CHAT=PASS"
  else
    echo "POLICY_P4_WIRING_CHAT=FAIL"
    echo "BLOCKED_BY_P4_WIRING_CHAT=1"
    exit 1
  fi
else
  echo "POLICY_P4_WIRING_CHAT=MISSING"
  echo "BLOCKED_BY_P4_WIRING_CHAT=1"
  exit 1
fi

# Explain/Debug
if [[ -x scripts/guards/ns_ops_p4_explain_gate_smoke_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_p4_explain_gate_smoke_v1_run_all.sh; then
    echo "POLICY_P4_WIRING_EXPLAIN=PASS"
  else
    echo "POLICY_P4_WIRING_EXPLAIN=FAIL"
    echo "BLOCKED_BY_P4_WIRING_EXPLAIN=1"
    exit 1
  fi
else
  echo "POLICY_P4_WIRING_EXPLAIN=MISSING"
  echo "BLOCKED_BY_P4_WIRING_EXPLAIN=1"
  exit 1
fi

# Voice
if [[ -x scripts/guards/ns_ops_p4_voice_gate_smoke_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_p4_voice_gate_smoke_v1_run_all.sh; then
    echo "POLICY_P4_WIRING_VOICE=PASS"
  else
    echo "POLICY_P4_WIRING_VOICE=FAIL"
    echo "BLOCKED_BY_P4_WIRING_VOICE=1"
    exit 1
  fi
else
  echo "POLICY_P4_WIRING_VOICE=MISSING"
  echo "BLOCKED_BY_P4_WIRING_VOICE=1"
  exit 1
fi

echo
echo "=== P5 Runtime Observe (OBSERVE) ==="
if [[ -x scripts/guards/ns_ops_p5_runtime_observe_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_p5_runtime_observe_v1_run_all.sh; then
    echo "POLICY_P5_RUNTIME_ADVICE=PASS"
  else
    echo "POLICY_P5_RUNTIME_ADVICE=FAIL"
    echo "NON-BLOCKING: POLICY_P5_RUNTIME_ADVICE guard failed"
  fi
else
  echo "POLICY_P5_RUNTIME_ADVICE=MISSING"
fi

echo
echo "=== P6 Feedback Observe (OBSERVE) ==="
if [[ -x scripts/guards/ns_ops_p6_feedback_observe_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_p6_feedback_observe_v1_run_all.sh; then
    echo "POLICY_P6_FEEDBACK_OBSERVE=PASS"
  else
    echo "POLICY_P6_FEEDBACK_OBSERVE=FAIL"
    echo "NON-BLOCKING: POLICY_P6_FEEDBACK_OBSERVE guard failed"
  fi
else
  echo "POLICY_P6_FEEDBACK_OBSERVE=MISSING"
fi

echo
echo "=== P6 Phase1 Observe (OBSERVE) ==="
if [[ -x scripts/guards/ns_ops_p6_phase1_observe_v1_run_all.sh ]]; then
  if scripts/guards/ns_ops_p6_phase1_observe_v1_run_all.sh; then
    echo "POLICY_P6_PHASE1_OBSERVE=PASS"
  else
    echo "POLICY_P6_PHASE1_OBSERVE=FAIL"
    echo "NON-BLOCKING: POLICY_P6_PHASE1_OBSERVE guard failed"
  fi
else
  echo "POLICY_P6_PHASE1_OBSERVE=MISSING"
fi

echo "=== MODULE ↔ TAG COVERAGE (OBSERVE) ==="
if [[ -x "$MODTAG_VALIDATOR" ]]; then
  modtag_out="$("$MODTAG_VALIDATOR")"
  modtag_exit=$?
  echo "$modtag_out"
  gap_line="$(echo "$modtag_out" | rg -m1 "^GAP_MODULES=" || true)"
  gap_count="${gap_line#GAP_MODULES=}"
  if [[ "$modtag_exit" -ne 0 || -z "$gap_line" ]]; then
    echo "POLICY_MODTAG=FAIL"
    echo "BLOCKED_BY_MODTAG_GAP=1"
    exit 1
  fi
  if [[ "$gap_count" != "0" ]]; then
    echo "POLICY_MODTAG=FAIL"
    echo "BLOCKED_BY_MODTAG_GAP=1"
    exit 1
  fi
  echo "POLICY_MODTAG=PASS"
else
  echo "POLICY_MODTAG=FAIL"
  echo "WARN: missing MODTAG guard runner"
fi

if [[ "$BLOCK" == "1" && "$fail_count" -ne 0 ]]; then
  echo "FAIL: evidence gaps found (blocking)"
  exit 1
fi

echo "NON-BLOCKING: evidence gaps reported"
exit 0
