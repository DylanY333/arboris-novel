# Roadmap SSOT Schema v1

This document defines the canonical schema for the repo-tracked roadmap SSOT.

## Schema

schema_version: roadmap_v1

modules:
  - module_id: string (MUST be unique)
    name: string
    description: string (optional)

tasks:
  - task_id: string (MUST be unique)
    module_id: string (MUST reference modules.module_id)
    title: string
    description: string (optional)
    dependencies: list[string] (optional; task_id references)
    depends_on: list[string] (optional; task_id references)
    status: status enum

status enum:
  - PLANNED
  - DOING
  - DONE
  - BLOCKED

## Rules

- The roadmap document MUST declare schema_version: roadmap_v1.
- Each task MUST reference a module_id defined in modules.
- status MUST be one of the status enum values.
