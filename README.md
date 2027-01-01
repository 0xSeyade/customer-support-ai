# Customer Support AI Agent

## Run the app: basic command

### Run API server

`uv run fastapi dev app/main.py`

### Run a python module. For example:

`uv run python -m app.gmail`

### Supabase managment and migration to local and remote

- Initiate a supabase in project: login first `supabase login` then run `supabase init`
- Link to remote project database: `supabase link --project-ref [project id here]`
- Create new tables: `supabase migration new create_tables`
- Local DB: `supabase db push`
- Remote DB: `supabase db push --remote`

If you've made a change in the knowledge base, you have to re-seed the database:

- `uv run python -m scripts.seed_knowledge_base`

To run the email poller:

-`uv run python -m app.poller`

To refresh the Gmail refresh token, run the `scripts/get_refresh_token.py` every time the token expired, because you are still in `Testing` mode in the Google Auth Platform (every 7 days for now):

- `uv run python scripts/get_refresh_token.py`

### Access to VPS:

use this cmd to access the VPS (replace `$HOME` for `~` on a Mac):
`ssh -o IdentitiesOnly=yes -i "$HOME/.ssh/hostinger-support" root@<VPS_IPV4>`, replace `<VPS_IP4>` with your VPS IP4 address.
