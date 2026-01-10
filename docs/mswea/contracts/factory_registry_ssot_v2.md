# Factory Registry SSOT v2

## Overview
Registry v2 adds optional multi-station configuration per project while remaining backward compatible.

## Project Entry (v2)
Required fields remain:
- project_id
- repo_root
- git_station_root
- artifacts_root
- remote
- default_branch
- status

Optional stations list:
```json
{
  "stations": [
    {
      "station_id": "station-1",
      "git_station_root": "/path/to/station",
      "remote": "bshare",
      "default_branch": "main",
      "status": "active"
    }
  ]
}
```

## Backward Compatibility
If `stations` is omitted, tools treat `git_station_root` as the default station.
