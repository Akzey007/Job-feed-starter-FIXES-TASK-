"""Extra tests for search() and the /jobs endpoint (the original tests are untouched)."""
from jobfeed.feed import load, search, fresher_feed, is_fresher

JOBS = [
    {"id": "1", "company": "A", "title": "Data Analyst", "city": "bangalore", "experience": "0-2 yrs", "posted_on": "2026-11-01", "url": "u/1"},
    {"id": "2", "company": "B", "title": "Senior Analyst", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-05", "url": "u/2"},
    {"id": "3", "company": "C", "title": "Business Analyst", "city": "PUNE", "experience": "Fresher", "posted_on": "2026-11-09", "url": "u/3"},
    {"id": "4", "company": "C", "title": "business analyst", "city": "pune", "experience": "Fresher", "posted_on": "2026-11-09", "url": "u/3?utm_source=feed"},
    {"id": "5", "company": "D", "title": "Marketing Intern", "city": "Pune", "experience": "Internship", "posted_on": "2026-11-20", "url": "u/5"},
]


def ids(rows):
    return [r["id"] for r in rows]


def test_search_city_and_query_newest_first():
    assert ids(search(JOBS, city="Pune", role_contains="analyst")) == ["3"]
    assert ids(search(JOBS, city="pune")) == ["5", "3"]


def test_search_city_alias():
    assert ids(search(JOBS, city="Bengaluru")) == ["1"]
    assert ids(search(JOBS, city="BANGALORE")) == ["1"]


def test_search_fresher_only_false_includes_seniors():
    assert ids(search(JOBS, city="Pune", role_contains="ANALYST", fresher_only=False)) == ["3", "2"]


def test_search_no_filters_returns_sorted_fresher_feed():
    out = search(JOBS)
    assert ids(out) == ["5", "3", "1"]
    assert all(r["city"] in ("Pune", "Bengaluru") for r in out)


def test_senior_duplicate_does_not_hide_fresher():
    senior = {"company": "X", "title": "Dev", "city": "Pune", "experience": "3-5 years", "posted_on": "2026-11-01", "url": "a"}
    fresher = dict(senior, experience="Fresher", url="b")
    assert len(fresher_feed([senior, fresher])) == 1


def test_real_data_feed_is_clean():
    feed = fresher_feed(load())
    assert feed and all(is_fresher(j) for j in feed)
    keys = [(j["company"].lower(), j["title"].lower(), j["city"]) for j in feed]
    assert len(keys) == len(set(keys))
    assert not {"bangalore", "Bangalore", "Gurgaon", "Delhi", "Navi Mumbai", "PUNE"} & {j["city"] for j in feed}


def test_endpoint():
    from app import app
    client = app.test_client()
    r = client.get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200
    rows = r.get_json()
    assert rows and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in rows)
    dates = [j["posted_on"] for j in rows]
    assert dates == sorted(dates, reverse=True)
