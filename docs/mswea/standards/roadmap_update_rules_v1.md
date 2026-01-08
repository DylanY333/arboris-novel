# Roadmap Update Rules v1

## Update Authority

- ChatGPT MUST NOT write ledger.
- Only MSWEA tools write ledger/snapshot artifacts.

## Update Triggers

- Append ledger after closeout generation.
- Append ledger after policy pack generation.
- Rebuild snapshot after closeout generation.
- Rebuild snapshot after policy pack generation.

## Conflict Policy

- The ledger is append-only and is the source of truth.
- The snapshot is derived and can be rebuilt anytime from the ledger.
