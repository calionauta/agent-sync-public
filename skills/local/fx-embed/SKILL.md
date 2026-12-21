---
name: fx-embed
description: "Read X/Twitter and Bluesky posts, threads, conversations, profiles, timelines and trends via FxEmbed's free public JSON API (api.fxtwitter.com / api.fxbsky.app). No API key, no login, no cookies. Use for a specific tweet URL, thread, profile, X trends, or Bluesky profile/status/trends; for X keyword search and fallback chains use muse-xkit."
---

# fx-embed — FxEmbed free public API

Run `fx <network> <command> ...` (wrapper around `scripts/fx.py` in this skill).
Everything returns JSON from the public API; no auth required.

## X / Twitter (`api.fxtwitter.com/2`)
- `fx x status <id-or-url>` — one post (text, author, metrics, media, quote)
- `fx x thread <id-or-url>` — thread from root
- `fx x conversation <id-or-url>` — thread + replies
- `fx x user <handle>` — profile
- `fx x trends` — trending topics
- `fx x reposts <id-or-url>` — reposts list
- `fx x quotes <id-or-url>` — quotes (usually 503: X limitation, not a bug)

## Bluesky (`api.fxbsky.app/2`)
- `fx bsky status <handle-or-did>/<rkey>` — one post
- `fx bsky thread <handle-or-did>/<rkey>`
- `fx bsky conversation <handle-or-did>/<rkey>`
- `fx bsky user <handle-or-did>` — profile
- `fx bsky statuses <handle-or-did>` — profile timeline
- `fx bsky followers <handle-or-did>` / `fx bsky following <handle-or-did>`
- `fx bsky trends`

Notes: X search / search users / typeahead / quotes are documented unavailable (503) due to X API limits. Public profile/statuses can transiently 404/500 (fx retries); search X via the `muse-xkit` skill (`xkit search`).
