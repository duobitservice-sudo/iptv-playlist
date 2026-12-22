#!/usr/bin/env python3
"""Collect public IPTV research leads from approved Reddit API and public forum feeds.

This tool records discovery leads only. It does not fetch stream contents, collect
credentials, join private communities, or attempt to bypass access controls.
"""
import csv
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "research_sources.json"
OUT_DIR = ROOT / "research_output"
UA = os.environ.get("RESEARCH_USER_AGENT", "personal-iptv-research/1.0 (respectful public-feed client)")
URL_RE = re.compile(r"https?://[^\s<>\"'\])}]+", re.I)
TERMS = ("trial", "demo", "test stream", "test m3u", "m3u8", "public stream", "free legal")


def request(url, headers=None, data=None, timeout=25):
    h = {"User-Agent": UA, "Accept": "*/*"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read()


def clean(value):
    value = html.unescape(re.sub(r"<[^>]+>", " ", value or ""))
    return re.sub(r"\s+", " ", value).strip()


def extract_urls(text):
    found = []
    for raw in URL_RE.findall(text or ""):
        url = raw.rstrip(".,;:")
        try:
            parsed = urllib.parse.urlsplit(url)
            if parsed.scheme in ("http", "https") and parsed.netloc:
                found.append(url)
        except ValueError:
            pass
    return list(dict.fromkeys(found))


def reddit_token():
    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    if not client_id or not client_secret:
        return None
    auth = (client_id + ":" + client_secret).encode()
    body = urllib.parse.urlencode({"grant_type": "client_credentials"}).encode()
    raw = request(
        "https://www.reddit.com/api/v1/access_token",
        {"Authorization": "Basic " + __import__("base64").b64encode(auth).decode(),
         "Content-Type": "application/x-www-form-urlencoded"},
        body,
    )
    return json.loads(raw).get("access_token")


def reddit_search(config):
    token = reddit_token()
    if not token:
        print("Reddit skipped: set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET for approved API access.")
        return []
    rows = []
    headers = {"Authorization": "Bearer " + token, "Accept": "application/json"}
    for query in config.get("reddit_queries", []):
        params = urllib.parse.urlencode({"q": query, "sort": "new", "t": "month", "limit": 100})
        url = "https://oauth.reddit.com/search?" + params
        try:
            payload = json.loads(request(url, headers).decode("utf-8"))
            for item in payload.get("data", {}).get("children", []):
                post = item.get("data", {})
                permalink = "https://www.reddit.com" + post.get("permalink", "")
                title = clean(post.get("title", ""))
                body = clean(post.get("selftext", ""))
                rows.append({
                    "source_type": "reddit_api", "source": post.get("subreddit_name_prefixed", "Reddit"),
                    "title": title, "summary": body[:1200], "url": permalink,
                    "published_utc": dt.datetime.fromtimestamp(post.get("created_utc", 0), dt.timezone.utc).isoformat(),
                    "candidate_urls": extract_urls(title + " " + body),
                    "query": query, "review_status": "unverified_lead",
                })
        except Exception as exc:
            print("Reddit query failed (" + query + "): " + str(exc), file=sys.stderr)
    return rows


def feed_items(feed_url, label):
    raw = request(feed_url)
    root = ET.fromstring(raw)
    rows = []
    for item in root.iter():
        tag = item.tag.rsplit("}", 1)[-1].lower()
        if tag not in ("item", "entry"):
            continue
        fields = {}
        for child in list(item):
            key = child.tag.rsplit("}", 1)[-1].lower()
            fields[key] = child.attrib.get("href", "") or (child.text or "")
        title = clean(fields.get("title", ""))
        summary = clean(fields.get("description", "") or fields.get("summary", "") or fields.get("content", ""))
        link = fields.get("link", "")
        if not link:
            link = next((c.attrib.get("href", "") for c in list(item)
                         if c.tag.rsplit("}", 1)[-1].lower() == "link"), "")
        if not link:
            continue
        rows.append({
            "source_type": "public_forum_feed", "source": label,
            "title": title, "summary": summary[:1200], "url": link,
            "published_utc": fields.get("pubdate", "") or fields.get("published", "") or fields.get("updated", ""),
            "candidate_urls": extract_urls(title + " " + summary),
            "query": "", "review_status": "unverified_lead",
        })
    return rows


def main():
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    rows = []
    if config.get("reddit_enabled", True):
        rows.extend(reddit_search(config))
    else:
        print("Reddit API collection disabled in research_sources.json.")
    for feed in config.get("public_forum_feeds", []):
        if not feed.get("enabled", True):
            continue
        try:
            rows.extend(feed_items(feed["url"], feed.get("name", feed["url"])))
        except Exception as exc:
            print("Feed failed (" + feed.get("name", feed["url"]) + "): " + str(exc), file=sys.stderr)

    unique = {}
    for row in rows:
        key = row["url"].split("#", 1)[0]
        if key:
            unique[key] = row
    results = sorted(unique.values(), key=lambda x: x.get("published_utc", ""), reverse=True)
    OUT_DIR.mkdir(exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d_%H%M%S_UTC")
    json_path = OUT_DIR / ("research_" + stamp + ".json")
    csv_path = OUT_DIR / ("research_" + stamp + ".csv")
    json_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        fields = ["source_type", "source", "title", "summary", "url", "published_utc", "candidate_urls", "query", "review_status"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in results:
            row = dict(row)
            row["candidate_urls"] = " | ".join(row["candidate_urls"])
            writer.writerow(row)
    print("Saved " + str(len(results)) + " research leads:")
    print("  " + str(json_path))
    print("  " + str(csv_path))
    print("All leads are unverified; review licensing and source permissions before use.")


if __name__ == "__main__":
    main()
