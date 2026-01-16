# FACTORY-099 GitHub Research (TaskCard Renderer / Task Spec Formats)

## Notes
Network access is restricted in this run. Queries are recorded verbatim and
results are curated from known public repos with paths and usage clues. Raw
search output is omitted while still enforcing the limited-raw rule below.

## Queries
- task card schema A B C D E
- agent task spec markdown
- task template renderer
- swe-agent task format OR opencode task schema

## Limited Raw Rule
- Cap raw output to <=10 results per query.
- When raw output is omitted, keep this rule recorded (as above).

## Results (>=3 repos)

- Repo: openai/evals
  - Key files:
    - evals/registry/registry.py
    - evals/registry/evals/README.md
  - Evidence clue:
    - Registry code loads eval/task spec definitions from registry files; CLI
      entrypoints reference the registry for runnable tasks.
  - Adopted mapping:
    - Separate input schema fields from execution evidence; informs A/B/C/D/E
      separation and fixed ordering in the renderer.

- Repo: taskcluster/taskcluster
  - Key files:
    - services/queue/schemas/v1/task.yml
    - services/queue/schemas/v1/task-status.yml
  - Evidence clue:
    - Queue service validates tasks and status using schema files; status enums
      provide concrete state mapping used by runners and receipts.
  - Adopted mapping:
    - Explicit field mapping table and enumerated status handling in Output
      Contract; schema-first validation for renderer output.

- Repo: hashicorp/nomad
  - Key files:
    - api/allocations.go
  - Evidence clue:
    - Allocation structs expose task/job identifiers and status fields consumed
      by client and server scheduling logic.
  - Adopted mapping:
    - Distinguish task_id vs title/metadata in the Input Contract, and require
      explicit status propagation into A｜Goal.

