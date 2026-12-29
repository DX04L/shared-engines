"""Offline unit tests for the shared News Intelligence Engine. Run: python3 -m unittest -v"""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date, datetime, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import news_engine as ne  # noqa: E402

NOW = datetime(2026, 12, 29, 5, tzinfo=timezone.utc)
SRC = {"id": "tw-news", "country": "TW", "language": "zh-TW", "kind": "news", "limit": 12, "url": "https://example.com/feed"}
CFG = {"profile": "breaking-news", "maxAgeHours": 24, "countries": ["TW", "KR", "JP"], "sources": [SRC],
       "acceptance": {"minNewsPerCountry": {"TW": 1, "KR": 1, "JP": 1}}}
RSS = b"""<rss><channel>
<item><title>Candidate - Example</title><link>https://example.com/a</link><guid>abc</guid><pubDate>Tue, 29 Dec 2026 04:00:00 GMT</pubDate><source url="https://example.com">Example</source></item>
<item><title>Candidate</title><link>https://example.com/a</link><guid>abc</guid><pubDate>Tue, 29 Dec 2026 04:00:00 GMT</pubDate></item>
<item><title>Stale</title><link>https://example.com/b</link><pubDate>Sat, 26 Dec 2026 00:00:00 GMT</pubDate></item>
<item><title>Bad URL</title><link>javascript:foo</link></item>
</channel></rss>"""
ATOM = b"""<feed xmlns="http://www.w3.org/2005/Atom" xmlns:yt="http://www.youtube.com/xml/schemas/2015">
<entry><id>yt:video:XYZ</id><yt:videoId>XYZ</yt:videoId><title>\xe8\xa1\x8c\xe5\x88\x97\xe3\x81\xae\xe5\xba\x97</title>
<link rel="alternate" href="https://www.youtube.com/watch?v=XYZ"/><author><name>ANNnewsCH</name></author>
<published>2026-12-29T03:00:00+00:00</published></entry></feed>"""


def static_fetch(mapping):
    def fetch(url, timeout=15, source=None):
        value = mapping[source["id"]]
        if isinstance(value, Exception):
            raise value
        return value
    return fetch


class ParsingTest(unittest.TestCase):
    def test_rss_age_dedup_and_publisher_suffix(self):
        rows, stats = ne.parse_feed(RSS, SRC, NOW, 24)
        self.assertEqual(len(rows), 1)
        self.assertEqual(stats["rejected"], 2)
        self.assertEqual(rows[0]["title"], "Candidate")
        self.assertEqual(rows[0]["publisher"], "Example")
        self.assertEqual(rows[0]["publishedAt"], "2026-12-29T04:00:00Z")
        self.assertEqual(rows[0]["verification"], "candidate_only")
        self.assertEqual(rows[0]["videoStatus"], "unknown")

    def test_atom_youtube_is_video(self):
        src = {"id": "jp-ann", "country": "JP", "type": "youtubeChannel", "channelId": "UC0", "media": "video"}
        rows, _ = ne.parse_feed(ATOM, src, NOW, 72)
        self.assertEqual(rows[0]["videoStatus"], "video")
        self.assertEqual(rows[0]["videoId"], "XYZ")
        self.assertEqual(rows[0]["publisher"], "ANNnewsCH")

    def test_video_host_detection_without_feed_hint(self):
        self.assertEqual(ne.video_status("https://youtu.be/x", {}, "", ne.DEFAULT_VIDEO_HOSTS), "video")
        self.assertEqual(ne.video_status("https://news.google.com/x", {}, "", ne.DEFAULT_VIDEO_HOSTS), "unknown")

    def test_trend_metadata(self):
        src = dict(SRC, kind="trend", id="tw-trends")
        xml = (b'<rss xmlns:h="http://example.com/ns"><channel><item><title>Topic</title>'
               b'<link>https://example.com/trend</link><h:approx_traffic>1000+</h:approx_traffic>'
               b'<h:news_item><h:news_item_title>Related</h:news_item_title>'
               b'<h:news_item_url>https://example.com/story</h:news_item_url></h:news_item></item></channel></rss>')
        rows, _ = ne.parse_feed(xml, src, NOW, 24)
        self.assertEqual(rows[0]["reportedSearchVolume"], "1000+")
        self.assertEqual(rows[0]["relatedNews"][0]["url"], "https://example.com/story")
        self.assertIsNone(rows[0]["publishedAt"])

    def test_rejects_non_feed(self):
        with self.assertRaises(ValueError):
            ne.parse_feed(b"<html/>", SRC, NOW, 24)


class SourceTest(unittest.TestCase):
    def test_google_news_search_url_is_encoded(self):
        url = ne.source_url({"id": "x", "country": "JP", "type": "googleNews", "query": "外国人観光客 行列", "window": "3d"})
        q = parse_qs(urlsplit(url).query)
        self.assertEqual(q["q"], ["外国人観光客 行列 when:3d"])
        self.assertEqual(q["ceid"], ["JP:ja"])

    def test_google_news_top_url(self):
        url = ne.source_url({"id": "x", "country": "KR", "type": "googleNews"})
        self.assertTrue(url.startswith("https://news.google.com/rss?"))

    def test_config_validation(self):
        self.assertEqual(ne.validate_config(CFG), [])
        bad = {"profile": "p", "maxAgeHours": 1, "sources": [{"id": "a", "country": "TW", "type": "nope"}, {"id": "a", "country": "TW", "url": "u"}]}
        problems = ne.validate_config(bad)
        self.assertIn("duplicate source id", problems)
        self.assertTrue(any("unknown source type" in p for p in problems))


class EnrichmentTest(unittest.TestCase):
    def test_tags_are_width_and_case_insensitive(self):
        self.assertEqual(ne.match_tags("ＴＯＫＹＯ 行列グルメ", {"food": ["グルメ"], "city": ["tokyo"], "x": ["none"]}), ["city", "food"])

    def test_date_hints_within_horizon(self):
        today = date(2026, 12, 29)
        self.assertEqual(ne.date_hints("1月3日開幕 東京オートサロン", today, 7), ["2027-01-03"])
        self.assertEqual(ne.date_hints("1월 2일 개최", today, 7), ["2027-01-02"])
        self.assertEqual(ne.date_hints("Festival opens Jan 4th", today, 7), ["2027-01-04"])
        self.assertEqual(ne.date_hints("3月15日 公開", today, 7), [])
        self.assertEqual(ne.date_hints("2026-12-31 countdown", today, 7), ["2026-12-31"])

    def test_video_policy_only_flags_but_never_drops(self):
        cfg = dict(CFG, videoPolicy="only", excludeHints={"entertainment": ["アイドル"]})
        row = ne.enrich({"title": "アイドル 行列", "videoStatus": "unknown"}, cfg, date(2026, 12, 29))
        self.assertIn("needsVideoCheck", row["flags"])
        self.assertIn("excludeHint:entertainment", row["flags"])


class BundleTest(unittest.TestCase):
    def test_delta_partial_and_compact(self):
        rows, _ = ne.parse_feed(RSS, SRC, NOW, 24)
        prior = ne.bundle(CFG, [(rows, {"status": "ok"})], NOW)
        self.assertEqual(prior["items"][0]["change"], "new")
        later = ne.bundle(CFG, [(rows, {"status": "ok"}), ([], {"status": "failed"})], NOW, prior)
        self.assertEqual(later["items"][0]["change"], "unchanged")
        self.assertTrue(later["degraded"])
        self.assertEqual(later["coverage"]["JP"]["news"], 0)
        brief = ne.compact_bundle(later)
        self.assertEqual(brief["columns"], ne.DEFAULT_COLUMNS)
        row = dict(zip(brief["columns"], brief["rows"][0]))
        self.assertEqual(row["candidateUrl"], rows[0]["candidateUrl"])
        self.assertNotIn("contentHash", json.dumps(brief))

    def test_cross_outlet_headline_dedup(self):
        a = {"id": "1", "country": "JP", "kind": "news", "title": "大雪で運休、各地に影響", "publishedAt": None, "publisher": "NHK", "sourceId": "s1", "videoStatus": "unknown"}
        b = dict(a, id="2", title="大雪で運休 各地に影響！", publisher="TBS", sourceId="s2")
        result = ne.bundle(CFG, [([a], {"status": "ok"}), ([b], {"status": "ok"})], NOW)
        self.assertEqual(len(result["items"]), 1)
        self.assertEqual(result["items"][0]["alsoReportedBy"], ["TBS"])
        self.assertEqual(result["sourceHealth"][1]["duplicatesDropped"], 1)

    def test_empty_source_degrades_only_when_configured(self):
        self.assertTrue(ne.bundle(CFG, [([], {"status": "empty"})], NOW)["degraded"])
        self.assertFalse(ne.bundle(dict(CFG, emptyIsDegraded=False), [([], {"status": "empty"})], NOW)["degraded"])

    def test_acceptance_reports_what_is_missing(self):
        result = {"items": [{"country": "TW", "kind": "news", "tags": ["food"]}]}
        verdict = ne.evaluate(result, {"minNewsPerCountry": {"TW": 1, "KR": 1}, "minPerTag": {"travel": 1}, "minTotal": 2})
        self.assertFalse(verdict["pass"])
        self.assertEqual(verdict["reasons"], ["KR news 0<1", "tag travel 0<1", "total 1<2"])


class CollectTest(unittest.TestCase):
    def test_fallback_runs_once_and_marks_degraded(self):
        source = dict(SRC, fallback={"id": "tw-ttv-news", "url": "https://example.com/rss", "publisher": "TTV"})
        fetch = static_fetch({"tw-news": OSError("429"), "tw-ttv-news": RSS})
        rows, state = ne.collect_with_fallback(source, NOW, CFG, fetch)
        self.assertEqual(len(rows), 1)
        self.assertEqual(state["replaces"], "tw-news")
        self.assertIn("429", state["primaryError"])
        self.assertTrue(ne.bundle(CFG, [(rows, state)], NOW)["degraded"])

    def test_one_failed_source_never_stops_run(self):
        cfg = dict(CFG, sources=[SRC, dict(SRC, id="kr-news", country="KR")])
        result = ne.run(cfg, fetch=static_fetch({"tw-news": RSS, "kr-news": ValueError("boom")}), now=NOW)
        self.assertEqual([s["status"] for s in result["sourceHealth"]], ["ok", "failed"])
        self.assertFalse(result["acceptance"]["pass"])
        self.assertTrue(result["runId"])

    def test_cli_fixture_mode_is_marked_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "tw-news.xml").write_bytes(RSS.replace(b"29 Dec 2026", ne.datetime.now(ne.UTC).strftime("%d %b %Y").encode()))
            cfg_path = d / "cfg.json"
            cfg_path.write_text(json.dumps(dict(CFG, acceptance={"minNewsPerCountry": {"TW": 1}})))
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = ne.main(["--config", str(cfg_path), "--fixtures", str(d), "--stdout"])
            out = json.loads(buf.getvalue())
            self.assertEqual(code, 0)
            self.assertTrue(out["fixtureMode"])
            self.assertEqual(out["engine"]["id"], ne.ENGINE_ID)
            cfg_path.write_text(json.dumps(CFG))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(ne.main(["--config", str(cfg_path), "--fixtures", str(d), "--stdout"]), 2)
                self.assertEqual(ne.main(["--config", str(cfg_path), "--check-config"]), 0)

    def test_same_host_requests_are_spaced_never_retried(self):
        calls = []

        def fetch(url, timeout=15, source=None):
            calls.append((url, ne.time.monotonic()))
            raise OSError("HTTP Error 429")
        with patch.object(ne.time, "sleep") as sleep:
            wrapped = ne.spaced(fetch, 1.5)
            for _ in range(3):
                with self.assertRaises(OSError):
                    wrapped("https://news.google.com/rss", source={"id": "x"})
            wrapped_other = wrapped
            with self.assertRaises(OSError):
                wrapped_other("https://trends.google.com/rss", source={"id": "y"})
        self.assertEqual(len(calls), 4)  # one call per request: no retry
        delays = [c.args[0] for c in sleep.call_args_list]
        self.assertEqual(len(delays), 2)  # 2nd and 3rd same-host calls waited; other host did not
        self.assertTrue(all(d > 1.0 for d in delays))

    def test_network_fetch_is_size_limited(self):
        class Resp(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return False
        with patch.object(ne, "urlopen", return_value=Resp(b"x" * (ne.MAX_BYTES + 5))):
            with self.assertRaises(ValueError):
                ne.http_fetch("https://example.com")


if __name__ == "__main__":
    unittest.main()
