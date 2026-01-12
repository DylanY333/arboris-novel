# Factory Daemon Once Runbook v1

## Purpose
Run the Factory daemon for a bounded number of cycles and exit cleanly.

## Once
```
python3 scripts/tools/mswea_factory_daemon_v1.py --factory-root /Users/dylanyeh/Dev/MSWEA-Factory --once
```

## Max Cycles
```
python3 scripts/tools/mswea_factory_daemon_v1.py --factory-root /Users/dylanyeh/Dev/MSWEA-Factory --max-cycles 3
```

## Stop File
```
python3 scripts/tools/mswea_factory_daemon_v1.py --factory-root /Users/dylanyeh/Dev/MSWEA-Factory --stop-file /tmp/stop.flag
```
