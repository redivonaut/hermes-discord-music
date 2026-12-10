# Changelog

All notable changes to discord-music are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/), and versions follow
[Semantic Versioning](https://semver.org/). Catalog entries pin an exact
commit SHA, so every release below corresponds to one pinned commit.

## [Unreleased]

### Added

- Scaffold extraction of the playback engine (`music_player.py`), the
  persistent panel (`music_panel.py`), and plugin locales from the working
  in-core implementation on the `music-youtube` branch of
  [redivonaut/hermes-agent](https://github.com/redivonaut/hermes-agent).
  `register()` is intentionally inert until the upstream platform
  voice-extension seam exists (see `DESIGN.md`).
- CI workflow for PRs and `main`: byte-compile, conservative ruff checks, and
  plugin metadata drift checks on Python 3.11 and 3.13 (local addition, not
  synced from the fork).
- README badges for CI status, license, version, Python floor, and Hermes
  Agent platform (docs only; the version/Python badges read `pyproject.toml`
  on `main`, so they cannot drift from the metadata CI validates).
- CodeQL security scanning for Python on PRs, `main`, and weekly: GitHub
  code-scanning alerts over the synced modules (local addition, not synced
  from the fork). First run on the PR branch reported zero open alerts;
  README gained the matching CodeQL status badge.
- README polish (docs only): TL;DR quickstart + collapsible contents,
  example session transcript, panel-at-a-glance table, mermaid playback
  diagram, and a roadmap checklist.
- Documentation/code audit fixes (from a full docs-vs-code review):
  teardown close now preserves the paused flag across graceful restarts
  (it was reset before persist); `voice-sessions.json` added to
  persistence and Rule 13 disclosures; restart auto-resume behavior
  corrected (rejoin + resume at 0:00 unless paused/empty/no human);
  typed-only vs panel verbs clarified (`recent`/`recommend` have no
  buttons); `/music lyrics` enable-vs-toggle asymmetry, conditional radio
  readout, bare-preset behavior, bare `/music`, the 30s forward/rewind
  default, sleep limits, and playlist caps documented; `music_duck_gain`
  config row; permissions completed (View Channel, Read Message History);
  `studio` added to preset locale strings in fork + plugin and stale
  `panel_sent` dropped from plugin locales; `requires-python` capped
  `<3.15`.

### Changed (synced from the in-core implementation)

- Panel compacted to three rows (add / transport / seek) with Pause and
  Resume merged into one state-flipping toggle; restart, queue modes,
  stats, duplicate blocking, and system controls moved behind a **More**
  button into a short-lived ephemeral panel.
- Lyrics are now synced in the panel embed: timed lines (LRCLIB synced
  lyrics, then timed captions) load in the background per track and the
  highlighted window advances line-by-line with playback, instead of
  posting the full lyrics as a message.
- Track artwork is shown as a full-width banner image, and the
  now-playing block is a monospace radio-tuner code block (progress
  needle, lyric window, VOL/PRESET/AUTOPLAY/LOOP/SLEEP readout) under the
  clickable title.
- Rich presence no longer shows the requester name (it is a public
  profile surface); artwork/avatar assets are now sent as `mp:external`
  media-proxy refs, which Discord clients actually resolve (bare image
  URLs were silently dropped). The panel title and voice-channel status
  line now share the 🎧 emoji ("🎧 Music Panel" / "🎧 {title}"; ⏸ while
  paused).
- Periodic progress-tick panel refreshes keep the tuner needle and
  elapsed time moving between track events.
- Duplicate blocking (`/music duplicates`, Dupes toggle in More):
  refuse to queue a URL that is already playing or queued. Persisted
  per server.
- `/music recommend [n]`: queue this server's most-played tracks that
  have not been heard this session and are not already queued.
- `studio` audio preset (gentler wide-range loudnorm) added to the
  preset cycle, with `hifi`/`reference` aliases.
- Producer segment restarts (seek, preset change) reuse the resolved
  stream URL instead of re-extracting via yt-dlp, shortening the gap.
- Download cache **removed entirely**: playback is stream-only, no audio
  copies are written to disk, and there is no cache config key.
- Panel repost spam fixed: all panel send/edit/delete operations are
  serialized per server and reposts are shielded from task cancellation,
  so a refresh can no longer send a fresh panel while stranding the old
  one. Posting a fresh panel also sweeps orphaned panel posts left in
  the channel by earlier races.
- Synced lyrics in the panel now show only the current line (previously
  a header plus surrounding context lines).
- Restart restore: paused state persists in the player state file, and
  the panel toggle can start a restored queue. The bundled adapter
  records the bot's voice channel on join (`voice-sessions.json`;
  explicit/manual leaves clear it, gateway teardown keeps it) and, on
  reconnect, rejoins, reattaches the panel to the restored state, and
  auto-resumes when the session wasn't paused and someone is in the
  channel.
- Resume joins the voice channel when needed: the panel toggle and
  `/music resume` join the invoker's VC (like play) instead of failing
  with "voice mixer isn't running" when the bot has no live connection
  (restored queue, or bot dragged into the VC by hand — the adapter also
  adopts dragged-in bots for guilds with music state). Posting a panel
  no longer sends a confirmation text message.
- Panel search fetches up to 25 matches and pages through them five at
  a time (Prev/Next buttons, page indicator in the picker).
- Rich presence expanded (bundled adapter): the bot's "Listening to"
  activity now carries uploader details, requester state, track
  artwork, bot avatar, and start/end timestamps (progress bar in the
  Discord profile; omitted while paused).
- Sticky panel: one canonical panel per server (reposting replaces the old
  one). While the bot is in a voice channel, track changes and panel clicks
  repost it as the newest message; lyric/progress refreshes edit in place.
  Leaving voice removes the panel with the session (gateway restarts keep
  it); `/music panel off` and a **Delete panel** button in More remove it
  on demand.
- Internal refactor (no behavior change): pure LRC/VTT lyrics parsers moved
  from `music_player.py` into `music_lyrics.py` (the player is back under
  the 2,000-line file cap), timed-lyric timestamps are cached for the
  poll loop, and the duplicated panel ok-reply formatting is shared.
- Review hardening synced from the in-core implementation: URL
  normalization moved to `music_sources.py` with the loopback/link-local
  SSRF guard extended to `inet_aton` numeric spellings, IPv4-mapped IPv6,
  embedded-IP wildcard-DNS names, and direct-media DNS results; panel
  actions/modals defer before slow work (no more expired-interaction
  errors on slow extractions); player segment resolution extracted;
  teardown close preserves the persisted queue.
- Legal-posture removals: Spotify album/playlist expansion (embed-page
  scraping) removed — track/episode links still map via oEmbed — and the
  plain-text full-lyrics dump removed (short synced panel window only;
  `/music lyrics` reports when no timed version exists).
- Local performance pass (originated in this repo; since ported to the fork —
  files currently byte-identical): panel refreshes now read the player
  snapshot once and share it across control sync, status
  lines, and the banner thumbnail (previously three reads per edit, four
  for More-view actions), and the player drops two unused lyric-parser
  imports.

## [0.1.0] - 2026-12-09

- Initial public scaffold pushed to
  [redivonaut/hermes-discord-music](https://github.com/redivonaut/hermes-discord-music):
  extracted `music_player`/`music_panel`, `plugin.yaml`, bounded
  dependencies (`discord.py`, `yt-dlp`, `numpy`), README disclosures, and
  `DESIGN.md` mapping every current core touchpoint to the public seam
  requested in NousResearch/hermes-agent#166792.
