import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import { fetch } from "undici";

const searchSchema = z.object({
  query: z.string().min(1, "query is required"),
  repo: z.string().optional(),
  language: z.string().optional(),
  top_k: z.number().int().positive().max(50).optional(),
});

type SearchCodeInput = z.infer<typeof searchSchema>;

type GitHubSearchItem = {
  path: string;
  html_url: string;
  repository?: { full_name?: string };
  text_matches?: Array<{ fragment?: string; property?: string }>;
};

type GitHubSearchResponse = {
  items?: GitHubSearchItem[];
  message?: string;
};

const server = new McpServer({
  name: "github-code-search",
  version: "1.0.0",
});

const unsafeServer: any = server;

unsafeServer.registerTool(
  "search_code",
  {
    description:
      "Search GitHub code using the GitHub REST API search/code endpoint.",
    inputSchema: searchSchema,
  },
  async (
    rawInput: unknown,
  ): Promise<{ content: Array<{ type: "text"; text: string }> }> => {
    const input = searchSchema.parse(rawInput);
    const payload = await searchGitHub(input);

    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(payload, null, 2),
        },
      ],
    };
  },
);

function buildQuery({ query, repo, language }: SearchCodeInput): string {
  const terms = [query, "in:file"];
  if (repo) terms.push(`repo:${repo}`);
  if (language) terms.push(`language:${language}`);
  return terms.join(" ");
}

function extractSnippet(item: GitHubSearchItem): string {
  const match =
    item.text_matches?.find((entry) => entry.property === "content") ??
    item.text_matches?.[0];
  return match?.fragment ?? "";
}

async function searchGitHub(
  params: SearchCodeInput,
): Promise<{
  query: string;
  results: Array<{
    file_path: string;
    repo_full_name?: string;
    html_url: string;
    snippet: string;
  }>;
}> {
  const token = process.env.GITHUB_TOKEN;
  if (!token) {
    throw new Error("Missing GITHUB_TOKEN environment variable.");
  }

  const perPage = Math.min(params.top_k ?? 5, 50);
  const url = new URL("https://api.github.com/search/code");
  url.searchParams.set("q", buildQuery(params));
  url.searchParams.set("per_page", String(perPage));

  const response = await fetch(url, {
    headers: {
      Accept: "application/vnd.github.text-match+json",
      Authorization: `Bearer ${token}`,
      "User-Agent": "mcp-github-code-search",
    },
  });

  if (response.status === 403) {
    const remaining = response.headers.get("x-ratelimit-remaining");
    const reset = response.headers.get("x-ratelimit-reset");
    if (remaining === "0") {
      const resetDate =
        reset !== null ? new Date(Number(reset) * 1000).toISOString() : "N/A";
      throw new Error(
        `GitHub rate limit exceeded. Try again after ${resetDate}.`,
      );
    }
  }

  if (!response.ok) {
    const body = (await response
      .json()
      .catch(() => ({}))) as GitHubSearchResponse;
    const message = body.message ?? "Unknown error from GitHub API.";
    throw new Error(`GitHub API error (${response.status}): ${message}`);
  }

  const data = (await response.json()) as GitHubSearchResponse;
  const items = Array.isArray(data.items) ? data.items : [];

  const results = items.slice(0, perPage).map((item) => ({
    file_path: item.path,
    repo_full_name: item.repository?.full_name,
    html_url: item.html_url,
    snippet: extractSnippet(item),
  }));

  return { query: params.query, results };
}

async function start() {
  const transport = new StdioServerTransport();
  transport.onclose = () => {
    process.exit(0);
  };
  await server.connect(transport);
}

start().catch((error) => {
  console.error("Failed to start GitHub code search MCP server:", error);
  process.exit(1);
});
