"""Fetch recent papers for a topic from arXiv, OpenAlex, and Semantic Scholar as JSON.

Usage:
  python search.py "query one" "query two" [--since 2025-12-01 | --months 12]
                   [--max 40] [--sources arxiv,openalex] [--out papers.json]

arXiv returns the newest preprints. OpenAlex returns the most cited works in the window,
journals and conferences included. Anonymous OpenAlex search is rate-limited under load;
the script waits out each Retry-After, and OPENALEX_API_KEY lifts the limit. Semantic Scholar (`s2`) is opt-in: without S2_API_KEY
its shared pool answers 429 most of the time.

Prints a JSON array of papers, newest first, deduplicated across queries and sources:
  {"n", "title", "authors", "date", "venue", "citations", "arxiv_id", "url", "abstract",
   "sources", "queries"}
`venue` and `citations` are null for arXiv-only hits. With --out, the JSON goes to that
file, rewritten after each query, and stdout gets one line per paper: n, date, citations,
venue, title.

Exit codes: 0 papers printed (failed requests are reported on stderr), 1 no papers,
2 every request failed.
"""

import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ARXIV_API = "https://export.arxiv.org/api/query"
OPENALEX_API = "https://api.openalex.org/works"
S2_API = "https://api.semanticscholar.org/graph/v1/paper/search"
S2_FIELDS = "title,authors,publicationDate,year,venue,citationCount,externalIds,url,abstract"
ATOM = {"a": "http://www.w3.org/2005/Atom"}
USER_AGENT = "dstack-trend/0.1"


class SourceFailed(Exception):
    pass


def get(url: str, headers: dict | None = None, retries: int = 3) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503) and attempt < retries - 1:
                # OpenAlex rate-limits anonymous search and names the wait (30-40 s observed).
                wait = exc.headers.get("Retry-After", "")
                time.sleep(min(int(wait), 90) + 1 if wait.isdigit() else 5 * (attempt + 1))
                continue
            raise SourceFailed(f"HTTP {exc.code} from {url.split('?')[0]}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt < retries - 1:
                time.sleep(5)
                continue
            raise SourceFailed(f"{exc} from {url.split('?')[0]}") from exc
    raise SourceFailed(url)


def arxiv(query: str, since: dt.date, limit: int) -> list[dict]:
    terms = " AND ".join(f'all:"{w}"' if " " in w else f"all:{w}" for w in split_query(query))
    window = f"submittedDate:[{since:%Y%m%d}0000 TO {dt.date.today():%Y%m%d}2359]"
    params = {
        "search_query": f"({terms}) AND {window}",
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "max_results": str(limit),
    }
    root = ET.fromstring(get(f"{ARXIV_API}?{urllib.parse.urlencode(params)}"))
    papers = []
    for e in root.findall("a:entry", ATOM):
        arxiv_id = re.sub(r"v\d+$", "", e.findtext("a:id", "", ATOM).rsplit("/abs/", 1)[-1])
        papers.append({
            "title": squash(e.findtext("a:title", "", ATOM)),
            "authors": [squash(a.findtext("a:name", "", ATOM)) for a in e.findall("a:author", ATOM)],
            "date": e.findtext("a:published", "", ATOM)[:10],
            "venue": None,
            "citations": None,
            "arxiv_id": arxiv_id,
            "url": f"https://arxiv.org/abs/{arxiv_id}",
            "abstract": squash(e.findtext("a:summary", "", ATOM)),
        })
    return papers


def openalex(query: str, since: dt.date, limit: int) -> list[dict]:
    terms = " AND ".join(f'"{w}"' if " " in w else w for w in split_query(query))
    params = {
        "filter": f"title_and_abstract.search:{terms},from_publication_date:{since:%Y-%m-%d}",
        "sort": "cited_by_count:desc",
        "per-page": str(min(limit, 200)),
        "select": "title,publication_date,cited_by_count,primary_location,ids,authorships,abstract_inverted_index",
    }
    if os.environ.get("OPENALEX_API_KEY"):
        params["api_key"] = os.environ["OPENALEX_API_KEY"]
    data = json.loads(get(f"{OPENALEX_API}?{urllib.parse.urlencode(params)}"))
    papers = []
    for w in data.get("results") or []:
        doi = (w.get("ids") or {}).get("doi") or ""
        m = re.search(r"arxiv\.(\d{4}\.\d{4,5})", doi, re.I)
        arxiv_id = m.group(1) if m else None
        venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
        papers.append({
            "title": squash(w.get("title") or ""),
            "authors": [(a.get("author") or {}).get("display_name", "") for a in w.get("authorships") or []],
            "date": w.get("publication_date") or "",
            "venue": None if (venue or "").lower() == "arxiv" else venue,
            "citations": w.get("cited_by_count"),
            "arxiv_id": arxiv_id,
            "url": f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else doi or None,
            "abstract": unindex(w.get("abstract_inverted_index")),
        })
    return papers


def unindex(inverted: dict | None) -> str:
    """OpenAlex ships abstracts as {word: [positions]}."""
    if not inverted:
        return ""
    words = sorted((pos, word) for word, positions in inverted.items() for pos in positions)
    return " ".join(word for _, word in words)


def s2(query: str, since: dt.date, limit: int) -> list[dict]:
    params = {
        "query": query,
        "publicationDateOrYear": f"{since:%Y-%m-%d}:",
        "fields": S2_FIELDS,
        "limit": str(min(limit, 100)),
    }
    key = os.environ.get("S2_API_KEY")
    data = json.loads(get(f"{S2_API}?{urllib.parse.urlencode(params)}", {"x-api-key": key} if key else None))
    papers = []
    for p in data.get("data") or []:
        ids = p.get("externalIds") or {}
        arxiv_id = ids.get("ArXiv")
        date = p.get("publicationDate") or (f"{p['year']}" if p.get("year") else "")
        papers.append({
            "title": squash(p.get("title") or ""),
            "authors": [a.get("name", "") for a in p.get("authors") or []],
            "date": date,
            "venue": p.get("venue") or None,
            "citations": p.get("citationCount"),
            "arxiv_id": arxiv_id,
            "url": f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else p.get("url"),
            "abstract": squash(p.get("abstract") or ""),
        })
    return papers


def split_query(query: str) -> list[str]:
    """Quoted phrases stay whole; other words become separate AND terms."""
    return [a or b for a, b in re.findall(r'"([^"]+)"|(\S+)', query)]


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def key_of(p: dict) -> str:
    return p["arxiv_id"] or re.sub(r"[^a-z0-9]", "", p["title"].lower())


def merge(found: dict, paper: dict, source: str, query: str) -> None:
    k = key_of(paper)
    if k not in found:
        found[k] = {**paper, "sources": [], "queries": []}
    cur = found[k]
    # Semantic Scholar knows the venue and citations; arXiv knows the exact submission date.
    for field in ("venue", "citations", "abstract"):
        if cur[field] in (None, "") and paper[field] not in (None, ""):
            cur[field] = paper[field]
    if source == "arxiv":
        cur["date"] = paper["date"]
    for lst, v in ((cur["sources"], source), (cur["queries"], query)):
        if v not in lst:
            lst.append(v)


def ranked(found: dict) -> list[dict]:
    papers = sorted(found.values(), key=lambda p: p["date"], reverse=True)
    return [{"n": i, **p} for i, p in enumerate(papers, 1)]


def save(path: str, papers: list[dict]) -> None:
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(json.dumps(papers, ensure_ascii=False, indent=1))
    os.replace(tmp, path)


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("queries", nargs="+")
    ap.add_argument("--since", type=dt.date.fromisoformat)
    ap.add_argument("--months", type=int, default=12)
    ap.add_argument("--max", type=int, default=40, help="results per query per source")
    ap.add_argument("--sources", default="arxiv,openalex")
    ap.add_argument("--out")
    a = ap.parse_args()
    since = a.since or dt.date.today() - dt.timedelta(days=round(a.months * 30.44))
    fetchers = {"arxiv": arxiv, "openalex": openalex, "s2": s2}
    sources = [s for s in a.sources.split(",") if s in fetchers]

    found: dict[str, dict] = {}
    ok, failed = set(), set()
    for query in a.queries:
        for source in sources:
            try:
                for paper in fetchers[source](query, since, a.max):
                    merge(found, paper, source, query)
                ok.add(source)
            except (SourceFailed, ET.ParseError, json.JSONDecodeError) as exc:
                failed.add(source)
                print(f"[{source}] {query!r}: {exc}", file=sys.stderr)
            if source == "arxiv":
                time.sleep(3)  # arXiv API terms: one request every 3 seconds
        if a.out:
            save(a.out, ranked(found))  # a run killed by a timeout keeps the queries already done

    papers = ranked(found)
    if a.out:
        save(a.out, papers)
        for p in papers:
            print(f"{p['n']}	{p['date']}	{p['citations'] if p['citations'] is not None else '-'}"
                  f"	{p['venue'] or 'arXiv'}	{p['title']}")
    else:
        print(json.dumps(papers, ensure_ascii=False, indent=1))
    print(f"{len(papers)} papers since {since}; sources with results: {sorted(ok)}; "
          f"sources with a failed request: {sorted(failed)}", file=sys.stderr)
    if not ok:
        sys.exit(2)
    sys.exit(0 if papers else 1)


if __name__ == "__main__":
    main()
