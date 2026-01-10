## ADDED Requirements

### Requirement: Factory Bootstrap Wizard v1
The system SHALL provide a bootstrap wizard to onboard a project into a factory in one flow using non-interactive flags or interactive prompts when required inputs are missing.

#### Scenario: Non-interactive onboarding with flags
- **WHEN** the user provides factory_root, project_id, repo_root, artifacts_root, remote, default_branch, and station roots via flags
- **THEN** the wizard registers the project, runs healthcheck v1, dashboard v2, decision inbox v1, and decision router v1, and prints output pointers

### Requirement: Federated Apply Window v2
The system SHALL enforce station-level apply window gating with an explicit allowlist and audit output before any APPLY actions are executed.

#### Scenario: Station-level gate blocks by default
- **WHEN** APPLY_WINDOW is not enabled or the station is not in the allowlist
- **THEN** the plan status is BLOCKED and no APPLY action is executed
