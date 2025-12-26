export type PromptBlock = {
  block_type: string;
  content: string;
  source: string;
  sha256: string;
};

export type PromptBlocksInspectResult = {
  ok: boolean;
  blocks: PromptBlock[];
  meta: {
    count: number;
    block_types?: string[];
    source?: string;
  };
  error?: string;
};

const ERROR_MISSING_PROMPT_BLOCKS = "missing_prompt_blocks";

export function inspectPromptBlocks(snapshot: Record<string, any>): PromptBlocksInspectResult {
  if (!snapshot || typeof snapshot !== "object") {
    return { ok: false, error: ERROR_MISSING_PROMPT_BLOCKS, blocks: [], meta: { count: 0 } };
  }

  const meta = snapshot.meta && typeof snapshot.meta === "object" ? snapshot.meta : null;
  const promptBlocksResult =
    meta?.prompt_blocks_result && typeof meta.prompt_blocks_result === "object"
      ? meta.prompt_blocks_result
      : null;

  if (!promptBlocksResult || !Array.isArray(promptBlocksResult.blocks)) {
    return { ok: false, error: ERROR_MISSING_PROMPT_BLOCKS, blocks: [], meta: { count: 0 } };
  }

  const blocks = promptBlocksResult.blocks as PromptBlock[];
  const blockTypes = Array.from(
    new Set(
      blocks
        .map((block) => (block && typeof block === "object" ? block.block_type : ""))
        .filter((value) => value)
    )
  ).sort();

  return {
    ok: true,
    blocks,
    meta: {
      count: blocks.length,
      block_types: blockTypes,
      source: "snapshot.meta.prompt_blocks_result",
    },
  };
}
