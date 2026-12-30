# Evals

Run from the repo root:

```
uv run python -m evals.run_evals
```

This calls the configured LLMs and reads the database. It does not touch Gmail.

## Known issue: "bound to a different event loop" (not fixed yet)

**Symptom:** some cases appear under Case Failures with the error below, and the command may not exit after printing its report. Which cases fail changes from run to run.

```
RuntimeError: <asyncio.locks.Event object at 0x... [unset]> is bound to a different event loop
```

**Cause:** `run_evals.py` uses `max_concurrency=4` with a sync task, so cases run in several threads. `run_sync()` uses a separate event loop in each thread, but `classifier` and `support_agent` are created once at import and share their HTTP connection pools across threads. A connection opened on one loop breaks or hangs when another loop reuses it. The network, database and API keys are not the problem.

**Recommended fix:** in `run_evals.py`, run one case at a time:

```python
report = dataset.evaluate_sync(run_pipeline, max_concurrency=1)
```

Then rerun and check that all 18 cases complete with no Case Failures. The averages only cover cases that completed, so a 100% score alongside failures is not a real score.

**Do not** add `RuntimeError` to `TRANSIENT_MODEL_ERRORS`. That hides the bug and does not prevent the hangs.

**If the evals need to run in parallel later:** make `classify`, `write_reply`, `decide` and `run_pipeline` async, using `await agent.run(...)`, so every case shares one event loop. The callers of `decide` (`app/pipeline.py` and `playground/try_pipeline.py`) would need to change too.

Once this is fixed, replace this section with a short note on why `max_concurrency` must stay at 1 while the task is sync.
