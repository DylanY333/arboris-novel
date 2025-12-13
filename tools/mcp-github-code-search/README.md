# GitHub Code Search MCP Server

Node-based MCP server exposing GitHub's code search API over stdio.

## Install

```bash
cd tools/mcp-github-code-search
npm install
```

## Run (ts-node)

```bash
GITHUB_TOKEN=your_token_here npx ts-node src/server.ts
```

## Build & Run (compiled)

```bash
npm run build
GITHUB_TOKEN=your_token_here npm start
```

## MCP client config example (`~/.codex/config.toml`)

```toml
[mcp_servers.github-code]
command = "npx"
args    = ["-y", "tools/mcp-github-code-search/dist/server.js"]
env     = { GITHUB_TOKEN = "your_token_here" }
```
