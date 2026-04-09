export type SnapshotConsumeError = "missing_snapshot" | "version_mismatch" | "missing_required_fields";

export type SnapshotIndexEntry = {
  snapshot_id: string;
  snapshot_sha256: string;
  sha8: string;
  producer_task_id?: string;
  created_at?: string;
  relative_path?: string;
};

export type SnapshotConsumeResult =
  | {
      ok: true;
      snapshot: {
        task_id: string;
        snapshot_id: string;
        snapshot_sha256: string;
        sha256?: string;
        payload_v3: Record<string, any>;
        rendered: Record<string, any>;
        meta: {
          prompt_blocks_result?: Record<string, any>;
          hotcore_orchestrator?: string;
          evaluation_source?: string;
          evaluation_hash?: string;
          snapshot_created_at?: string;
        };
        next_gen_seed?: {
          enabled: boolean;
          source?: string;
          revision_ref?: string | null;
          intent?: string | null;
          seed_payload_ref?: string | null;
        };
      };
    }
  | {
      ok: false;
      error: SnapshotConsumeError;
    };

const EXPECTED_TASK_ID = "NS-PE-911-E2E-FullLoop-v1";
const API_BASE = "/api/writingdesk/snapshots";
const INDEX_API_PATH = `${API_BASE}/index`;

function stableStringify(value: unknown): string {
  if (Array.isArray(value)) {
    return `[${value.map((item) => stableStringify(item)).join(",")}]`;
  }
  if (value && typeof value === "object") {
    const entries = Object.entries(value as Record<string, unknown>).sort(([left], [right]) =>
      left.localeCompare(right),
    );
    return `{${entries
      .map(([key, item]) => `${JSON.stringify(key)}:${stableStringify(item)}`)
      .join(",")}}`;
  }
  return JSON.stringify(value);
}

type SnapshotIndexRecord = {
  snapshot_id: string;
  snapshot_sha256: string;
  created_at?: string;
  relative_path: string;
  producer_task_id?: string;
};

let cachedIndex: SnapshotIndexRecord[] | null = null;
let cacheFresh = false;
const snapshotCache = new Map<string, Record<string, any> | null>();

function buildPlaceholderSnapshot(): Record<string, any> {
  return {
    task_id: EXPECTED_TASK_ID,
    payload_v3: {},
    rendered: {},
    meta: {},
  };
}

export function resetSnapshotIndexCache(): void {
  cachedIndex = null;
  cacheFresh = false;
  snapshotCache.clear();
}

export function getIndexCacheState(): "hit" | "miss" {
  return cachedIndex && cachedIndex.length > 0 ? "hit" : "miss";
}

export function getSnapshotCacheState(snapshotId: string): "hit" | "miss" {
  if (!snapshotId) {
    return "miss";
  }
  if (!snapshotCache.has(snapshotId)) {
    return "miss";
  }
  return snapshotCache.get(snapshotId) ? "hit" : "miss";
}

export function consumeSnapshot(snapshot: unknown): SnapshotConsumeResult {
  if (!snapshot || typeof snapshot !== "object") {
    return { ok: false, error: "missing_snapshot" };
  }

  const data = snapshot as Record<string, any>;
  if (Object.keys(data).length === 0) {
    return { ok: false, error: "missing_snapshot" };
  }
  const taskId = data.task_id;
  const snapshotId = data.snapshot_id;
  const snapshotSha256 = data.snapshot_sha256;
  if (typeof taskId !== "string" || !taskId.length) {
    return { ok: false, error: "missing_required_fields" };
  }
  if (typeof snapshotId !== "string" || !snapshotId.length) {
    return { ok: false, error: "missing_required_fields" };
  }
  if (typeof snapshotSha256 !== "string" || !snapshotSha256.length) {
    return { ok: false, error: "missing_required_fields" };
  }
  if (taskId !== EXPECTED_TASK_ID) {
    return { ok: false, error: "version_mismatch" };
  }

  const payload_v3 = data.payload_v3;
  const rendered = data.rendered;
  const meta = data.meta;

  if (!payload_v3 || typeof payload_v3 !== "object") {
    return { ok: false, error: "missing_required_fields" };
  }
  if (!rendered || typeof rendered !== "object") {
    return { ok: false, error: "missing_required_fields" };
  }
  if (!meta || typeof meta !== "object") {
    return { ok: false, error: "missing_required_fields" };
  }
  if (meta.evaluation_source !== "payload_v3.evaluator_context") {
    return { ok: false, error: "missing_required_fields" };
  }
  if (!("generation_result" in rendered) || rendered.generation_result == null) {
    return { ok: false, error: "missing_required_fields" };
  }
  if (!("evaluation_preview" in rendered) || rendered.evaluation_preview == null) {
    return { ok: false, error: "missing_required_fields" };
  }
  if (stableStringify(rendered.evaluation_preview) !== stableStringify(payload_v3.evaluator_context)) {
    return { ok: false, error: "missing_required_fields" };
  }
  if (
    data.next_gen_seed &&
    typeof data.next_gen_seed === "object" &&
    Boolean((data.next_gen_seed as Record<string, unknown>).enabled)
  ) {
    return { ok: false, error: "missing_required_fields" };
  }

  return {
    ok: true,
    snapshot: {
      task_id: taskId,
      snapshot_id: snapshotId,
      snapshot_sha256: snapshotSha256,
      sha256: typeof data.sha256 === "string" ? data.sha256 : snapshotSha256,
      payload_v3: payload_v3 as Record<string, any>,
      rendered: rendered as Record<string, any>,
      meta: {
        prompt_blocks_result:
          meta.prompt_blocks_result && typeof meta.prompt_blocks_result === "object"
            ? meta.prompt_blocks_result
            : undefined,
        hotcore_orchestrator:
          typeof meta.hotcore_orchestrator === "string" ? meta.hotcore_orchestrator : undefined,
        evaluation_source:
          typeof meta.evaluation_source === "string" ? meta.evaluation_source : undefined,
        evaluation_hash: typeof meta.evaluation_hash === "string" ? meta.evaluation_hash : undefined,
        snapshot_created_at:
          typeof meta.snapshot_created_at === "string" ? meta.snapshot_created_at : undefined,
      },
      next_gen_seed:
        data.next_gen_seed && typeof data.next_gen_seed === "object"
          ? {
              enabled: Boolean((data.next_gen_seed as Record<string, unknown>).enabled),
              source:
                typeof (data.next_gen_seed as Record<string, unknown>).source === "string"
                  ? ((data.next_gen_seed as Record<string, unknown>).source as string)
                  : undefined,
              revision_ref:
                typeof (data.next_gen_seed as Record<string, unknown>).revision_ref === "string" ||
                (data.next_gen_seed as Record<string, unknown>).revision_ref === null
                  ? ((data.next_gen_seed as Record<string, unknown>).revision_ref as string | null)
                  : undefined,
              intent:
                typeof (data.next_gen_seed as Record<string, unknown>).intent === "string" ||
                (data.next_gen_seed as Record<string, unknown>).intent === null
                  ? ((data.next_gen_seed as Record<string, unknown>).intent as string | null)
                  : undefined,
              seed_payload_ref:
                typeof (data.next_gen_seed as Record<string, unknown>).seed_payload_ref === "string" ||
                (data.next_gen_seed as Record<string, unknown>).seed_payload_ref === null
                  ? ((data.next_gen_seed as Record<string, unknown>).seed_payload_ref as string | null)
                  : undefined,
            }
          : undefined,
    },
  };
}

async function fetchSnapshotIndex(): Promise<SnapshotIndexRecord[]> {
  const response = await fetch(INDEX_API_PATH);
  if (!response.ok) {
    cachedIndex = [];
    cacheFresh = true;
    return cachedIndex;
  }
  const data = await response.json();
  if (!data || data.version !== "v1" || !Array.isArray(data.snapshots)) {
    cachedIndex = [];
    cacheFresh = true;
    return cachedIndex;
  }
  cachedIndex = data.snapshots;
  cacheFresh = true;
  return cachedIndex;
}

export async function listSnapshots(options: { forceRefresh?: boolean } = {}): Promise<SnapshotIndexEntry[]> {
  const shouldRefresh = options.forceRefresh || !cacheFresh;
  const entries = shouldRefresh ? await fetchSnapshotIndex() : cachedIndex ?? [];
  const sorted = [...entries].sort((a, b) => {
    const left = a.created_at ?? "";
    const right = b.created_at ?? "";
    return right.localeCompare(left);
  });
  return sorted.map((entry) => ({
    snapshot_id: entry.snapshot_id,
    snapshot_sha256: entry.snapshot_sha256,
    sha8: entry.snapshot_sha256.slice(0, 8),
    producer_task_id: entry.producer_task_id,
    created_at: entry.created_at,
    relative_path: entry.relative_path,
  }));
}

export async function loadSnapshotById(
  snapshotId: string,
  options: { forceRefresh?: boolean } = {}
): Promise<Record<string, any>> {
  const cached = snapshotCache.get(snapshotId);
  if (!options.forceRefresh && cached !== undefined) {
    return cached ?? buildPlaceholderSnapshot();
  }

  try {
    const response = await fetch(`${API_BASE}/${encodeURIComponent(snapshotId)}`);
    if (!response.ok) {
      snapshotCache.set(snapshotId, null);
      return buildPlaceholderSnapshot();
    }
    const data = await response.json();
    snapshotCache.set(snapshotId, data);
    return data;
  } catch {
    snapshotCache.set(snapshotId, null);
    return buildPlaceholderSnapshot();
  }
}
