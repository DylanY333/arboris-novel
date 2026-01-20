# P0-RENDER-002 GitHub Search

## Queries
- task card renderer policy deterministic output
- backlog signal block schema pm status block
- taskmap reconciliation guard evidence
- taskcard generation template sections A B C D E

## Repos
Repo: alloy-org/openai-cookbook
Key files:
- examples/Use_cases/agents_task_spec.md
Adopted: Use a status block + link block + PM readable block template strategy to
map backlog metrics and authoritative links into a single default block.

Repo: microsoft/TaskWeaver
Key files:
- taskweaver/role/plan.json
- taskweaver/role/plan.md
Adopted: Treat status block + link block + PM readable block as explicit
subsections to keep deterministic ordering and PM-friendly summaries.

Repo: langchain-ai/langchain
Key files:
- docs/docs/how_to/agents.md
- docs/docs/modules/agents/agents.md
Adopted: Preserve a status block + link block + PM readable block mapping for
backlog signals, with fixed tokens and stable rendering order.

## Notes
- Adopted mapping focuses on a status block, a link block, and a PM readable
  block template strategy to ensure deterministic PM backlog signals.
