# Mini-SWE-Agent Harness

## QA-001 HellLoop Case Library

```sh
cd tools/mini-swe-agent
./harness/guards/mswea_qa_001_run_all.sh /path/to/novel-system-repo
```

## QA-002 Dry Sandbox Gates

```sh
cd tools/mini-swe-agent
./harness/guards/mswea_qa_002_run_all.sh
```

## QA-003 Live Sandbox Scenarios

```sh
cd tools/mini-swe-agent
./harness/guards/mswea_qa_003_run_all.sh
```

Live runs write evidence under `.mswea/live_runs/<run_id>/`.
The default runner uses a deterministic local simulation script to avoid
external dependencies; if you have a real mini-swe-agent binary, you can
swap it into the runner in `harness/live/run_live_scenario.sh`.
