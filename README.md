# IPTV playlist

One TiviMate-compatible M3U playlist automatically assembled from public country playlists.

## Countries
- Albania
- Kosovo
- Italy
- United Kingdom
- United States

The builder aggregates country lists published by [iptv-org/iptv](https://github.com/iptv-org/iptv), adds country group labels, and removes duplicate stream URLs. It does not host streams.

## Automatic updates
GitHub Actions runs every 12 hours (UTC). You can also run it manually from **Actions → Update IPTV playlist → Run workflow**.

## Enable GitHub Pages
1. Open **Settings → Pages**.
2. Under **Build and deployment**, select **GitHub Actions** as the source.
3. Open **Actions** and run **Update IPTV playlist** once.
4. Once deployment succeeds, use this URL in TiviMate:

```
https://duobitservice-sudo.github.io/iptv-playlist/playlist.m3u
```

## Important
Only use streams you are legally entitled to access. Inclusion in a public index does not establish ownership, licensing, or permission to redistribute. Stream availability may change at any time.
