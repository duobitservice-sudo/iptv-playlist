#!/usr/bin/env python3
"""Combine public IPTV-org country M3U lists with extra Albanian stream candidates.

Extra streams are publicly listed candidates, not uptime or licensing guarantees.
Review them periodically and remove any stream you are not authorized to use.
"""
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
USER_AGENT = "iptv-playlist-builder/1.1"

# Additional Albanian-language news, public-interest and music stream leads.
# Sources: broadcaster/player domains and publicly indexed IPTV directories/forums.
# Some streams may be geo-restricted, temporary, or withdrawn by their operators.
EXTRA_ALBANIAN = [
    ('A2 CNN', 'https://tv.a2news.com/live/smil:a2cnnweb.stream.smil/playlist.m3u8'),
    ('Syri TV', 'https://stream.syritv.al/live/syritv/playlist.m3u8'),
    ('AlbKanale Music TV', 'https://albportal.net/albkanalemusic.m3u8'),
    ('Euronews Albania', 'https://gjirafa-video-live.gjirafa.net/gjvideo-live/2dw-zuf-1c9-pxu/index.m3u8'),
    ('News24 Albania', 'https://tv.balkanweb.com/news24/livestream/playlist.m3u8'),
    ('Vizion Plus', 'https://tringliveviz.akamaized.net/delta/105/out/u/qwaszxerdfcvrtryuy.m3u8'),
    ('Zjarr TV', 'https://zjarr.future.al/hls/playlist.m3u8'),
    ('TV7 Albania', 'https://vs.sednastream.com:1936/tv7/tv7/playlist.m3u8'),
    ('Alpo TV', 'https://vs.sednastream.com:1936/alportv/alportv/playlist.m3u8'),
]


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
        elif line.startswith(("http://", "https://")):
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

    extra_count = 0
    for name, url in EXTRA_ALBANIAN:
        if url not in seen:
            seen.add(url)
            info = (f'#EXTINF:-1 tvg-country="AL" tvg-language="Albanian" '
                    f'group-title="Albania / Extra candidates",{name}')
            result.append((info, url))
            extra_count += 1
    print(f"Albania extra candidates: {extra_count}")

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
