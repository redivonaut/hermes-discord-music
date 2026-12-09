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
- Download cache is now **off by default** (opt in with
  `discord.voice_fx.music_cache_enabled: true`): no audio copies are
  written to disk unless explicitly enabled.

## [0.1.0] - 2026-12-09

- Initial public scaffold pushed to
  [redivonaut/hermes-discord-music](https://github.com/redivonaut/hermes-discord-music):
  extracted `music_player`/`music_panel`, `plugin.yaml`, bounded
  dependencies (`discord.py`, `yt-dlp`, `numpy`), README disclosures, and
  `DESIGN.md` mapping every current core touchpoint to the public seam
  requested in NousResearch/hermes-agent#166792.
