"""HTTP API for the job feed.

Run:  pip install -r requirements.txt && python app.py
Try:  curl "http://localhost:8000/jobs?city=Pune&q=analyst"
"""
import os

from flask import Flask, jsonify, request

from jobfeed.feed import load, search

app = Flask(__name__)
JOBS = load()  # 325 posts: small enough to read once at startup


@app.get("/jobs")
def jobs():
    fresher_only = request.args.get("fresher_only", "true").strip().lower() not in ("false", "0", "no")
    result = search(
        JOBS,
        city=request.args.get("city"),
        role_contains=request.args.get("q"),
        fresher_only=fresher_only,
    )
    return jsonify(result)


@app.get("/health")
def health():
    return {"ok": True}


@app.after_request
def allow_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"  # read-only public data
    return resp


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
