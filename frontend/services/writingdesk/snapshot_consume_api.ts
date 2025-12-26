export type SnapshotConsumeError = "missing_snapshot" | "version_mismatch" | "missing_required_fields";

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
