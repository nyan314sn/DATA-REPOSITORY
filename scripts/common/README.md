# common — shared helpers

`repo.py`: repository paths, config loading, credentials from the `.env`, a polite HTTP
client (shared rate limit, retries, API keys redacted from messages), atomic writes, a JSON
manifest and CSV logs. Used by the scripts in `scripts/sources/` (and later `scripts/databases/`,
`scripts/warehouse/`). Source-specific logic belongs in that source's folder, not here.
