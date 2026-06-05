#!/usr/bin/env python3
"""SEO research CLI — wraps DataForSEO for keyword research workflows.

Usage:
  research.py suggest <seed> [--limit N] [--out FILE]
  research.py volume <kw1> <kw2> ... [--out FILE]
  research.py youtube <keyword> [--out FILE]
  research.py longtail <seed1> [<seed2> ...] [--min-words N] [--min-vol N] [--out FILE]
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import dfs_client as dfs  # type: ignore

BIZ_INTENT = re.compile(
    r"\bbusiness(es)?\b|\bcompan(y|ies)\b|\bowners?\b|\bagenc(y|ies)\b|"
    r"\becom(merce)?\b|\bsaas\b|\bstartup|\bentrepreneur|"
    r"\bteam\b|\bemployees?\b|\bstaff\b|\bworkflow|\bautomation\b|\bautomate\b|"
    r"\bhire\b|\bconsultant|\bservices?\b|"
    r"\b(lawyers?|attorneys?|legal|accountants?|cpa|bookkeep|"
    r"real estate|realtors?|dentists?|dental|medical|doctors?|clinics?|"
    r"aesthetics?|contractors?|roofing|plumb|hvac|landscap|construction|"
    r"home service|coaches?|coaching|restaurants?|hotels?|hospitality|"
    r"shopify|amazon sellers?|insurance|mortgage|finance|"
    r"marketing agenc|ad agenc|digital agenc)\b"
)
EXCLUDE = re.compile(
    r"\b(salary|jobs?|career|interview|resume|certification|"
    r"how to become|how do i become|students?|teachers?|essay|homework|"
    r"stocks?|investing|crypto trading|forex)\b"
)


def cmd_suggest(args):
    items = dfs.keyword_suggestions(args.seed, limit=args.limit)
    rows = []
    for it in items:
        ki = it.get("keyword_info") or {}
        rows.append({
            "kw": it.get("keyword"),
            "vol": ki.get("search_volume"),
            "cpc": ki.get("cpc"),
            "comp": ki.get("competition_index"),
        })
    _emit(rows, args.out)


def cmd_volume(args):
    items = dfs.search_volume(args.keywords)
    rows = [
        {
            "kw": it.get("keyword"),
            "vol": it.get("search_volume"),
            "cpc": it.get("cpc"),
            "comp": it.get("competition_index"),
        }
        for it in items
    ]
    rows.sort(key=lambda r: -(r["vol"] or 0))
    _emit(rows, args.out)


def cmd_youtube(args):
    items = dfs.youtube_serp(args.keyword)
    rows = []
    for it in items:
        if it.get("type") != "youtube_video":
            continue
        rows.append({
            "title": it.get("title"),
            "channel": it.get("channel_name"),
            "views": it.get("views_count"),
            "url": it.get("url"),
        })
    _emit(rows, args.out)


def cmd_longtail(args):
    """Pull suggestions for multiple seeds → dedupe → filter for long-tail business intent."""
    seen = {}
    for seed in args.seeds:
        print(f"  pulling: {seed}", file=sys.stderr)
        for it in dfs.keyword_suggestions(seed, limit=1000):
            kw = (it.get("keyword") or "").lower().strip()
            if not kw:
                continue
            ki = it.get("keyword_info") or {}
            vol = ki.get("search_volume") or 0
            cpc = ki.get("cpc")
            if kw not in seen or (seen[kw]["vol"] or 0) < vol:
                seen[kw] = {"kw": kw, "vol": vol, "cpc": cpc}

    out = []
    for kw, d in seen.items():
        if (d["vol"] or 0) < args.min_vol:
            continue
        wc = len(kw.split())
        if wc < args.min_words or wc > args.max_words:
            continue
        if not BIZ_INTENT.search(kw):
            continue
        if EXCLUDE.search(kw):
            continue
        cpc = d["cpc"] or 0
        d["wc"] = wc
        d["score"] = round((d["vol"] or 0) * (1 + min(cpc, 100) / 20))
        out.append(d)
    out.sort(key=lambda r: -r["score"])
    print(f"  → {len(seen)} unique, {len(out)} after filter", file=sys.stderr)
    _emit(out, args.out)


def _emit(rows, out):
    if out:
        Path(out).write_text(json.dumps(rows, indent=2))
        print(f"saved {len(rows)} rows → {out}", file=sys.stderr)
    print(json.dumps(rows, indent=2))


def main():
    p = argparse.ArgumentParser(description="SEO research CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("suggest", help="Get keyword suggestions for one seed")
    s.add_argument("seed")
    s.add_argument("--limit", type=int, default=1000)
    s.add_argument("--out")
    s.set_defaults(func=cmd_suggest)

    v = sub.add_parser("volume", help="Get search volume for given keywords")
    v.add_argument("keywords", nargs="+")
    v.add_argument("--out")
    v.set_defaults(func=cmd_volume)

    y = sub.add_parser("youtube", help="YouTube SERP for one keyword")
    y.add_argument("keyword")
    y.add_argument("--out")
    y.set_defaults(func=cmd_youtube)

    l = sub.add_parser("longtail", help="Multi-seed long-tail business-intent filter")
    l.add_argument("seeds", nargs="+")
    l.add_argument("--min-words", type=int, default=5)
    l.add_argument("--max-words", type=int, default=10)
    l.add_argument("--min-vol", type=int, default=100)
    l.add_argument("--out")
    l.set_defaults(func=cmd_longtail)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
