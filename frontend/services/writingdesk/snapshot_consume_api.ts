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
        sha256?: string;
        payload_v3: Record<string, any>;
        rendered: Record<string, any>;
        meta: {
          prompt_blocks_result?: Record<string, any>;
          hotcore_orchestrator?: string;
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
const INDEX_PATH = "/data/snapshots/snapshot_index.json";

type SnapshotIndexRecord = {
  snapshot_id: string;
  snapshot_sha256: string;
  created_at?: string;
  relative_path: string;
  producer_task_id?: string;
};

let cachedIndex: SnapshotIndexRecord[] | null = null;
let cacheFresh = false;

export function resetSnapshotIndexCache(): void {
  cachedIndex = null;
  cacheFresh = false;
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
  if (typeof taskId !== "string" || !taskId.length) {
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

  return {
    ok: true,
    snapshot: {
      task_id: taskId,
      sha256: typeof data.sha256 === "string" ? data.sha256 : undefined,
      payload_v3: payload_v3 as Record<string, any>,
      rendered: rendered as Record<string, any>,
      meta: {
        prompt_blocks_result:
          meta.prompt_blocks_result && typeof meta.prompt_blocks_result === "object"
            ? meta.prompt_blocks_result
            : undefined,
        hotcore_orchestrator:
          typeof meta.hotcore_orchestrator === "string" ? meta.hotcore_orchestrator : undefined,
      },
    },
  };
}

async function fetchIndexFrom(path: string): Promise<SnapshotIndexRecord[]> {
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error("missing_index");
  }
  const data = await response.json();
  if (!data || data.version !== "v1" || !Array.isArray(data.snapshots)) {
    throw new Error("version_mismatch");
  }
  return data.snapshots;
}

async function fetchSnapshotIndex(): Promise<SnapshotIndexRecord[]> {
  try {
    const entries = await fetchIndexFrom(INDEX_API_PATH);
    cachedIndex = entries;
    cacheFresh = true;
    return cachedIndex;
  } catch {
    const entries = await fetchIndexFrom(INDEX_PATH);
    cachedIndex = entries;
    cacheFresh = true;
    return cachedIndex;
  }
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

export async function loadSnapshotById(snapshotId: string): Promise<Record<string, any>> {
  try {
    const response = await fetch(`${API_BASE}/${encodeURIComponent(snapshotId)}`);
    if (!response.ok) {
      throw new Error("missing_snapshot");
    }
    return response.json();
  } catch {
    const entries = cachedIndex ?? (await fetchSnapshotIndex());
    const entry = entries.find((item) => item.snapshot_id === snapshotId);
    if (!entry) {
      throw new Error("missing_snapshot");
    }
    const path = entry.relative_path.startsWith("/") ? entry.relative_path : `/${entry.relative_path}`;
    const response = await fetch(path);
    if (!response.ok) {
      throw new Error("missing_snapshot");
    }
    return response.json();
  }
}
