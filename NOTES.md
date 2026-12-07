# NOTES

1. **Broke:** `min_years` took the *last* number (`nums[-1]`), so "0-2 yrs" was judged as 2 and "1-3 years" as 3, and both were dropped. Fixed with `min(...)`.
2. **Broke:** `normalize_city` looked up aliases using the raw casing, so "Bangalore" never matched the `bangalore` alias key. It now collapses whitespace and casefolds before the lookup.
3. **Broke:** `dedupe` compared raw strings, so a casing change plus a `?utm_source=feed` URL got through as a separate post (25 such copies in the data). The key is now company + title + normalized city, ignoring case and spaces.
4. **Also broke (no test for it):** `fresher_feed` removed duplicates *before* filtering, so a senior post could hide a fresher post with the same company/title/city. It now normalizes → filters → removes duplicates. Feed size went from 132 (with leftover duplicates) to 176 clean posts.
5. **Added (backend track):** `search(jobs, city, role_contains, fresher_only)`. It matches cities by alias (`bangalore` = `Bengaluru`), searches titles case-insensitively, and sorts newest first. Served as Flask `GET /jobs?city=Pune&q=analyst` (plus `fresher_only=false` and `/health`) in `app.py`. 7 new tests in `tests/test_search.py`, and the original tests are untouched.
6. **Threw away:** a URL-based dedupe key (stripping utm params). Every URL copy already matches on company/title/city, and the docstring defines that key. I also dropped a `{count, jobs}` response wrapper in favour of the plain sorted list the issue asks for.
7. **Limits / judgment calls:** some posts contradict themselves (e.g. "Senior Software Engineer" + "Fresher"). I classify by the experience field only, as specified. When duplicates collide, the first one wins rather than the newest. Posts with no number and no fresher keyword are excluded.
8. **Not done:** no live deployment yet. Run it locally with `pip install -r requirements.txt && python app.py` (port 8000).
