# Security Policy

## Supported versions

discord-music is pre-release. Only the `main` branch of this repository
(the latest pinned commit) is supported; older commits and the interim
fork branch receive fixes only when their successors land.

## Reporting a vulnerability

Please report suspected vulnerabilities **privately** rather than in a
public issue:

- Preferred: GitHub private vulnerability reporting — the repository's
  **Security** tab → **Report a vulnerability**.
- If that is unavailable, open a minimal public issue saying you would
  like private contact, without exploit details, and the maintainer will
  follow up.

Include: affected component (player, panel, gateway handler, cache),
versions/commits, and a reproduction outline. No credentials, tokens, or
private server details are needed — and please don't send any.

## Scope notes for reviewers/operators

- User-supplied URLs are passed to `yt-dlp`/`ffmpeg` as subprocess
  arguments (never through a shell). URL normalization rejects
  loopback/link-local hosts in canonical and `inet_aton` numeric spellings
  (decimal/hex/octal/short forms), IPv4-mapped IPv6, embedded-IP
  wildcard-DNS names, and direct-media hosts resolving to such addresses
  (redirect/DNS-rebinding races remain a residual risk at validation
  time); private-network (RFC1918) media links are allowed, so only
  enable the bot in servers you trust.
- The download cache is **off by default**; when enabled it stores audio
  files and loudnorm sidecars under `<HERMES_HOME>/discord-music/cache/`.
- Per-guild state (queue, settings, stats) is JSON under
  `<HERMES_HOME>/discord-music/<guild_id>.json`.
- The plugin handles no Discord tokens or API keys of its own and sends
  no telemetry. Blocking `--enable`/`--allow-removed` style overrides do
  not apply here; the plugin is inert until the upstream seam exists.
- Panel/gateway actions are gated by the Hermes instance's own Discord
  allowlist, same as slash commands.

## Rights-holder inquiries

This repository contains code only — no music, lyrics, or artwork is
hosted here. If you are a rights holder with a concern about this
project, please open a minimal GitHub issue (no infringing material
attached) or use the private reporting path above. Valid concerns will
be reviewed promptly and the relevant feature removed or altered as
appropriate.

## Response

This is a maintainer-run project with best-effort response times. Confirmed
issues will be fixed in the fork branch first, synced here, and noted in
`CHANGELOG.md`.
