"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")


def load(path=DEFAULT_PATH):
    with open(path) as f:
        return json.load(f)


def _clean(text):
    """Trim, collapse inner whitespace and lowercase, for comparing strings."""
    return " ".join(str(text).split()).casefold()


def normalize_city(city):
    """Map aliases/case variants to one canonical name: 'bangalore', 'Bangalore' -> 'Bengaluru'."""
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.casefold(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city).

    Comparison ignores case, extra spaces and city aliases, so a copy whose only
    difference is casing or a tracking param on its URL is dropped. First one wins.
    """
    seen, out = set(), []
    for j in jobs:
        k = (_clean(j["company"]), _clean(j["title"]), _clean(normalize_city(j["city"])))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    # Filter before deduping: otherwise a senior post can shadow a fresher post
    # with the same company/title/city and the fresher one vanishes from the feed.
    return dedupe([dict(j, city=normalize_city(j["city"])) for j in jobs if is_fresher(j)])


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the cleaned feed, newest first.

    city: matched after normalizing, so 'bangalore', 'Bengaluru' and 'BENGALURU' are equal.
    role_contains: case-insensitive substring of the job title.
    fresher_only: if False, return all (deduped, city-normalized) posts.
    """
    if fresher_only:
        pool = fresher_feed(jobs)
    else:
        pool = dedupe([dict(j, city=normalize_city(j["city"])) for j in jobs])
    if city and city.strip():
        want = _clean(normalize_city(city))
        pool = [j for j in pool if _clean(j["city"]) == want]
    if role_contains and role_contains.strip():
        q = _clean(role_contains)
        pool = [j for j in pool if q in _clean(j["title"])]
    return sorted(pool, key=lambda j: j["posted_on"], reverse=True)
