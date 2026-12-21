export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const expectedPath = "/p/" + env.ACCESS_TOKEN + "/playlist.m3u";

    if (!env.ACCESS_TOKEN || url.pathname !== expectedPath) {
      return new Response("Not found", { status: 404 });
    }
    if (!env.GITHUB_TOKEN) {
      return new Response("Playlist service is not configured", { status: 503 });
    }

    const apiUrl = "https://api.github.com/repos/duobitservice-sudo/iptv-playlist/contents/playlist.m3u?ref=main";
    const upstream = await fetch(apiUrl, {
      headers: {
        "Authorization": "Bearer " + env.GITHUB_TOKEN,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "private-tivimate-playlist"
      },
      cf: { cacheTtl: 0, cacheEverything: false }
    });

    if (!upstream.ok) {
      return new Response("Playlist source unavailable (" + upstream.status + ")", {
        status: 502,
        headers: { "Cache-Control": "no-store" }
      });
    }

    const file = await upstream.json();
    if (!file.content || file.encoding !== "base64") {
      return new Response("Invalid playlist source", { status: 502 });
    }

    const binary = Uint8Array.from(
      atob(file.content.replace(/\s/g, "")),
      character => character.charCodeAt(0)
    );
    const playlist = new TextDecoder("utf-8").decode(binary);
    if (!playlist.startsWith("#EXTM3U")) {
      return new Response("Playlist format validation failed", { status: 502 });
    }

    return new Response(playlist, {
      headers: {
        "Content-Type": "audio/x-mpegurl; charset=utf-8",
        "Cache-Control": "no-store, no-cache, must-revalidate",
        "X-Content-Type-Options": "nosniff"
      }
    });
  }
};
