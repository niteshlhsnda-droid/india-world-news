#!/usr/bin/env python3
"""India + World News — story collector and genuineness scorer.

Mirrors ~/workspace/bollywood-buzz/generate.py and
~/workspace/patna-news-watch/generate.py (same clustering, genuineness
badges, brief builder, thumbnail step). India first (~80%), world second
(~20%) and every world story is flagged `needs_india_angle` so the poster
must state the India impact before it can post.

Sources: Google News RSS (India / world / PTI / ANI queries) + direct
outlet RSS (The Hindu, Indian Express, NDTV, India Today, Hindustan
Times, Times of India, PIB, BBC, Al Jazeera, AP where public) +
curated.json hand-verified items. No API key needed. Dead feeds are
skipped with a log line, never fatal.

Genuineness = independent-outlet corroboration heuristic ONLY:
    3+ outlets -> "verified"   2 -> "corroborated"   1 -> "single"
This is NOT absolute truth — see README.md and the on-site disclaimer.

Usage: python3 generate.py [--no-rss]
Requires only the Python standard library (+ Pillow via tools/).
Writes are EPERM-safe: temp file in same dir + os.replace.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

BASE = dt.datetime.now(dt.timezone.utc)
SEVEN_DAYS_AGO = BASE - dt.timedelta(days=7)
HERE = os.path.dirname(os.path.abspath(__file__))
MAX_STORIES = 90          # keep site + hourly image sync light
WORLD_SHARE_CAP = 0.25    # India-first: world stories <= ~25% of the list

# (feed name, url, scope)  scope: "india" | "world" (feed-level hint;
# per-story scope is re-derived from headline/feed mix below)
RSS_FEEDS = [
    ("Google News — India",
     "https://news.google.com/rss/search?q=India&hl=en-IN&gl=IN&ceid=IN%3Aen", "india"),
    ("Google News — India (Hindi)",
     "https://news.google.com/rss/search?q=%E0%A4%AD%E0%A4%BE%E0%A4%B0%E0%A4%A4&hl=hi-IN&gl=IN&ceid=IN%3Ahi", "india"),
    ("Google News — PTI",
     "https://news.google.com/rss/search?q=site%3Aptinews.com+OR+%22Press+Trust+of+India%22&hl=en-IN&gl=IN&ceid=IN%3Aen", "india"),
    ("Google News — ANI",
     "https://news.google.com/rss/search?q=site%3Aaninews.in&hl=en-IN&gl=IN&ceid=IN%3Aen", "india"),
    ("Google News — India economy",
     "https://news.google.com/rss/search?q=India+economy+OR+Sensex+OR+RBI&hl=en-IN&gl=IN&ceid=IN%3Aen", "india"),
    ("Google News — World",
     "https://news.google.com/rss/search?q=world+news&hl=en-IN&gl=IN&ceid=IN%3Aen", "world"),
    ("The Hindu", "https://www.thehindu.com/news/national/feeder/default.rss", "india"),
    ("The Hindu — World", "https://www.thehindu.com/news/international/feeder/default.rss", "world"),
    ("The Indian Express", "https://indianexpress.com/section/india/feed/", "india"),
    ("The Indian Express — World", "https://indianexpress.com/section/world/feed/", "world"),
    ("NDTV", "https://feeds.feedburner.com/ndtvnews-india-news", "india"),
    ("NDTV — World", "https://feeds.feedburner.com/ndtvnews-world-news", "world"),
    ("India Today", "https://www.indiatoday.in/rss/1206514", "india"),
    ("Hindustan Times", "https://www.hindustantimes.com/feeds/rss/india-news/rssfeed.xml", "india"),
    ("Hindustan Times — World", "https://www.hindustantimes.com/feeds/rss/world-news/rssfeed.xml", "world"),
    ("Times of India", "https://timesofindia.indiatimes.com/rssfeeds/-2128936835.cms", "india"),
    ("Times of India — World", "https://timesofindia.indiatimes.com/rssfeeds/296589292.cms", "world"),
    ("PIB", "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3", "india"),
    ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml", "world"),
    ("BBC Asia", "https://feeds.bbci.co.uk/news/world/asia/rss.xml", "world"),
    ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml", "world"),
    ("AP News", "https://feeds.apnews.com/rss/apf-topnews", "world"),
]

MANUAL_MERGES = []  # same format as bollywood-buzz: (date, [kws], into, headline)
MIN_RSS_OUTLETS = 2

STOPWORDS = set("""
a an the and or of to in on for with at by from as is are was were be been has
have had will would can could should who what when where how why this that these
those it its into over after before between during under news today live india
indian s
""".split())

TOPIC_KEYWORDS = {
    "economy": ["economy", "sensex", "nifty", "rbi", "inflation", "gdp", "rupee",
                "stock market", "shares", "budget", "gst", "trade deal", "tariff",
                "exports", "imports", "oil price", "crude", "gold price", "jobs data"],
    "defence": ["army", "navy", "air force", "iaf", "defence", "defense", "missile",
                "border", "lac", "loc", "drdo", "fighter jet", "warship", "submarine",
                "terror", "militant", "ceasefire", "military"],
    "science": ["isro", "space", "satellite", "rocket", "moon", "mars", "ai ",
                "artificial intelligence", "climate", "monsoon", "cyclone", "earthquake",
                "researchers", "vaccine", "health", "disease", "covid"],
    "sport": ["cricket", "ipl", "test match", "odi", "t20", "football", "hockey",
              "olympic", "medal", "chess", "badminton", "tennis", "world cup",
              "bcci", "kohli", "rohit sharma", "bumrah"],
    "diaspora": ["diaspora", "nri", "indian-origin", "indian origin", "overseas indian",
                 "h-1b", "h1b", "visa", "green card", "deport", "indian student",
                 "indian american", "indo-"],
}
# scope topics india/world are added separately; diaspora implies world+India angle.
INDIA_MARKERS = ["india", "indian", "delhi", "mumbai", "modi", "bharat", "rupee",
                 "sensex", "isro", "bcci", "lok sabha", "rajya sabha", "parliament"]


def atomic_write_json(path, data):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path) or ".",
                               prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def fetch_rss():
    """Return list of {title, link, published, outlet, feed, scope}."""
    items = []
    for feed_name, url, scope in RSS_FEEDS:
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "india-world-news/1.0"})
            with urllib.request.urlopen(req, timeout=25) as resp:
                root = ET.fromstring(resp.read())
            n = 0
            for it in root.iter("item"):
                title = (it.findtext("title") or "").strip()
                link = (it.findtext("link") or "").strip()
                src_el = it.find("source")
                outlet = (src_el.text.strip() if src_el is not None and src_el.text
                          else feed_name.replace(" — World", "").replace(" — India", ""))
                pub = None
                pub_txt = it.findtext("pubDate")
                if pub_txt:
                    try:
                        pub = parsedate_to_datetime(pub_txt)
                    except Exception:
                        pub = None
                if title and link:
                    items.append({"title": title, "link": link, "published": pub,
                                  "outlet": outlet, "feed": feed_name, "scope": scope})
                    n += 1
            print(f"  RSS ok: {feed_name} ({n} items, {len(items)} total)",
                  file=sys.stderr)
        except Exception as exc:
            print(f"  RSS failed: {feed_name}: {exc}", file=sys.stderr)
    return items


def tokens(text):
    words = re.findall(r"[a-zA-Z\u0900-\u097F]{4,}", text.lower())
    return {w for w in words if w not in STOPWORDS}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def cluster_items(items):
    """Single-link clustering of RSS items by headline token overlap."""
    clusters, used = [], [False] * len(items)
    toks = [tokens(i["title"]) for i in items]
    for i, item in enumerate(items):
        if used[i]:
            continue
        used[i] = True
        cluster = [item]
        changed = True
        while changed:
            changed = False
            for j, other in enumerate(items):
                if used[j]:
                    continue
                if any(jaccard(toks[j], tokens(m["title"])) >= 0.25
                       for m in cluster):
                    used[j] = True
                    cluster.append(other)
                    toks[j] = toks[j] | tokens(other["title"])
                    changed = True
        clusters.append(cluster)
    return clusters


def tag_topics(text, scope):
    low = " " + text.lower() + " "
    found = [scope]
    for t, kws in TOPIC_KEYWORDS.items():
        if any(k in low for k in kws):
            found.append(t)
    return found


def outlet_key(outlet):
    o = outlet.lower()
    o = re.sub(r"\s*\(.*?\)\s*", " ", o)
    o = re.sub(r"^(facebook|instagram|youtube|x|threads)\s+", "", o)
    o = re.sub(r"[^a-z0-9 ]", "", o)
    return re.sub(r"\s+", " ", o).strip()


def type_for_url(url, declared="news"):
    u = (url or "").lower()
    if "facebook.com" in u or "fb.watch" in u:
        return "facebook"
    if "instagram.com" in u:
        return "instagram"
    if "youtube.com" in u or "youtu.be" in u:
        return "youtube"
    if "x.com" in u or "twitter.com" in u:
        return "x"
    if "threads.com" in u or "threads.net" in u:
        return "threads"
    return declared or "news"


def genuineness(source_count):
    if source_count >= 3:
        return "verified", "Verified"
    if source_count == 2:
        return "corroborated", "Corroborated"
    return "single", "Single source"


DEVANAGARI = re.compile(r"[\u0900-\u097F]")


def _strip_outlet_suffix(h: str) -> str:
    h = h.strip()
    for sep in (" | ", " — ", " – "):
        if sep in h:
            h = h.rsplit(sep, 1)[0].strip()
    m = re.search(r"\s+-\s+([A-Z][A-Za-z. ]{1,40})$", h)
    if m and len(h) - m.start() < 45:
        h = h[: m.start()].strip()
    return h


def _sentence_case(s: str) -> str:
    s = s.strip()
    if not s:
        return s
    return s[0].upper() + s[1:] if not DEVANAGARI.search(s) else s


def _ensure_period(s: str) -> str:
    s = s.rstrip()
    if not s.endswith((".", "!", "?", "।")):
        s += "।" if DEVANAGARI.search(s) else "."
    return s


def _reporting_line(outlets: list, hindi: bool) -> str:
    uniq = list(dict.fromkeys(outlets))
    n = len(uniq)
    if hindi:
        if n == 1:
            return f"अब तक {uniq[0]} ने इस ख़बर को प्रकाशित किया है।"
        if n == 2:
            return f"इसे {uniq[0]} और {uniq[1]} ने रिपोर्ट किया है।"
        return (f"इसे {n} मीडिया संस्थानों ने कवर किया है, जिनमें "
                f"{uniq[0]} और {uniq[1]} शामिल हैं।")
    if n == 1:
        return f"So far carried by {uniq[0]}."
    if n == 2:
        return f"Covered by {uniq[0]} and {uniq[1]}."
    return f"Covered by {n} outlets, including {uniq[0]} and {uniq[1]}."


def build_brief(story: dict) -> str:
    """Brief derived ONLY from collected data — never copies source text,
    never invents facts. World stories carry the India-angle flag line."""
    headline = story.get("headline", "").strip()
    hindi = bool(DEVANAGARI.search(headline))
    core = _strip_outlet_suffix(headline)
    parts = [_ensure_period(_sentence_case(core))]
    if story.get("needs_india_angle"):
        parts.append("दुनिया की ख़बर — भारत पर असर के साथ।" if hindi
                     else "World story — read it for the India impact.")
    outlets = [s.get("outlet", "").strip() for s in story.get("sources", [])]
    outlets = [o for o in outlets if o]
    if outlets:
        parts.append(_reporting_line(outlets, hindi))
    return " ".join(parts)


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:60] or "story"


def story_scope(cluster_titles: str, feed_scopes: list) -> str:
    """India if any India feed carried it or headline names India markers
    from a world feed (diaspora/India-impact world stories stay 'world'
    only when no India feed picked them up)."""
    if "india" in feed_scopes:
        return "india"
    return "world"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-rss", action="store_true")
    args = ap.parse_args()

    curated_path = os.path.join(HERE, "curated.json")
    curated = []
    if os.path.exists(curated_path):
        curated = json.load(open(curated_path, encoding="utf-8"))
    print(f"Loaded {len(curated)} curated items", file=sys.stderr)

    rss_items = [] if args.no_rss else fetch_rss()
    fresh = [i for i in rss_items
             if i["published"] is None or i["published"] >= SEVEN_DAYS_AGO]
    print(f"{len(fresh)} RSS items within 7 days", file=sys.stderr)

    stories = []
    for c in curated:
        scope = c.get("scope", "india")
        stories.append({
            "headline": c["headline"], "summary": c["summary"],
            "date": c["date"], "scope": scope,
            "topics": c.get("topics") or tag_topics(
                c["headline"] + " " + c["summary"], scope),
            "sources": [{"outlet": s["outlet"],
                         "type": type_for_url(s["url"], s.get("type")),
                         "url": s["url"]} for s in c["sources"]],
            "curated_tokens": tokens(c["headline"]), "is_curated": True,
        })

    matched = [False] * len(fresh)
    for s in stories:
        for i, r in enumerate(fresh):
            if matched[i]:
                continue
            if jaccard(s["curated_tokens"], tokens(r["title"])) >= 0.25:
                if not any(src["url"] == r["link"] for src in s["sources"]):
                    s["sources"].append({"outlet": r["outlet"], "type": "news",
                                         "url": r["link"]})
                matched[i] = True

    unmatched = [r for i, r in enumerate(fresh) if not matched[i]]
    for cluster in cluster_items(unmatched):
        rep = max(cluster, key=lambda x: len(x["title"]))
        pub_dates = [x["published"] for x in cluster if x["published"]]
        titles = " ".join(x["title"] for x in cluster)
        scope = story_scope(titles, [x.get("scope", "india") for x in cluster])
        stories.append({
            "headline": rep["title"], "summary": "",
            "date": (max(pub_dates).date().isoformat() if pub_dates
                     else BASE.date().isoformat()),
            "scope": scope, "topics": tag_topics(rep["title"], scope),
            "sources": [{"outlet": x["outlet"], "type": "news",
                         "url": x["link"]} for x in cluster],
            "curated_tokens": tokens(rep["title"]), "is_curated": False,
        })

    def outlet_count(s):
        return len({outlet_key(x["outlet"]) for x in s["sources"]})
    before = len(stories)
    stories = [s for s in stories
               if s["is_curated"] or outlet_count(s) >= MIN_RSS_OUTLETS]
    print(f"  filtered {before} -> {len(stories)} stories "
          f"(RSS-only need >={MIN_RSS_OUTLETS} outlets)", file=sys.stderr)

    out_stories = []
    for s in stories:
        seen_urls, uniq_sources = set(), []
        for src in s["sources"]:
            if src["url"] in seen_urls:
                continue
            seen_urls.add(src["url"])
            uniq_sources.append(src)
        outlets = {outlet_key(x["outlet"]) for x in uniq_sources}
        g_key, g_label = genuineness(len(outlets))
        low = s["headline"].lower()
        has_india_marker = any(m in low for m in INDIA_MARKERS)
        story_out = {
            "id": slugify(s["headline"]),
            "headline": s["headline"],
            "summary": s["summary"],
            "date": s["date"],
            "scope": s["scope"],
            "topics": s["topics"],
            "needs_india_angle": s["scope"] == "world",
            "india_angle_in_headline": has_india_marker,
            "sources": uniq_sources,
            "source_count": len(outlets),
            "genuineness": g_key,
            "genuineness_label": g_label,
        }
        story_out["brief"] = build_brief(story_out)
        out_stories.append(story_out)

    # Newest first; India before world on the same date; stronger
    # corroboration first within that.
    out_stories.sort(key=lambda x: (x["date"],
                                    1 if x["scope"] == "india" else 0,
                                    x["source_count"]), reverse=True)

    # India-first cap: world <= ~25% of the published list.
    india = [s for s in out_stories if s["scope"] == "india"]
    world = [s for s in out_stories if s["scope"] == "world"]
    max_world = int(len(india) * WORLD_SHARE_CAP / (1 - WORLD_SHARE_CAP)) \
        if india else len(world)
    kept_world = world[:max_world] if india else world
    print(f"  scope mix: {len(india)} india, {len(world)} world "
          f"-> keeping {len(kept_world)} world", file=sys.stderr)
    keep_ids = {id(s) for s in india} | {id(s) for s in kept_world}
    out_stories = [s for s in out_stories if id(s) in keep_ids][:MAX_STORIES]

    # Duplicate-id disambiguation (same lesson as Patna/Bollywood).
    by_id: dict[str, list[dict]] = {}
    for st in out_stories:
        by_id.setdefault(st["id"], []).append(st)
    for base, group in by_id.items():
        if len(group) < 2:
            continue
        group.sort(key=lambda st: st["headline"])
        for st in group[1:]:
            digest = hashlib.sha1(st["headline"].encode("utf-8")).hexdigest()[:6]
            st["id"] = f"{base}-{digest}"
    used: dict[str, int] = {}
    for st in out_stories:
        if st["id"] in used:
            used[st["id"]] += 1
            st["id"] = f"{st['id']}-{used[st['id']]}"
        else:
            used[st["id"]] = 1

    data = {
        "generated_at": BASE.strftime("%Y-%m-%d %H:%M UTC"),
        "generated_at_ist": (BASE + dt.timedelta(hours=5, minutes=30)
                             ).strftime("%d %b %Y, %I:%M %p IST"),
        "story_count": len(out_stories),
        "india_count": sum(1 for s in out_stories if s["scope"] == "india"),
        "world_count": sum(1 for s in out_stories if s["scope"] == "world"),
        "method": ("RSS (Google News + direct outlet feeds) + hand-verified "
                   "collection; genuineness = count of independent outlets "
                   "per story; world stories flagged needs_india_angle"),
        "stories": out_stories,
    }
    data_path = os.path.join(HERE, "data.json")
    prev_images = {}
    try:
        for s in json.load(open(data_path, encoding="utf-8")).get("stories", []):
            if s.get("image"):
                prev_images[s["id"]] = (s["image"], s.get("image_kind", "photo"),
                                        s.get("image_credit", ""))
    except Exception:
        pass
    for s in out_stories:
        if s["id"] in prev_images and os.path.exists(os.path.join(HERE, prev_images[s["id"]][0])):
            s["image"], s["image_kind"], s["image_credit"] = prev_images[s["id"]]
    atomic_write_json(data_path, data)
    counts = {}
    for st in out_stories:
        counts[st["genuineness"]] = counts.get(st["genuineness"], 0) + 1
    print(f"Wrote data.json: {len(out_stories)} stories {counts} "
          f"(india {data['india_count']}, world {data['world_count']})",
          file=sys.stderr)

    try:
        sys.path.insert(0, os.path.join(HERE, "tools"))
        from fetch_story_images import ensure_images
        img_counts = ensure_images(out_stories)
        atomic_write_json(data_path, data)
        print(f"Story images: {img_counts}", file=sys.stderr)
    except Exception as e:
        print(f"Story images skipped: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
