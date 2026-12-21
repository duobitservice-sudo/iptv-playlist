# IPTV playlist

A public TiviMate-compatible M3U playlist automatically assembled from public country playlists.

## Countries
- Albania
- Kosovo
- Italy
- United Kingdom
- United States

The builder aggregates country lists published by [iptv-org/iptv](https://github.com/iptv-org/iptv), adds country group labels, and removes duplicate stream URLs. It does not host streams.

## Automatic updates
GitHub Actions rebuilds and publishes the playlist every 12 hours (UTC). You can also run it manually from **Actions → Update IPTV playlist → Run workflow**.

## Playlist URL
Once the GitHub Pages workflow completes successfully, add this URL to TiviMate:

```
https://duobitservice-sudo.github.io/iptv-playlist/playlist.m3u
```

## Privacy and legal note
This repository and published playlist are public. Anyone with the playlist URL can access it. Do not use this setup for private credentials or streams you are not authorized to redistribute. Only use streams you are legally entitled to access. Stream availability may change at any time.
