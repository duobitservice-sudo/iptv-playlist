# Personal IPTV playlist and research toolkit

This repository combines the existing public-channel playlist builder with a **local-only research collector**. It is intended for personal research; it does not publish collected research reports or host streams.

## Existing playlist builder

`python build_playlist.py` combines public country lists from [iptv-org/iptv](https://github.com/iptv-org/iptv) for Albania, Kosovo, Italy, the United Kingdom, and the United States. It writes `public/playlist.m3u` locally. The script does not host or proxy streams.

## Research collector: Reddit and public forums

Run:

```bash
python research_discovery.py
```

The collector:
- Searches Reddit using the official OAuth API, if API credentials are configured.
- Reads public RSS/Atom feeds that you add to `research_sources.json`.
- Extracts discussion links and candidate stream URLs mentioned in public posts.
- Deduplicates results and saves timestamped JSON and CSV reports in `research_output/`.
- Marks all discoveries as `unverified_lead`; it does not claim that an offer is legitimate or a stream is authorized/working.

### Reddit API setup

Create an app through Reddit's official developer process and use credentials only if your intended API use is approved. Set these environment variables locally:

- `REDDIT_CLIENT_ID`
- `REDDIT_CLIENT_SECRET`

Optional: set `RESEARCH_USER_AGENT` to a descriptive app name and contact string. Do not commit credentials. Without approved API credentials, Reddit collection is skipped.

### Add forums

Edit `research_sources.json` and replace the disabled example with public RSS/Atom feed URLs from forums that permit automated feed access. For private forums, use only an official API/export or feed you are authorized to access; this collector does not log in, bypass access controls, or scrape members-only pages.

## Privacy and publishing

- Research reports and local credentials are excluded by `.gitignore`.
- No workflow automatically uploads reports or deploys a playlist.
- Run scripts on your own computer to keep reports local.
- The GitHub repository itself is still public unless you change its visibility in GitHub repository settings. Do not commit private links, credentials, or personal research.
- If GitHub Pages was previously enabled, disable it under **Settings → Pages** to remove the old published site. Removing the old scheduled workflow prevents future automated deployments but does not necessarily remove an already deployed Pages site.

## Responsible use

Only use streams and trials you are authorized to access. A post mentioning a trial or M3U URL is only a lead, not proof of licensing, safety, or availability. Do not use found credentials, bypass subscriptions, or redistribute streams without permission.
