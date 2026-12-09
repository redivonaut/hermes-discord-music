# discord-music for Hermes Agent

Music playback in Discord voice channels through the same bot avatar that
talks in the channel: Hermes' spoken replies duck under the music instead of
cutting it off.

## Status

**Scaffold — not yet installable from the catalog.** The playback engine and
panel in this repo are extracted from a working in-core implementation, but
publishing as a catalog plugin needs a public upstream seam (gateway command
registration, live voice-mixer access, persistent panel registration) that
doesn't exist yet. See [DESIGN.md](DESIGN.md) and the upstream seam issue:
https://github.com/NousResearch/hermes-agent/issues/166792

Until the seam lands, the working feature lives on the `music-youtube`
branch of https://github.com/redivonaut/hermes-agent (install by checking
out that branch in a Hermes git install).

## Features

- Play from YouTube, SoundCloud, Bandcamp, Spotify (mapped to YouTube
  matches), direct media-file links, or free-text search
- Per-server queue (50 tracks) with play-next, move/remove/clear/shuffle,
  loop track/queue, previous/undo-skip
- Persistent button panel: add (link/search/play-next/queue/volume modal),
  transport (previous/pause–resume toggle/skip/lyrics/sleep), seek
  (−10s/+10s/undo) plus an ephemeral **More** panel (restart, queue modes
  loop/shuffle/autoplay/preset, stats/dupes/clear/stop/leave) — titles are
  clickable, with a full-width artwork banner and a monospace radio-tuner
  readout (progress needle, synced lyrics, VOL/PRESET/AUTOPLAY state)
- Seek (`1:30`, `+10`), forward/rewind, restart, sleep timer
- Radio autoplay: related tracks keep playing when the queue drains
- Audio presets (bass / night / vocal / studio) on a loudness-normalized
  chain; cached replays use measured linear normalization
- Duplicate blocking toggle (`/music duplicates`, Dupes button) and
  `/music recommend` (queue most-played tracks not heard this session)
- Synced lyrics in the panel embed (timed lines from LRCLIB synced lyrics
  or captions, current line highlighted; `/music lyrics [off]` toggles,
  plain-text fallback when no timed version exists), `/music stats`,
  recently played
- Download cache (bounded, LRU) for instant replays; next-track stream
  prefetch for gapless-ish transitions
- Queue, volume, loop, autoplay/preset settings, and stats persist per
  server across restarts; spoken "Now playing …" announcements and
  presence/voice-channel status follow the current track

## Disclosures

What reviewers (and users) should know before installing, per catalog Rule 13:

- **Network calls** to third-party services via yt-dlp (YouTube, SoundCloud,
  Bandcamp), Spotify's oEmbed/embed endpoints (track-title mapping only),
  and LRCLIB (lyrics lookup). No credentials are sent anywhere.
- **Subprocesses**: `ffmpeg` decodes audio; user-supplied URLs are passed as
  ffmpeg/yt-dlp inputs. `yt-dlp`, `discord.py`, and `numpy` are declared
  dependencies with bounded versions.
- **Disk writes**: per-guild state JSON and a bounded audio cache (300 MB,
  LRU-evicted) under the profile home's `discord-music/` directory.
- **Background work**: a per-guild playback supervisor, stream prefetch, and
  cache-warming tasks while music plays.
- **No telemetry, no ads, no credential access.** Spoken announcements use
  the instance's configured TTS provider.

## Development

```
hermes plugins validate /path/to/this/repo --install-deps
```

Layout:

- `music_player.py` — extraction/queue/supervisor, providers, radio,
  lyrics, cache, presets, stats
- `music_panel.py` — persistent Discord panel view + modals
- `__init__.py` — plugin entry point (inert until the seam)
- `locales/en.yaml` — plugin strings (extracted from core locales)
- `DESIGN.md` — the upstream seam this needs, and the extraction checklist
