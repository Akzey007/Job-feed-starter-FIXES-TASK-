# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed, and `app.py` serves it over HTTP.

## Run
```bash
pip install -r requirements.txt
pytest -q            # 10 tests (3 original + 7 for search/API)
python app.py        # http://localhost:8000
```

## API
`GET /jobs?city=Pune&q=analyst` returns a JSON list of fresher posts, newest first.

| param | meaning |
|---|---|
| `city` | city name or alias, any case (`bangalore`, `Bengaluru`, `GURGAON`...) |
| `q` | case-insensitive text to find in the job title |
| `fresher_only` | `true` by default; `false` includes all posts (still deduped) |

`GET /health` returns `{"ok": true}`.

Production: `gunicorn app:app`. See `NOTES.md` for what changed.
