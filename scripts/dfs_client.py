"""DataForSEO API client — minimal wrapper for keyword research."""
import os
import json
import base64
import urllib.request
import urllib.error
from pathlib import Path
from typing import Any

ENV_PATH = Path.home() / ".config" / "ai-consulting" / ".env"


def _load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


_env = _load_env()
AUTH = _env.get("DATAFORSEO_AUTH") or base64.b64encode(
    f"{_env.get('DATAFORSEO_LOGIN','')}:{_env.get('DATAFORSEO_PASSWORD','')}".encode()
).decode()


def post(path: str, payload: list[dict[str, Any]]) -> dict[str, Any]:
    """POST to a DataForSEO endpoint. `payload` is the list of task dicts."""
    url = f"https://api.dataforseo.com/v3/{path.lstrip('/')}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Basic {AUTH}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())


def get(path: str) -> dict[str, Any]:
    url = f"https://api.dataforseo.com/v3/{path.lstrip('/')}"
    req = urllib.request.Request(
        url, headers={"Authorization": f"Basic {AUTH}"}, method="GET"
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def search_volume(keywords: list[str], location: int = 2840, lang: str = "en") -> list[dict]:
    """Get Google Ads search volume for up to 1000 keywords."""
    resp = post(
        "keywords_data/google_ads/search_volume/live",
        [{"keywords": keywords, "location_code": location, "language_code": lang}],
    )
    return resp["tasks"][0].get("result") or []


def keyword_suggestions(seed: str, location: int = 2840, lang: str = "en", limit: int = 1000) -> list[dict]:
    """Get up to 1000 keyword suggestions containing the seed."""
    resp = post(
        "dataforseo_labs/google/keyword_suggestions/live",
        [
            {
                "keyword": seed,
                "location_code": location,
                "language_code": lang,
                "limit": limit,
                "order_by": ["keyword_info.search_volume,desc"],
            }
        ],
    )
    result = (resp["tasks"][0].get("result") or [{}])[0]
    return result.get("items") or []


def youtube_serp(keyword: str, location: int = 2840, lang: str = "en") -> list[dict]:
    """Top YouTube results for a keyword (one keyword per call)."""
    resp = post(
        "serp/youtube/organic/live/advanced",
        [{"keyword": keyword, "location_code": location, "language_code": lang}],
    )
    result = (resp["tasks"][0].get("result") or [{}])[0]
    return result.get("items") or []


if __name__ == "__main__":
    import sys
    print("DataForSEO client loaded.")
    print(f"Login: {_env.get('DATAFORSEO_LOGIN')}")
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        r = get("appendix/user_data")
        print(f"Status: {r.get('status_message')}  Login confirmed: {r['tasks'][0]['result'][0]['login']}")
