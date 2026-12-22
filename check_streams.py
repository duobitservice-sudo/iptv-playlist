#!/usr/bin/env python3
"""Check playlist URL reachability and HLS manifest syntax; never alters the playlist."""
import argparse
import concurrent.futures
import csv
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

UA = "personal-iptv-stream-checker/1.0"


def parse_playlist(path):
    text = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    rows, current = [], None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("#EXTINF:"):
            current = line.split(",", 1)[-1].strip() or "Unnamed channel"
        elif line.startswith(("http://", "https://")):
            rows.append({"name": current or "Unnamed channel", "url": line})
            current = None
    return rows


def check_one(row, timeout):
    url = row["url"]
    req = urllib.request.Request(
        url, headers={"User-Agent": UA, "Range": "bytes=0-8191", "Accept": "*/*"}
    )
    checked = dt.datetime.now(dt.timezone.utc).isoformat()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            data = response.read(8192)
            status = response.status
            content_type = response.headers.get("Content-Type", "")
            final_url = response.geturl()
        is_hls = ".m3u8" in url.lower() or "mpegurl" in content_type.lower()
        manifest_ok = None
        note = "HTTP reachable; media playback not verified"
        if is_hls:
            sample = data.decode("utf-8-sig", errors="replace").lstrip()
            manifest_ok = sample.startswith("#EXTM3U")
            note = "HLS manifest detected" if manifest_ok else "HLS URL responded but manifest header was not found"
        return {
            **row, "status": "reachable" if 200 <= status < 300 and manifest_ok is not False else "review",
            "http_status": status, "content_type": content_type, "hls_manifest": manifest_ok,
            "final_url": final_url, "checked_utc": checked, "note": note,
        }
    except urllib.error.HTTPError as exc:
        reason = "HTTP " + str(exc.code)
    except Exception as exc:
        reason = type(exc).__name__ + ": " + str(exc)[:240]
    return {
        **row, "status": "unreachable", "http_status": "", "content_type": "",
        "hls_manifest": None, "final_url": "", "checked_utc": checked, "note": reason,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("playlist", nargs="?", default="public/playlist.m3u")
    parser.add_argument("--timeout", type=int, default=12)
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--out-dir", default="reports")
    args = parser.parse_args()

    rows = parse_playlist(args.playlist)
    if not rows:
        print("No stream URLs found in " + args.playlist, file=sys.stderr)
        return 2
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        results = list(pool.map(lambda row: check_one(row, args.timeout), rows))

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d_%H%M%S_UTC")
    json_path = out_dir / ("stream_check_" + stamp + ".json")
    csv_path = out_dir / ("stream_check_" + stamp + ".csv")
    json_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    fields = ["name", "url", "status", "http_status", "content_type", "hls_manifest", "final_url", "checked_utc", "note"]
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)

    good = sum(r["status"] == "reachable" for r in results)
    review = sum(r["status"] == "review" for r in results)
    bad = sum(r["status"] == "unreachable" for r in results)
    print(f"Checked {len(results)} entries: {good} reachable, {review} review, {bad} unreachable.")
    print("Reports: " + str(json_path) + " and " + str(csv_path))
    print("Reachable means HTTP/HLS manifest response only, not confirmed playback or licensing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
