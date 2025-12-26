#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

source scripts/gates/_lib_gate_v1.sh

TASK_ID="NS-UX-127-WritingDesk-PromptBlocks-Inspect-UI-v1"
PANEL="frontend/components/writingdesk/PromptBlocksInspectPanel.vue"
API="frontend/services/writingdesk/prompt_blocks_inspect_api.ts"
GUARD="scripts/guards/ns_ux_127_prompt_blocks_inspect_ui_v1_run_all.sh"

ALLOWED_1="$PANEL"
ALLOWED_2="$API"
ALLOWED_3="$GUARD"

INSPECT_BACKEND="backend/app/services/writingdesk/prompt_blocks_inspect_v1.py"
FULL_LOOP="backend/app/services/prompt_engine/e2e_full_loop_v1.py"

ESBUILD_BIN="frontend/node_modules/.bin/esbuild"

TMP_DIR="$(mktemp -d)"
API_OUT="$TMP_DIR/prompt_blocks_inspect_api.mjs"

cleanup() {
  rm -rf "$TMP_DIR"
}
trap cleanup EXIT

echo "=== ${TASK_ID} | RUN_ALL ==="
echo "root=$ROOT"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain || true

echo
echo "=== EVD-0 scope guard (tracked+untracked, file-level, ignore caches) ==="
scope_guard_allow_exact "$ALLOWED_1" "$ALLOWED_2" "$ALLOWED_3" || exit 1

echo
echo "=== EVD-1 deps existence ==="
test -f "$INSPECT_BACKEND" || die "missing: $INSPECT_BACKEND"
test -f "$FULL_LOOP" || die "missing: $FULL_LOOP"
test -x "$ESBUILD_BIN" || die "missing: $ESBUILD_BIN"
node -v >/dev/null 2>&1 || die "node not available"
echo "OK: deps exist"

echo
echo "=== EVD-2 API transpile (ts -> mjs) ==="
"$ESBUILD_BIN" "$API" --format=esm --platform=node --outfile="$API_OUT" --log-level=warning

echo
echo "=== EVD-3 UI render smoke ==="
API_OUT="$API_OUT" node --input-type=module - <<'NODE'
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const require = createRequire(pathToFileURL('frontend/'));
const { JSDOM } = require('jsdom');
const { parse, compileScript, compileTemplate, rewriteDefault } = require('@vue/compiler-sfc');

const panelPath = 'frontend/components/writingdesk/PromptBlocksInspectPanel.vue';
const apiUrl = pathToFileURL(process.env.API_OUT).href;
const frontendPkgUrl = pathToFileURL('frontend/package.json').href;

const sfcSource = readFileSync(panelPath, 'utf-8');
const { descriptor } = parse(sfcSource, { filename: panelPath });
if (!descriptor.template) {
  throw new Error('missing template');
}

const script = compileScript(descriptor, { id: 'ux127' });
let scriptCode = rewriteDefault(script.content, '__script');
scriptCode = scriptCode.replace('../../services/writingdesk/prompt_blocks_inspect_api', apiUrl);
scriptCode = scriptCode.replace(/import\s+\{[^}]+\}\s+from\s+["']vue["'];?\n?/, '');
scriptCode = `const { computed, ref } = require(\"vue\");\n${scriptCode}`;

const template = compileTemplate({
  source: descriptor.template.content,
  filename: panelPath,
  id: 'ux127',
});
if (template.errors && template.errors.length) {
  throw new Error(`template errors: ${template.errors.length}`);
}

let templateCode = template.code;
templateCode = templateCode.replace(/import\s+\{([^}]+)\}\s+from\s+["']vue["'];?\n/, (_m, helpers) => {
  const mapped = helpers.trim().replace(/\s+as\s+/g, ': ');
  return `const { ${mapped} } = require(\"vue\");\n`;
});

let moduleCode = [
  'import { createRequire as __createRequire } from \"module\";',
  `const require = __createRequire(\"${frontendPkgUrl}\");`,
  scriptCode,
  templateCode,
  '__script.render = render;',
  'export default __script;',
].join('\n');

moduleCode = moduleCode.replace(/import\s+\{([^}]+)\}\s+from\s+["']vue["'];?/g, (_m, helpers) => {
  const mapped = helpers.trim().replace(/\s+as\s+/g, ': ');
  return `const { ${mapped} } = require(\"vue\");`;
});

const dom = new JSDOM('<div id="app"></div>');
global.window = dom.window;
global.document = dom.window.document;
globalThis.window = dom.window;
globalThis.document = dom.window.document;
Object.defineProperty(global, 'navigator', { value: dom.window.navigator, configurable: true });
global.SVGElement = dom.window.SVGElement;
globalThis.SVGElement = dom.window.SVGElement;
global.Element = dom.window.Element;
globalThis.Element = dom.window.Element;
global.Node = dom.window.Node;
globalThis.Node = dom.window.Node;

const { mount } = require('@vue/test-utils');
const { nextTick } = require('vue');

const moduleUrl = `data:text/javascript;base64,${Buffer.from(moduleCode).toString('base64')}`;
const mod = await import(moduleUrl);
const Component = mod.default;

const snapshot = {
  meta: {
    prompt_blocks_result: {
      ok: true,
      blocks: [
        { block_type: 'system', content: 'S', source: 'hot_core', sha256: 'a' },
        { block_type: 'rules', content: 'R', source: 'hot_core', sha256: 'b' },
      ],
      meta: { category: 'scene' },
    },
  },
};

const wrapper = mount(Component, { props: { snapshot } });
await nextTick();

const text = wrapper.text();
if (!text.includes('Prompt Blocks Inspect')) {
  throw new Error('missing title');
}
if (!text.includes('Blocks: 2')) {
  throw new Error('missing blocks count');
}
NODE

echo "OK: render smoke"

echo
echo "PASS"
exit 0
