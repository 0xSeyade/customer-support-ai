# Customer Support AI Agent

## Run the app: basic command

### Run API

`uv run fastapi dev app/main.py`

### Run python file

`uv run python -m app.gmail`

### Supabase managment and migration to local and remote

- Initiate a supabase in project: login first `supabase login` then run `supabase init`
- Link to remote project database: `supabase link --project-ref [project id here]`
- Create new tables: `supabase migration new create_tables`
- Local DB: `supabase db push`
- Remote DB: `supabase db push --remote`
