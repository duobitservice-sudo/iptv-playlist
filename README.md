# Private TiviMate IPTV playlist

This repository stays private. GitHub Actions rebuilds the combined playlist every 12 hours and commits the latest file as `playlist.m3u`. A Cloudflare Worker serves it only when the request includes your secret path token.

## Countries
- Albania
- Kosovo
- Italy
- United Kingdom
- United States

The builder aggregates public country lists published by [iptv-org/iptv](https://github.com/iptv-org/iptv), adds country group labels, and removes duplicate stream URLs. It does not host streams. Only use streams you are legally entitled to access.

## Cloudflare Worker setup

1. In Cloudflare, open **Workers & Pages** and create a Worker (for example, `private-tivimate-playlist`).
2. Replace the starter Worker code with the contents of `cloudflare-worker.js`, then deploy.
3. Create a GitHub fine-grained personal access token with access limited to this repository and **Contents: Read-only** permission. Do not share this token with anyone.
4. In the Worker settings, add these as **Secrets** (not plain-text variables):
   - `GITHUB_TOKEN`: the fine-grained GitHub token.
   - `ACCESS_TOKEN`: a long random secret (at least 32 random characters). Save it privately; do not commit it to this repository.
5. Save/deploy the Worker again.

Your TiviMate URL will be:

```
https://YOUR-WORKER-SUBDOMAIN.workers.dev/p/YOUR_ACCESS_TOKEN/playlist.m3u
```

Replace the hostname with the Worker URL shown by Cloudflare and replace the token with the exact `ACCESS_TOKEN` secret. Treat this URL like a password. Anyone who obtains it can use it; this is link protection, not hardware-level device locking.

## Automatic updates

GitHub Actions runs every 12 hours (UTC). You can also run **Actions → Update IPTV playlist → Run workflow** manually. The workflow writes the latest generated playlist to the private repository. The Worker reads that file on each request, so TiviMate receives the latest committed version.

## Troubleshooting

- A 404 from the Worker usually means the URL path/token does not exactly match `/p/ACCESS_TOKEN/playlist.m3u`.
- A 502 means the Worker cannot read the private GitHub file. Check that the GitHub token is still valid and has repository **Contents: Read-only** access.
- Test the URL in a browser; a valid response begins with `#EXTM3U`.
