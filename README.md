# Personal IPTV playlist and research toolkit

A personal playlist builder and source-research toolkit. It does not host or proxy streams. The generated playlist is written locally; there is deliberately no public deployment workflow.

## Build the TiviMate M3U

Requirements: Python 3.10+; no third-party packages.

```bash
python build_playlist.py
```

This combines country lists from [iptv-org/iptv](https://github.com/iptv-org/iptv) (Albania, Kosovo, Italy, UK and US) with additional Albanian-language HLS candidates. It writes `public/playlist.m3u`.

The Albanian additions include news, music, general and regional candidates (A2 CNN, Syri TV, AlbKanale Music TV, Euronews Albania, News 24, Vizion Plus, Zjarr TV, TV7 Albania, Alpo TV, CNA, Ora News, Tropoja TV, Kanali 7, Panorama TV and Report TV). These are discovery leads from publicly indexed channel lists, not guarantees of operator authorization, availability or playback. Some may be geo-restricted, unstable or withdrawn. Check rights and access terms before use.

## Check stream availability

After building:

```bash
python check_streams.py public/playlist.m3u
```

Reports are written to `reports/` as CSV and JSON. The checker:
- Makes a bounded HTTP range request with a timeout and concurrency limit.
- Checks HLS manifest headers when an HLS URL responds.
- Records HTTP status, content type, redirects, check time and error notes.
- Does not remove or rewrite channels automatically.

**Important:** a reachable URL or valid HLS manifest does not prove that video playback works in TiviMate, nor that a stream is licensed for redistribution. A stream can also block automated checks while still working in an app.

## GitHub validation

The `Build and check playlist` workflow runs weekly or manually and uploads a short-lived report artifact. It does not deploy a playlist, publish research reports, or commit generated files.

## Research collector: Reddit and public forums

Run:

```bash
python research_discovery.py
```

The collector uses the official Reddit OAuth API if approved credentials are configured, and reads public RSS/Atom feeds listed in `research_sources.json`. Results are unverified leads stored locally under `research_output/`.

Set `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` locally only if your API use is approved. Add public forum RSS/Atom feeds that permit automated access. For private communities, use only an official API/export/feed you are authorized to access; this project does not log in or bypass access controls.

## TiviMate

In TiviMate, choose **Settings → Playlists → Add Playlist → M3U Playlist** and point it to a playlist URL you control, or transfer the locally generated `public/playlist.m3u` to your own private web hosting. GitHub Pages deployment is intentionally not enabled because this project was configured as a personal research tool.

## Privacy and responsible use

- Research output, stream-check reports, local credentials and Python cache are git-ignored.
- No stream URLs are proxied or rehosted by this project.
- The GitHub repository itself remains public unless its visibility is changed in repository settings. Do not commit private URLs, credentials or personal notes.
- Only use streams and trials you are authorized to access. Public forum posts are leads, not proof of rights, safety or availability.
