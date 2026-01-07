# Guard Manifest Schema v1

## Required Fields

- guard_id (string)
- guard_path (string)
- task_ids (list[string])
- module (string)
- mode (blocking|observe)
- required_env (list[string])
- expected_artifacts (list[string])

## Notes

- guard_id must be unique.
- task_ids must be sorted lexicographically.
- guard_path must be a canonical scripts/guards/*.sh path.
