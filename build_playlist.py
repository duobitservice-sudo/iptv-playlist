#!/usr/bin/env python3
"""Build a personal M3U from iptv-org country lists and public Albanian stream leads.

Extra entries are discovery candidates, not uptime or licensing guarantees.
Only keep streams you are authorized to watch and use.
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
USER_AGENT = "iptv-playlist-builder/2.0"

# Publicly indexed Albanian-language stream leads. Direct HLS endpoints only;
# pages, social-media URLs and subscription/tokenized links are intentionally omitted.
# Discovery references: Free-TV/IPTV Albania list and FreeIPTV Albanian directory.
EXTRA_ALBANIAN = [
    {
        "name": "A2 CNN",
        "url": "https://tv.a2news.com/live/smil:a2cnnweb.stream.smil/playlist.m3u8",
        "id": "A2CNN.al", "logo": "https://i.imgur.com/TgO3Lzi.png", "group": "Albania",
    },
    {
        "name": "Syri TV",
        "url": "https://stream.syritv.al/SyriTV/index.m3u8",
        "id": "Syri.al", "logo": "https://i.imgur.com/4zVyj1M.png", "group": "Albania / News",
    },
    {
        "name": "AlbKanale Music TV",
        "url": "https://albportal.net/albkanalemusic.m3u8",
        "id": "AlbKanaleMusicTV.al", "logo": "https://i.imgur.com/JdKxscs.png", "group": "Albania",
    },
    {
        "name": "Euronews Albania",
        "url": "https://gjirafa-video-live.gjirafa.net/gjvideo-live/2dw-zuf-1c9-pxu/index.m3u8",
        "id": "EuronewsAlbania.al", "logo": "https://i.imgur.com/Skf6vdi.png", "group": "Albania / News",
    },
    {
        "name": "News 24",
        "url": "https://tv.balkanweb.com/news24/livestream/playlist.m3u8",
        "id": "News24.al", "logo": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2d/News_24_%28Albania%29.svg/512px-News_24_%28Albania%29.svg.png", "group": "Albania / News",
    },
    {
        "name": "Vizion Plus",
        "url": "https://tringliveviz.akamaized.net/delta/105/out/u/qwaszxerdfcvrtryuy.m3u8",
        "id": "VizionPlus.al", "logo": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/fc/Vizion_Plus.svg/500px-Vizion_Plus.svg.png", "group": "Albania",
    },
    {
        "name": "Zjarr TV",
        "url": "https://zjarr.future.al/hls/playlist.m3u8",
        "id": "ZjarrTV.al", "logo": "", "group": "Albania / General",
    },
    {
        "name": "TV7 Albania",
        "url": "https://rpn3.bozztv.com/albaniatv/Med7-TV7Tirana/index.m3u8",
        "id": "TV7Albania.al", "logo": "https://i.imgur.com/k9WqPLZ.png", "group": "Albania / General",
    },
    {
        "name": "Alpo TV",
        "url": "https://5d00db0e0fcd5.streamlock.net/7236/7236/playlist.m3u8",
        "id": "AlpoTV.al", "logo": "https://i.imgur.com/Pr4ixiA.png", "group": "Albania / General",
    },
    {
        "name": "CNA",
        "url": "https://live1.mediadesk.al/cnatvlive.m3u8",
        "id": "CNA.al", "logo": "https://i.imgur.com/X3ukD5t.png", "group": "Albania / News",
    },
    {
        "name": "Ora News",
        "url": "https://live1.mediadesk.al/oranews.m3u8",
        "id": "OraNews.al", "logo": "https://i.imgur.com/ILZY5bJ.png", "group": "Albania / News",
    },
    {
        "name": "Tropoja TV",
        "url": "https://live.prostream.al/al/smil:tropojatv.smil/playlist.m3u8",
        "id": "TropojaTelevizion.al", "logo": "", "group": "Albania",
    },
    {
        "name": "Kanali 7",
        "url": "https://fe.tring.al/delta/105/out/u/1200_1.m3u8",
        "id": "Kanali7.al", "logo": "https://i.imgur.com/rL2v9pM.png", "group": "Albania / General",
    },
    {
        "name": "Panorama TV",
        "url": "http://198.244.188.94/panorama/livestream/playlist.m3u8",
        "id": "PanoramaTV.al", "logo": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/24/Panorama_logo.svg/500px-Panorama_logo.svg.png", "group": "Albania / News",
    },
    {
        "name": "Report TV",
        "url": "https://deb10stream.duckdns.org/hls/stream.m3u8",
        "id": "ReportTV.al", "logo": "https://i.imgur.com/yuRDJYY.png", "group": "Albania / News",
    },
    {
        "name": "NTV",
        "url": "https://protokolldns.xyz/ntv.l.i.v.e5547892023/index.m3u8",
        "id": "NTV.al", "logo": "", "group": "Albania",
    },
    {
        "name": "TV Johaniter",
        "url": "https://protokolldns.xyz/johaniterweb44547dsd/index.m3u8",
        "id": "TVJohaniter.al", "logo": "", "group": "Albania",
    },
    {
        "name": "Fieri TV",
        "url": "https://live.fieritv.com/hls/fieritv/index.m3u8",
        "id": "FieriTv.al", "logo": "", "group": "Albania",
    },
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
                if country == "Albania":
                    # Keep every Albanian channel in one TiviMate group.
                    if 'group-title="' in info:
                        info = re.sub(r'group-title="[^"]*"', 'group-title="Albania"', info, count=1)
                    else:
                        info += ' group-title="Albania"'
                elif 'group-title="' in info:
                    info = re.sub(
                        r'group-title="([^"]*)"',
                        lambda m: 'group-title="' + country + ' / ' + m.group(1) + '"',
                        info, count=1,
                    )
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
    for channel in EXTRA_ALBANIAN:
        url = channel["url"]
        if url in seen:
            continue
        seen.add(url)
        attrs = [
            'tvg-id="' + channel["id"] + '"',
            'tvg-country="AL"',
            'tvg-language="Albanian"',
            'group-title="Albania"',
        ]
        if channel.get("logo"):
            attrs.insert(0, 'tvg-logo="' + channel["logo"] + '"')
        info = '#EXTINF:-1 ' + " ".join(attrs) + "," + channel["name"]
        result.append((info, url))
        extra_count += 1

    if not result:
        print("No streams collected; refusing to write an empty playlist.", file=sys.stderr)
        return 1

    os.makedirs("public", exist_ok=True)
    with open("public/playlist.m3u", "w", encoding="utf-8", newline="\n") as out:
        out.write("#EXTM3U\n")
        for info, url in result:
            out.write(info + "\n" + url + "\n")
    print(f"Albanian extra candidates added: {extra_count}")
    print(f"Wrote {len(result)} unique streams to public/playlist.m3u.")
    if failures:
        print("Unavailable country sources: " + ", ".join(failures))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
