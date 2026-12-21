#!/usr/bin/env python3
"""Combine public IPTV-org country M3U lists into one TiviMate playlist."""
import os
import re
import sys
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

COUNTRIES = [
    ("Albania", "al"),
    ("Kosovo", "xk"),
    ("Italy", "it"),
    ("United Kingdom", "gb"),
    ("United States", "us"),
]
BASE = "https://iptv-org.github.io/iptv/countries/{}.m3u"
USER_AGENT = "iptv-playlist-builder/1.0"


def fetch(code):
    req = Request(BASE.format(code), headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=45) as response:
        return response.read().decode("utf-8-sig", errors="replace")


def entries(text, country):
    info = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#EXTINF:"):
            info = line
        elif line.startswith("http://") or line.startswith("https://"):
            if info:
                if 'group-title="' in info:
                    info = re.sub(r'group-title="([^"]*)"',
                                  lambda m: 'group-title="' + country + ' / ' + m.group(1) + '"',
                                  info, count=1)
                else:
                    info += ' group-title="' + country + '"'
                yield info, line
            info = None


def main():
    result, seen, failures = [], set(), []
    for country, code in COUNTRIES:
        try:
            count = 0
            for info, url in entries(fetch(code), country):
                if url not in seen:
                    seen.add(url)
                    result.append((info, url))
                    count += 1
            print(f"{country}: {count} unique streams")
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            failures.append(country)
            print(f"WARNING: {country}: {exc}", file=sys.stderr)

    if not result:
        print("No streams collected; refusing to publish an empty playlist.", file=sys.stderr)
        return 1

    os.makedirs("public", exist_ok=True)
    with open("public/playlist.m3u", "w", encoding="utf-8", newline="\n") as out:
        out.write("#EXTM3U\n")
        for info, url in result:
            out.write(info + "\n" + url + "\n")
    print(f"Wrote {len(result)} streams.")
    if failures:
        print("Unavailable country sources: " + ", ".join(failures))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
