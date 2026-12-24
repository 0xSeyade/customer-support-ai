# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

Python >= 3.14, managed with `uv`. Run everything from the repo root.

```
uv sync                                       # install, including dev dependencies
uv run python -m app.poller                   # run the email poller (the actual application)
uv run fastapi dev app/main.py                # run the API (only serves /health)
uv run python -m scripts.seed_knowledge_base  # re-seed Postgres after editing knowledge_base/*.md
uv run python playground/try_pipeline.py      # run decide() on one hardcoded question
uv run python scripts/get_refresh_token.py    # new Gmail refresh token (needs credentials.json)

supabase migration new <name>                 # create a migration
supabase db push                              # apply migrations to the local database
supabase db push --remote                     # apply migrations to the linked remote project
```

There is no test suite, linter, or type checker configured. `evals/typical_emails.py` holds labelled example emails (`TYPICAL_EMAILS`: expected `section` and `action`), but no runner uses them yet; `pydantic-evals` is installed for that.

### Commands with real side effects

- `app.poller` replies to every inbox message without the `ai-processed` label, with no date limit.
- `scripts/gmail_check.py` is not read-only: it sends a reply to the newest unprocessed email.
- `playground/try_pipeline.py` calls the configured LLMs and database, but not Gmail.

## Architecture

A synchronous polling worker that answers support email for Capsule Home Corp. (sells paddle boards and shelving on Amazon). FastAPI is not involved in message processing.

`poller` → `pipeline.handle_message` → `guards.skip_reason` → `ai.decide.decide` → Gmail reply + database update

### The models propose, Python decides

`ai/decide.py` makes the final reply/escalate choice from typed outputs of two Pydantic AI agents:

1. `ai/classifier.py` picks a section, sets `needs_human`, and always writes an acknowledgement in the customer's language.
2. `ai/agent.py` drafts the reply using tools that read the knowledge base, and fills in a structured `Issue` for product problems. It only runs if there are no attachments and `needs_human` is false.
3. `ai/rules.py` maps the `Issue` to a next step. Only steps in `CUSTOMER_STEPS` let the drafted reply go out; any other step escalates and is stored as the ticket's `proposed_action` for staff.

Escalating still emails the customer: it sends the classifier's acknowledgement instead of the agent's draft. Replies must never promise a refund, shipment, replacement, date, or call.

### Message state lives in two places

- **Gmail labels:** `ai-processed` removes a message from polling. `needs-human` on any message in a thread stops the bot from answering that thread until staff remove the label.
- **`events` table:** one row per Gmail message ID, used as the claim. `db.start_event` returns a row only for new or `failed` messages; when it returns `None`, the pipeline labels the message processed and moves on. Failures are retried on later polls, up to `MAX_ATTEMPTS`.

Each `db.py` function opens its own autocommit connection, so there is no transaction across pipeline steps, and a Gmail send cannot be rolled back. Keep this in mind when reordering steps in `pipeline.process`: a failure after `send_reply` causes a retry that sends again.

### Knowledge base

Agents read the `knowledge_base` table, not the Markdown files. The file name is the section and each `## ` heading becomes one entry. Seeding only upserts, so renamed or deleted headings leave old rows behind.

Some facts are repeated and must be changed together:

- Section names: `Section` in `ai/schemas.py`, the classifier prompt, and the `knowledge_base/` file names. (`other` has no file; `brand-and-tone` and `escalation-rules` are for the agent only, not classifier sections.)
- Escalation rules: the classifier prompt and `knowledge_base/escalation-rules.md`.
- Problem handling: `ai/rules.py`, `Issue` in `ai/schemas.py`, and the "Problems and what happens next" entries in the knowledge base.

## Configuration

- `app/config.py` builds `settings` at import, and the agents are created at import too. Importing most modules therefore needs the Google and `DATABASE_URL` variables, plus the API key of the chosen model provider for the agents. See `.env.example`.
- `CLASSIFIER_MODEL` and `AGENT_MODEL` take Pydantic AI `provider:model` strings. The code defaults are OpenAI, while `.env.example` sets Anthropic.
- The Google OAuth app is in `Testing` mode, so the refresh token expires every 7 days. If the poller logs Gmail auth errors, generate a new token, update `.env`, and restart.
