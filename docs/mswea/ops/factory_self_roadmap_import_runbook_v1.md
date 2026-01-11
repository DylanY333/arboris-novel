# Factory Self-Roadmap Import Runbook v1

## Purpose
Import Factory roadmap metadata into the Factory registry as a SYSTEM self project.

## Dry-Run (default)
```
python3 scripts/tools/mswea_factory_self_roadmap_import_v1.py \
  --factory-root /Users/dylanyeh/Dev/MSWEA-Factory \
  --repo-root /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced
```

## Apply (write to registry)
```
python3 scripts/tools/mswea_factory_self_roadmap_import_v1.py \
  --factory-root /Users/dylanyeh/Dev/MSWEA-Factory \
  --repo-root /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced \
  --apply
```

## Outputs
- Updates `<FACTORY_ROOT>/registry.json` with a `factory-self` project entry when `--apply` is used.
