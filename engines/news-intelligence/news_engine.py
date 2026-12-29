"""News Intelligence Engine (shared, v1 candidate).

One dependency-free collector for news-candidate profiles. It reads public RSS/Atom
feeds, normalizes, filters by age, deduplicates, tags and summarizes source health,
then emits a compact JSON bundle. It never calls an AI, never verifies news and never
publishes anything; every row is a candidate for a human or AI editor to verify.

Profiles (breaking news, lifestyle, weekly events ...) are JSON config files owned by
the consuming product. See README.md for the config contract.
"""
import argparse
import hashlib
import json
import re
import sys
import threading
import time
import unicodedata
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

ENGINE_ID = "news-intelligence-engine"
ENGINE_VERSION = "1.0.0-candidate"
SCHEMA_VERSION = 1
UTC = timezone.utc
MAX_BYTES = 2_000_000
USER_AGENT = "NewsIntelligenceEngine/1.0 RSS reader"

ATOM = "{http://www.w3.org/2005/Atom}"
YT = "{http://www.youtube.com/xml/schemas/2015}"
MEDIA = "{http://search.yahoo.com/mrss/}"

# Google News locale parameters. A source may override hl/gl/ceid directly.
GOOGLE_NEWS_LOCALES = {
    "TW": {"hl": "zh-TW", "gl": "TW", "ceid": "TW:zh-Hant"},
    "KR": {"hl": "ko", "gl": "KR", "ceid": "KR:ko"},
    "JP": {"hl": "ja", "gl": "JP", "ceid": "JP:ja"},
    "US": {"hl": "en-US", "gl": "US", "ceid": "US:en"},
    "GLOBAL": {"hl": "en-US", "gl": "US", "ceid": "US:en"},
}

DEFAULT_COLUMNS = ["country", "kind", "title", "publisher", "publishedAt", "candidateUrl",
                   "publisherUrl", "change", "reportedSearchVolume", "relatedNews"]
DEFAULT_VIDEO_HOSTS = ["youtube.com", "youtu.be", "nicovideo.jp", "tv.naver.com", "tv.kakao.com"]
ENVELOPE_KEYS = ("schemaVersion", "profile", "engine", "generatedAt", "validUntil", "candidateOnly",
                 "degraded", "coverage", "sourceHealth", "previousRunAt", "acceptance")


# ---------------------------------------------------------------- small helpers

def utcstamp(value):
    return value.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def parse_time(raw):
    """RFC 822 (RSS) or ISO 8601 (Atom) to an aware UTC datetime; None if unknown."""
    if not raw:
        return None
    try:
        try:
            dt = parsedate_to_datetime(raw)
        except (ValueError, TypeError):
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return dt.astimezone(UTC) if dt.tzinfo else None
    except (ValueError, TypeError, OverflowError):
        return None


def clean(value):
    return " ".join((value or "").split())


def valid_url(value):
    value = clean(value)
    try:
        url = urlsplit(value)
        ok = url.scheme in {"http", "https"} and url.hostname and not url.username and not url.password
        return value if ok else None
    except ValueError:
        return None


def stable_key(*parts):
    return hashlib.sha256("\0".join(str(p) for p in parts).encode()).hexdigest()[:24]


def fold(text):
    """Case- and width-insensitive form used for keyword matching."""
    return unicodedata.normalize("NFKC", text or "").casefold()


def title_key(title):
    """Near-duplicate key: same headline re-posted by another outlet collapses to one."""
    return re.sub(r"[\W_]+", "", fold(title))


def strip_publisher_suffix(title, publisher):
    """Google News appends ' - Publisher' to every title; remove it for dedup and display."""
    if publisher:
        for sep in (" - ", " – ", " | "):
            suffix = sep + publisher
            if title.endswith(suffix) and len(title) > len(suffix):
                return title[: -len(suffix)].rstrip()
    return title


def local_tag(element):
    return element.tag.split("}")[-1]


# ---------------------------------------------------------------- sources

def google_news_url(source):
    """Build a Google News RSS URL from a structured source (no hand-encoded queries)."""
    loc = dict(GOOGLE_NEWS_LOCALES.get(source["country"], GOOGLE_NEWS_LOCALES["GLOBAL"]))
    loc.update({k: source[k] for k in ("hl", "gl", "ceid") if k in source})
    query = source.get("query")
    if not query:
        return "https://news.google.com/rss?" + urlencode(loc)
    if source.get("window"):
        query = f"{query} when:{source['window']}"
    return "https://news.google.com/rss/search?" + urlencode({"q": query, **loc})


def source_url(source):
    stype = source.get("type", "url")
    if stype == "googleNews":
        return google_news_url(source)
    if stype == "youtubeChannel":
        return "https://www.youtube.com/feeds/videos.xml?" + urlencode({"channel_id": source["channelId"]})
    if stype == "url":
        return source["url"]
    raise ValueError(f"unknown source type {stype!r}")


def http_fetch(url, timeout=15):
    req = Request(url, headers={"User-Agent": USER_AGENT,
                                "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml"})
    with urlopen(req, timeout=timeout) as resp:
        raw = resp.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("feed exceeds size limit")
    return raw


def fixture_fetcher(directory):
    """Offline fetcher: reads <directory>/<sourceId>.xml. Missing file behaves like a failed source."""
    directory = Path(directory)

    def fetch(url, timeout=15, source=None):
        path = directory / f"{source['id']}.xml"
        if not path.exists():
            raise FileNotFoundError(f"no fixture for {source['id']}")
        return path.read_bytes()
    fetch.offline = True
    return fetch


# ---------------------------------------------------------------- parsing

def _rss_items(root):
    channel = root.find("channel")
    if channel is None:
        raise ValueError("not an RSS channel")
    for item in channel.findall("item"):
        publisher = item.find("source")
        enclosure = item.find("enclosure")
        yield {
            "title": clean(item.findtext("title")),
            "link": clean(item.findtext("link")),
            "guid": clean(item.findtext("guid")),
            "date": clean(item.findtext("pubDate") or item.findtext("{http://purl.org/dc/elements/1.1/}date")),
            "publisher": clean(publisher.text) if publisher is not None else "",
            "publisherUrl": publisher.get("url", "") if publisher is not None else "",
            "mediaType": (enclosure.get("type", "") if enclosure is not None else "")
                         or ("video" if item.find(f"{MEDIA}content[@medium='video']") is not None else ""),
            "videoId": "",
            "element": item,
        }


def _atom_items(root):
    for entry in root.findall(f"{ATOM}entry"):
        link = ""
        for node in entry.findall(f"{ATOM}link"):
            if node.get("rel", "alternate") == "alternate":
                link = node.get("href", "")
                break
        author = entry.find(f"{ATOM}author")
        video_id = clean(entry.findtext(f"{YT}videoId"))
        yield {
            "title": clean(entry.findtext(f"{ATOM}title")),
            "link": clean(link),
            "guid": clean(entry.findtext(f"{ATOM}id")),
            "date": clean(entry.findtext(f"{ATOM}published") or entry.findtext(f"{ATOM}updated")),
            "publisher": clean(author.findtext(f"{ATOM}name")) if author is not None else "",
            "publisherUrl": clean(author.findtext(f"{ATOM}uri")) if author is not None else "",
            "mediaType": "video" if video_id else "",
            "videoId": video_id,
            "element": entry,
        }


def _trend_fields(element):
    volume = next((clean(ch.text) for ch in element if local_tag(ch) == "approx_traffic"), None)
    related = []
    for child in element:
        if local_tag(child) == "news_item":
            fields = {local_tag(ch): clean(ch.text) for ch in child}
            url = valid_url(fields.get("news_item_url"))
            if url and fields.get("news_item_title"):
                related.append({"title": fields["news_item_title"], "url": url,
                                "publisher": fields.get("news_item_source")})
        if len(related) == 2:
            break
    return volume, related


def video_status(link, source, media_type, video_hosts):
    """'video' only when the feed or URL proves it; otherwise 'unknown' (never 'none')."""
    if source.get("media") == "video" or media_type.startswith("video"):
        return "video"
    host = (urlsplit(link).hostname or "").lower()
    if any(host == h or host.endswith("." + h) for h in video_hosts):
        return "video"
    return "unknown"


def parse_feed(raw, source, now, max_age_hours, video_hosts=DEFAULT_VIDEO_HOSTS):
    root = ET.fromstring(raw)
    if local_tag(root) == "feed":
        items = _atom_items(root)
    elif local_tag(root) == "rss":
        items = _rss_items(root)
    else:
        raise ValueError("not an RSS or Atom feed")
    max_age = timedelta(hours=source.get("maxAgeHours", max_age_hours))
    rows, rejected = [], 0
    for it in items:
        link = valid_url(it["link"])
        published = parse_time(it["date"])
        if not it["title"] or not link:
            rejected += 1
            continue
        if published and (published < now - max_age or published > now + timedelta(minutes=10)):
            rejected += 1
            continue
        country, kind = source["country"], source.get("kind", "news")
        publisher = it["publisher"] or source.get("publisher") or ("Google Trends" if kind == "trend" else None)
        title = strip_publisher_suffix(it["title"], it["publisher"])
        row = {
            "id": stable_key(country, kind, it["guid"] or link),
            "country": country, "language": source.get("language"), "kind": kind,
            "title": title, "candidateUrl": link,
            "publishedAt": utcstamp(published) if published else None,
            "publisher": publisher,
            "publisherUrl": valid_url(it["publisherUrl"]) or source.get("publisherUrl"),
            "sourceId": source["id"],
            "videoStatus": video_status(link, source, it["mediaType"], video_hosts),
            "verification": "candidate_only",
        }
        if it["videoId"]:
            row["videoId"] = it["videoId"]
        if kind == "trend":
            # The reported bucket is not an exact count nor evidence about one event.
            row["reportedSearchVolume"], row["relatedNews"] = _trend_fields(it["element"])
        rows.append(row)
    # Keep feed order (a relevance signal, not a ranking claim); drop exact repeats.
    unique = list({row["id"]: row for row in reversed(rows)}.values())[::-1]
    limit = source.get("limit", 20)
    return unique[:limit], {"available": len(unique), "rejected": rejected, "truncated": len(unique) > limit}


# ---------------------------------------------------------------- enrichment

def match_tags(title, rules):
    text = fold(title)
    return sorted(tag for tag, words in (rules or {}).items() if any(fold(w) in text for w in words))


_MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
_DATE_PATTERNS = [
    re.compile(r"(?:(\d{4})\s*年\s*)?(\d{1,2})\s*月\s*(\d{1,2})\s*日"),         # zh / ja
    re.compile(r"(?:(\d{4})\s*년\s*)?(\d{1,2})\s*월\s*(\d{1,2})\s*일"),         # ko
    re.compile(r"\b(?:(\d{4})[-/.])(\d{1,2})[-/.](\d{1,2})\b"),                  # 2027-01-03
]
_EN_DATE = re.compile(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b"
                      r"(?:,?\s*(\d{4}))?", re.I)


def date_hints(title, today, horizon_days):
    """Dates written in a headline that fall in [today, today+horizon]. A hint, not a fact."""
    found = []
    candidates = []
    for pattern in _DATE_PATTERNS:
        for m in pattern.finditer(title):
            candidates.append((m.group(1), m.group(2), m.group(3)))
    for m in _EN_DATE.finditer(title):
        candidates.append((m.group(3), _MONTHS[m.group(1)[:3].lower()], m.group(2)))
    for year, month, day in candidates:
        month, day = int(month), int(day)
        years = [int(year)] if year else [today.year, today.year + 1]
        for y in years:
            try:
                d = date(y, month, day)
            except ValueError:
                continue
            if today <= d <= today + timedelta(days=horizon_days):
                found.append(d.isoformat())
                break
    return sorted(set(found))


def enrich(row, config, today):
    tags = match_tags(row["title"], config.get("tags"))
    flags = ["excludeHint:" + t for t in match_tags(row["title"], config.get("excludeHints"))]
    if config.get("videoPolicy") == "only" and row["videoStatus"] != "video":
        flags.append("needsVideoCheck")
    row["tags"] = tags
    row["flags"] = flags
    horizon = config.get("dateHintDays")
    if horizon:
        row["dateHints"] = date_hints(row["title"], today, horizon)
    return row


# ---------------------------------------------------------------- collection

def collect_source(source, now, config, fetch):
    health = {"sourceId": source["id"], "country": source["country"], "kind": source.get("kind", "news")}
    try:
        raw = fetch(source_url(source), timeout=config.get("timeoutSeconds", 15), source=source)
        rows, stats = parse_feed(raw, source, now, config["maxAgeHours"],
                                 config.get("videoHosts", DEFAULT_VIDEO_HOSTS))
        health.update(stats, status="ok" if rows else "empty", count=len(rows))
        return rows, health
    except Exception as exc:  # one failed source must never stop the run
        health.update(status="failed", count=0, error=f"{type(exc).__name__}: {str(exc)[:160]}")
        return [], health


def collect_with_fallback(source, now, config, fetch):
    """Try the primary source; on failure or empty, try its declared alternate exactly once."""
    rows, health = collect_source(source, now, config, fetch)
    if rows or not source.get("fallback"):
        return rows, health
    alternate = {**source, **source["fallback"]}
    alternate.pop("fallback", None)
    if "url" in source["fallback"]:
        alternate["type"] = "url"
    rows, state = collect_source(alternate, now, config, fetch)
    state["replaces"] = source["id"]
    state["primaryStatus"] = health["status"]
    if health.get("error"):
        state["primaryError"] = health["error"]
    return rows, state


def _coverage(items, config):
    countries = config.get("countries") or sorted({it["country"] for it in items})
    kinds = config.get("kinds", ["news", "trend"])
    coverage = {c: {k: sum(1 for x in items if x["country"] == c and x["kind"] == k) for k in kinds}
                for c in countries}
    if config.get("tags"):
        for c in countries:
            coverage[c]["tags"] = {t: sum(1 for x in items if x["country"] == c and t in x["tags"])
                                   for t in config["tags"]}
    return coverage


def bundle(config, results, now, previous=None):
    """Merge per-source results: dedup (exact id, then same headline per country), delta vs previous."""
    previous = previous or {}
    old = {it["id"]: it for it in previous.get("items", [])}
    today = (now + timedelta(hours=config.get("utcOffsetHours", 8))).date()
    items, health, seen_ids, seen_titles = [], [], set(), {}
    for rows, state in results:
        health.append(state)
        dupes = 0
        for row in rows:
            tkey = (row["country"], row["kind"], title_key(row["title"]))
            if row["id"] in seen_ids or tkey in seen_titles:
                dupes += 1
                if tkey in seen_titles:
                    seen_titles[tkey]["alsoReportedBy"] = sorted(
                        {*seen_titles[tkey].get("alsoReportedBy", []), row.get("publisher") or row["sourceId"]})
                continue
            seen_ids.add(row["id"])
            row = enrich(dict(row), config, today)
            prior = old.get(row["id"])
            content_hash = stable_key(row["title"], row["publishedAt"], row.get("reportedSearchVolume"),
                                      json.dumps(row.get("relatedNews"), ensure_ascii=False, sort_keys=True))
            row.update(contentHash=content_hash,
                       change="new" if not prior else ("unchanged" if prior.get("contentHash") == content_hash else "updated"))
            seen_titles[tkey] = row
            items.append(row)
        if dupes:
            state["duplicatesDropped"] = dupes
    empty_degrades = config.get("emptyIsDegraded", True)
    degraded = any(s["status"] == "failed" or s.get("replaces") or (empty_degrades and s["status"] == "empty")
                   for s in health)
    return {"schemaVersion": SCHEMA_VERSION, "profile": config["profile"],
            "engine": {"id": ENGINE_ID, "version": ENGINE_VERSION},
            "generatedAt": utcstamp(now),
            "validUntil": utcstamp(now + timedelta(minutes=config.get("validMinutes", 90))),
            "candidateOnly": True, "degraded": degraded, "coverage": _coverage(items, config),
            "sourceHealth": health, "previousRunAt": previous.get("generatedAt"), "items": items}


def evaluate(result, rules):
    """Profile acceptance. Returns {'pass': bool, 'reasons': [...]}; reasons say what is missing."""
    rules = rules or {}
    items, reasons = result["items"], []
    for country, need in (rules.get("minNewsPerCountry") or {}).items():
        have = sum(1 for x in items if x["country"] == country and x["kind"] == "news")
        if have < need:
            reasons.append(f"{country} news {have}<{need}")
    for country, need in (rules.get("minPerCountry") or {}).items():
        have = sum(1 for x in items if x["country"] == country)
        if have < need:
            reasons.append(f"{country} candidates {have}<{need}")
    for tag, need in (rules.get("minPerTag") or {}).items():
        have = sum(1 for x in items if tag in x.get("tags", []))
        if have < need:
            reasons.append(f"tag {tag} {have}<{need}")
    if len(items) < rules.get("minTotal", 1):
        reasons.append(f"total {len(items)}<{rules.get('minTotal', 1)}")
    return {"pass": not reasons, "reasons": reasons}


def compact_bundle(result, columns=None):
    """Lossless candidate projection for the model: envelope + columns/rows, no internal hashes."""
    columns = columns or DEFAULT_COLUMNS
    out = {k: result[k] for k in ENVELOPE_KEYS if k in result}
    out.update({k: result[k] for k in ("runId", "finishedAt", "fixtureMode") if k in result})
    out["columns"] = columns
    out["rows"] = [[item.get(col) for col in columns] for item in result["items"]]
    return out


def spaced(fetch, min_interval):
    """Wrap a fetcher so requests to the same host start at least min_interval seconds apart.
    This spaces requests to avoid 429s; it never retries a throttled request."""
    if not min_interval:
        return fetch
    lock, last = threading.Lock(), {}

    def wrapped(url, timeout=15, source=None):
        host = urlsplit(url).hostname
        with lock:
            start = max(time.monotonic(), last.get(host, 0.0) + min_interval)
            last[host] = start
        delay = start - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        return fetch(url, timeout=timeout, source=source)
    wrapped.offline = getattr(fetch, "offline", False)
    return wrapped


def run(config, fetch=None, previous=None, now=None):
    fetch = fetch or (lambda url, timeout=15, source=None: http_fetch(url, timeout))
    if not getattr(fetch, "offline", False):
        fetch = spaced(fetch, config.get("minIntervalSeconds", 0))
    now = now or datetime.now(UTC)
    with ThreadPoolExecutor(max_workers=config.get("maxWorkers", 3)) as pool:
        results = list(pool.map(lambda s: collect_with_fallback(s, now, config, fetch), config["sources"]))
    result = bundle(config, results, now, previous)
    result["acceptance"] = evaluate(result, config.get("acceptance"))
    result["runId"] = uuid.uuid4().hex
    result["finishedAt"] = utcstamp(datetime.now(UTC))
    if getattr(fetch, "offline", False):
        result["fixtureMode"] = True  # offline fixtures are test data, never news
    return result


def validate_config(config):
    problems = []
    for key in ("profile", "maxAgeHours", "sources"):
        if key not in config:
            problems.append(f"missing {key}")
    ids = [s.get("id") for s in config.get("sources", [])]
    if len(ids) != len(set(ids)):
        problems.append("duplicate source id")
    for s in config.get("sources", []):
        if not s.get("id") or not s.get("country"):
            problems.append(f"source needs id and country: {s}")
            continue
        try:
            source_url(s)
        except (KeyError, ValueError) as exc:
            problems.append(f"{s['id']}: {exc}")
    return problems


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    tmp.replace(path)


def main(argv=None, default_config=None, profiles=None):
    """CLI. Exit 0 when the profile's acceptance passes, 2 when it does not, 1 on bad config."""
    parser = argparse.ArgumentParser(description="News Intelligence Engine candidate collector")
    parser.add_argument("--config", type=Path, default=default_config)
    parser.add_argument("--profile", choices=sorted(profiles or {}), help="shorthand for a known config")
    parser.add_argument("--stdout", action="store_true", help="emit the compact bundle only; no file writes")
    parser.add_argument("--out", type=Path, help="write the full bundle (with hashes) to this file")
    parser.add_argument("--brief-out", type=Path, help="write the compact bundle to this file")
    parser.add_argument("--previous", type=Path, help="previous full bundle, for new/updated/unchanged")
    parser.add_argument("--fixtures", type=Path, help="offline: read <dir>/<sourceId>.xml instead of the network")
    parser.add_argument("--check-config", action="store_true", help="validate the config and exit")
    args = parser.parse_args(argv)
    config_path = profiles[args.profile] if args.profile else args.config
    if not config_path:
        parser.error("specify --config or --profile")
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    problems = validate_config(config)
    if problems or args.check_config:
        print(json.dumps({"config": str(config_path), "problems": problems}, ensure_ascii=False))
        return 1 if problems else 0
    if not (args.out or args.brief_out or args.stdout):
        parser.error("specify --stdout, --out, or --brief-out")
    previous = json.loads(args.previous.read_text(encoding="utf-8")) if args.previous and args.previous.exists() else None
    result = run(config, fetch=fixture_fetcher(args.fixtures) if args.fixtures else None, previous=previous)
    compact = compact_bundle(result, config.get("columns"))
    if args.out:
        write_json(args.out, result)
    if args.brief_out:
        write_json(args.brief_out, compact)
    if args.stdout:
        print(json.dumps(compact, ensure_ascii=False, separators=(",", ":")))
    else:
        print(json.dumps({k: result[k] for k in ("profile", "generatedAt", "degraded", "coverage", "acceptance")},
                         ensure_ascii=False))
    return 0 if result["acceptance"]["pass"] else 2


if __name__ == "__main__":
    sys.exit(main())
