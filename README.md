# discord-music for Hermes Agent

[![CI](https://github.com/redivonaut/hermes-discord-music/actions/workflows/ci.yml/badge.svg)](https://github.com/redivonaut/hermes-discord-music/actions/workflows/ci.yml) [![CodeQL](https://github.com/redivonaut/hermes-discord-music/actions/workflows/codeql.yml/badge.svg)](https://github.com/redivonaut/hermes-discord-music/actions/workflows/codeql.yml) [![License: MIT](https://img.shields.io/github/license/redivonaut/hermes-discord-music)](https://github.com/redivonaut/hermes-discord-music/blob/main/LICENSE) [![Version](https://img.shields.io/badge/dynamic/toml?url=https%3A%2F%2Fraw.githubusercontent.com%2Fredivonaut%2Fhermes-discord-music%2Fmain%2Fpyproject.toml&query=project.version&label=version)](https://github.com/redivonaut/hermes-discord-music/blob/main/CHANGELOG.md) [![Python](https://img.shields.io/badge/dynamic/toml?url=https%3A%2F%2Fraw.githubusercontent.com%2Fredivonaut%2Fhermes-discord-music%2Fmain%2Fpyproject.toml&query=project.requires-python&label=python)](https://github.com/redivonaut/hermes-discord-music/blob/main/pyproject.toml) [![Hermes Agent plugin](https://img.shields.io/badge/Hermes%20Agent-plugin-blueviolet)](https://github.com/NousResearch/hermes-agent)

Music playback in Discord voice channels through the same bot avatar that
talks in the channel: Hermes' spoken replies duck under the music instead of
cutting it off.

> [!TIP]
> **Try it (fork branch):** join a voice channel, run `/music panel`, then
> click **Play link** (or run `/music <link>`) — the bot joins your channel
> and starts playing. Full steps under [Installation](#installation).

<details>
<summary><strong>Contents</strong></summary>

- [Status](#status)
- [Installation](#installation)
  - [Current: run the fork branch](#current-run-the-fork-branch)
  - [Future: catalog plugin](#future-catalog-plugin)
  - [Requirements](#requirements)
- [Features](#features)
- [Usage](#usage)
  - [Playing music](#playing-music)
  - [Example session](#example-session)
  - [Commands](#commands)
  - [The panel](#the-panel)
  - [How playback works](#how-playback-works)
  - [Synced lyrics](#synced-lyrics)
  - [Presets, seeking, and latency](#presets-seeking-and-latency)
  - [Persistence and data locations](#persistence-and-data-locations)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)
- [Disclosures](#disclosures)
- [Support](#support)
- [Development](#development)

</details>

## Status

**Scaffold — not yet installable from the catalog.** The playback engine and
panel in this repo are extracted from a working in-core implementation, but
publishing as a catalog plugin needs a public upstream seam (gateway command
registration, live voice-mixer access, persistent panel registration) that
doesn't exist yet. See [DESIGN.md](DESIGN.md) and the upstream seam issue:
https://github.com/NousResearch/hermes-agent/issues/166792

Until the seam lands, the working feature lives on the `music-youtube`
branch of https://github.com/redivonaut/hermes-agent — see
[Installation](#installation) for how to run it today.

## Installation

### Current: run the fork branch

This is for git-based Hermes installs (the Desktop/managed install follows
catalog listing once the seam exists):

```
git remote add fork https://github.com/redivonaut/hermes-agent.git   # skip if present
git fetch fork music-youtube
git checkout music-youtube
hermes gateway restart
```

Fresh clone instead:

```
git clone https://github.com/redivonaut/hermes-agent.git
cd hermes-agent && git checkout music-youtube
```

Then join a voice channel in Discord and run `/music panel` (or
`/music <link>` — the bot joins your channel and starts playing).

### Future: catalog plugin

Once the seam lands and the catalog entry is merged, installation will be:

```
hermes plugins install discord-music
```

followed by a gateway restart. This repo will be rewired against the seam
at that point; until then `register()` loads inert by design.

### Requirements

- Hermes Agent `>=1.0.0` with the Discord platform configured as usual
  (the plugin adds no credentials of its own; it uses the bot you've
  already set up).
- **ffmpeg** reachable by the gateway (Hermes' managed installs bundle it;
  otherwise install ffmpeg and put it on `PATH`).
- Python dependencies declared in `pyproject.toml` with bounded versions:
  `discord.py`, `yt-dlp`, `numpy` (on managed installs these come with the
  Discord extra). yt-dlp extractors break periodically — keeping yt-dlp
  updated is the fix for most "link stopped working" reports.
- Discord permissions for the bot: **Connect**, **Speak**, **Send
  Messages**, **Embed Links**, **View Channel**. **Read Message
  History** is used only by the panel orphan sweep (best-effort).
  **Manage Channels** is optional and only needed for the voice-channel
  now-playing status line.

Your own Hermes config, profiles, and memories are untouched; music state
lives in its own files (see [Persistence](#persistence-and-data-locations)).

## Features

- Play from YouTube, SoundCloud, Bandcamp, Spotify (mapped to YouTube
  matches), direct media-file links, or free-text search
- Per-server queue (50 tracks) with play-next, move/remove/clear/shuffle,
  loop track/queue, previous/undo-skip
- Persistent button panel: add (link/search/play-next/queue/volume modal),
  transport (previous/pause–resume toggle/skip/lyrics/sleep), seek
  (−10s/+10s/undo) plus an ephemeral **More** panel (restart, queue modes
  loop/shuffle/autoplay/preset, stats/dupes/clear/stop/leave/delete panel) —
  titles are
  clickable, with a full-width artwork banner and a monospace radio-tuner
  readout (progress needle when position is known, synced lyrics, VOL
  always plus PRESET/AUTOPLAY/LOOP/SLEEP while active)
- Seek (`1:30`, `+10`), forward/rewind, restart, sleep timer
- Radio autoplay: related tracks keep playing when the queue drains
- Audio presets (bass / night / vocal / studio) on a loudness-normalized
  chain
- Duplicate blocking toggle (`/music duplicates`, Dupes button) and
  `/music recommend` (queue most-played tracks not heard this session)
- Synced lyrics in the panel embed (timed lines from LRCLIB synced lyrics
  or captions, current line only; the panel Lyrics button toggles,
  `/music lyrics` enables, `/music lyrics off` disables),
  `/music stats`, recently played
- Stream-only playback (no audio is downloaded to disk); next-track stream
  prefetch (in memory) for gapless-ish transitions
- Queue, volume, loop, autoplay/preset settings, paused state, and stats
  persist per server across restarts (see
  [Persistence](#persistence-and-data-locations) for restart-restore
  behavior). Spoken "Now playing …" announcements (skipped when
  announcements are disabled, no mixer is live, Hermes is already speaking,
  or a looping track replays) and the bot's rich presence follow the
  current track: cleaned title, uploader, requester, track artwork, bot
  avatar, and start/end timestamps (omitted while paused); the voice
  channel status line shows the title too

## Usage

### Playing music

- `/music <link>` or `/music play <link|search terms>` — appends to the
  queue (bare text is a YouTube search; top match plays).
- Bare `/music` (no argument) silently posts/refreshes the persistent panel.
- `/music next <link|terms>` / `/music playnext …` — plays **after the
  current track**, jumping ahead of everything already queued.
- `/music search <terms>` — lists the top 5 matches to pick from (the
  panel's Search button fetches up to 25 and pages five at a time).
- Sources: YouTube (incl. playlists — playlist-only links queue the first
  25 tracks; a watch link's `list=` is ignored), SoundCloud tracks/sets,
  Bandcamp track/album pages, Spotify track/episode links, and direct
  media-file URLs (mp3/flac/opus/…). Spotify tracks/episodes are mapped to YouTube
  matches by title (oEmbed metadata), so the matched recording can differ
  from Spotify's original; Spotify album/playlist links are unsupported.
- **Skip ≠ Play next**: Play next *adds* a track to the front of the
  queue (current track keeps playing); Skip *ends* the current track
  immediately and advances. Play next + Skip jumps straight to your pick.

### Example session

An abbreviated, illustrative session:

```
you      join a voice channel, then in any text channel:  /music panel
Yamato   [sticky panel appears in the channel — buttons only, no chat spam]

you      /music play <link or search terms>
Yamato   (speaks) "Now playing: <track>"  +  panel reposts as newest message

you      click Skip on the panel
Yamato   [next track starts; panel reposts itself at the channel bottom]

you      click Lyrics, then Pause / Resume as needed
Yamato   [current synced lyric line highlights in the panel; progress needle moves]

you      leave the voice channel
Yamato   [music auto-pauses; the panel stays]

you      /music leave (or panel Leave button / inactivity timeout)
Yamato   [bot disconnects; panel is deleted with the voice session]

you      /music panel off
Yamato   [panel message deleted; music keeps playing]
```

### Commands

| Command | Effect |
| --- | --- |
| `/music panel` | Post/refresh the persistent button panel |
| `/music panel off` | Delete the posted panel (aliases: `delete`, `remove`, `close`) |
| `/music queue`, `/music now` | Show queue / current track with progress |
| `/music pause` / `/music resume` | Pause or resume playback |
| `/music skip` | End current track, advance (works even with Loop on) |
| `/music back` / `/music previous` | Previous track (current returns to the queue head; restarts current if no history) |
| `/music restart` | Restart current track from 0:00 |
| `/music seek <1:30\|+10\|-10>`, `/music forward [secs]`, `/music rewind [secs]` | Seek (forward/rewind default 30s) |
| `/music undo` | Undo the last skip (while its replacement still plays) |
| `/music loop [track\|queue\|off]` | Loop mode (bare cycles; natural ends only) |
| `/music shuffle` | Shuffle queued tracks |
| `/music remove <n>`, `/music move <a> <b>` | Manage queue positions (no panel button; queue only — the current track isn't counted) |
| `/music clear` | Clear the queue (current track keeps playing) |
| `/music volume <0-100>` | Set playback volume |
| `/music preset [off\|bass\|night\|vocal\|studio]` | Audio preset (bare slash shows current; panel Preset cycles) |
| `/music sleep [<minutes>\|track\|off]` | Sleep timer (max 480 minutes; not persisted across restarts); bare shows the timer |
| `/music autoplay [on\|off]` (`radio` alias) | Radio: keep related tracks playing |
| `/music duplicates [on\|off]` | Block queueing URLs already playing/queued |
| `/music recommend [n]` | Queue up to *n* (default 5, max 10) most-played tracks not heard this session |
| `/music lyrics [off]` | Enable synced panel lyrics (errors when none are timed); `off` disables (see below) |
| `/music stats`, `/music recent` | Listening stats / recently played |
| `/music stop` | Stop playback and clear the queue (bot stays in VC) |
| `/music leave` | Stop and disconnect from voice |

Discord caps the native `/music` option menu at 25 choices. `duplicates`,
`recommend`, `stats`, and `recent` are **typed-only** — absent from that
menu, they work exactly as above when typed. Of those, `duplicates` and
`stats` also have More-panel buttons (Dupes / Stats); `recommend` and
`recent` have no panel button at all. `remove`/`move` appear in the menu
but have no panel button. Everything else is also on the panel.

### The panel

The persistent panel has three rows — **Add** (Play link / Search / Play
next / Queue / Volume), **Transport** (Previous / Pause–Resume toggle /
Skip / Lyrics / Sleep), and **Seek** (−10s / +10s / Undo / More) — plus a
**⚙️ More** button that opens a short-lived ephemeral panel (visible only
to you, expires after ~3 minutes) with Restart, Loop / Shuffle /
Autoplay / Preset, and Stats / Dupes / Clear / Stop / Leave / Delete panel,
keeping the destructive controls away from Skip.

| Area | Buttons | Command equivalents |
| --- | --- | --- |
| **Add** row | Play link, Search, Play next, Queue, Volume | `play`, `search`, `next` / `playnext`, `queue`, `volume` |
| **Transport** row | Previous, Pause–Resume, Skip, Lyrics, Sleep | `back` / `previous`, `pause` / `resume`, `skip`, `lyrics`, `sleep` |
| **Seek** row | −10s, +10s, Undo, More | `rewind`, `forward`, `undo`, — (opens More) |
| **More** panel (ephemeral) | Restart, Loop, Shuffle, Autoplay, Preset, Stats, Dupes, Clear, Stop, Leave, Delete panel | `restart`, `loop`, `shuffle`, `autoplay`, `preset`, `stats`*, `duplicates`*, `clear`, `stop`, `leave`, `panel off` |

* Typed-only (not in the native autocomplete menu); the More buttons still work.

- Under the clickable title, a monospace **radio-tuner code block** shows
  a progress bar with a ● needle (when position/duration are known), the
  synced-lyrics window when enabled, and a readout that always shows
  `VOL`, plus `PRESET` / `AUTOPLAY` / `LOOP` / `SLEEP` while active. It
  re-renders on
  track changes, lyric-line changes, actions, and a periodic tick every
  20s while playing, so the needle keeps moving.
- The Pause button flips to Resume while paused; playback buttons disable
  while nothing is playing; Autoplay/Dupes/Lyrics highlight green while on;
  the Preset button names the current preset (or just “Preset” while off).
- Results of button clicks are ephemeral. There is one canonical panel per
  server: posting with `/music panel` again replaces the previous one.
  While the bot is in a voice channel it stays at the bottom of the channel —
  a new track or a panel click reposts it as the newest message, while
  lyric-line and progress-tick refreshes just edit it in place. The view has
  no expiry and its location survives gateway restarts, so the next track
  change bumps the same panel back down. It only stays sticky during a voice
  session: the bot leaving voice deletes the panel with the session (gateway
  restarts keep it), and `/music panel off` or More's **Delete panel**
  removes it on demand. After an update that changes the layout, repost with
  `/music panel` — stale panel messages keep their old buttons until their
  next refresh.

### How playback works

```mermaid
flowchart LR
    U["/music command<br/>or panel click"] --> A["Discord adapter<br/>music facade"]
    A --> P["MusicPlayer<br/>per-guild queue + supervisor"]
    P -->|"resolve stream URL"| Y["yt-dlp<br/>YouTube / SoundCloud / Bandcamp / direct"]
    Y --> F["ffmpeg<br/>decode · loudnorm · preset"]
    F --> M["Voice mixer<br/>48 kHz stereo PCM"]
    M --> VC["Discord voice channel"]
    P -.-> ST[("per-guild state<br/>queue · volume · stats")]
    A -.-> PJ[("panels.json<br/>sticky panel location")]
    A -.-> VS[("voice-sessions.json<br/>last VC + text channel")]
```

Simplified flow (Spotify oEmbed mapping, LRCLIB/caption lyric fetches, and
panel search omitted). Nothing is downloaded to disk: yt-dlp resolves a direct stream URL, ffmpeg
decodes it to PCM for Hermes' voice mixer — spoken replies duck under the
music in the same channel — and per-server state stays in small JSON files
(see [Persistence](#persistence-and-data-locations)). Timed lyrics load in
the background per track, and panel refreshes ride the player's
state-change hook: repost on track changes and clicks, edit-in-place on
lyric-line and progress-tick refreshes.

### Synced lyrics

The panel Lyrics button toggles a synced-lyrics window in the panel embed
instead of dumping full lyrics into the channel; `/music lyrics` turns
sync on (reporting when no timed version exists) and `/music lyrics off`
turns it off — the bare slash form only enables, it does not toggle. Timed
lines come from LRCLIB's synced lyrics first, then the track's timed
captions; they load in the background when a track starts while sync is
enabled (or when toggled on / requested via `/music lyrics`), and only the
current line is shown, marked ▶ as playback reaches it. The setting
persists per server. Tracks without a timed version show a short note in
the panel (there is intentionally no plain-text full-lyrics dump).

### Presets, seeking, and latency

Changing a preset (or seeking) restarts the ffmpeg producer at the current
position, reusing the already-resolved stream URL — there is no live
filter swap. On long network streams deep into the track this can mean
several seconds of silence while the new producer seeks (measured ~9s at
30 minutes into a 12-hour stream). That pause is the seek, not a freeze —
audio resumes on its own. Playback is stream-only: every play streams, and
nothing is downloaded to disk.

### Persistence and data locations

Per server, persisted under `<HERMES_HOME>/discord-music/`:

- `<guild_id>.json` — queue (a track playing at save time returns to the
  queue head after a restart), volume, loop mode, autoplay, preset,
  paused state, synced-lyrics and duplicate-blocking settings, and
  listening stats.
- `panels.json` — the canonical panel message location per server (channel +
  message id), so the sticky panel survives gateway restarts.
- `voice-sessions.json` — the last voice (and text) channel per server,
  recorded on join/move and cleared on explicit leave or manual
  disconnect; kept across gateway restarts. This is what restart-restore
  rejoins.

No audio files are stored: playback is stream-only. Position, the sleep
timer, back/undo history, and the session heard-set are **not** persisted.

On gateway restart the bot rejoins its last voice channel (unless you
explicitly left or disconnected/moved it by hand) and auto-resumes from
the queue head at 0:00 — only when the session wasn't paused, a queued
track is restored, and a human is in the channel. If paused, empty, or no
saved session, it stays idle until Resume (which joins your voice
channel) or a play. If the last human leaves the voice channel, music
auto-pauses and does not auto-resume.

## Configuration

All keys are optional and live under `discord.voice_fx` in your platform
config:

| Key | Default | Effect |
| --- | --- | --- |
| `discord.voice_fx.music_gain` | `0.9` | Initial playback volume (0.0–1.0); `/music volume` overrides per server |
| `discord.voice_fx.music_duck_gain` | `0.15` | Music level while Hermes speaks announcements (0.0–1.0) |
| `discord.voice_fx.music_announce_enabled` | `true` | Set `false` to stop spoken “Now playing …” announcements |
| `discord.voice_fx.music_display_enabled` | `true` | Set `false` to stop bot presence / voice-channel status updates (also avoids needing Manage Channels) |

No API keys, tokens, or environment variables are required by the plugin
itself — it rides on your existing Discord platform configuration and the
instance's configured TTS provider for spoken announcements.

## Troubleshooting

- **No audio at all / `ffmpeg_missing`** — ffmpeg isn't reachable. Managed
  Hermes installs bundle it; otherwise install ffmpeg and restart the
  gateway. (`numpy_missing` is similar: install the Discord extra, e.g.
  `hermes pm install --extra discord`, then restart.)
- **Links suddenly fail to extract (`extract_failed`, `yt_dlp_missing`)** —
  YouTube/SoundCloud/Bandcamp change their pages often; update yt-dlp to
  the newest version your install allows and restart the gateway.
- **`nothing_playing` / `not_in_voice`** — the bot joins *your* current
  voice channel when you play something; make sure you're in a voice
  channel first. Panel playback buttons also disable while idle, by design.
- **Preset change / seek takes seconds of silence** — normal on long
  streams (see [Presets, seeking, and
  latency](#presets-seeking-and-latency)).
- **A panel button does nothing after updating** — the old panel message
  still has the previous layout. Post a fresh one with `/music panel`
  (new-layout panels also fix themselves on their next refresh).
- **No synced lyrics for a track** — that track has no timed lyrics in
  LRCLIB or timed captions. The panel says so, and `/music lyrics`
  reports no timed lyrics are available (no plain-text dump by design).
- **`duplicate_track` errors** — duplicate blocking is on. Turn it off with
  `/music duplicates off` (or the Dupes toggle in More) to allow repeats.
- **`queue_full`** — the queue holds 50 tracks (current included).
- **Audio sounds compressed or muffled** — Discord caps bot audio at the
  voice channel's bitrate setting; raising the channel bitrate and linking
  high-quality sources (e.g. direct FLAC/320 kbps files) are the two
  biggest quality levers. Presets reshape tone/loudness but can't exceed
  the source/bitrate ceiling.
- **Music paused when I came back** — playback auto-pauses when the last
  human leaves the channel and deliberately does not auto-resume. Press
  Resume.

## Disclosures

What reviewers (and users) should know before installing, per catalog Rule 13:

- **Network calls** to third-party services via yt-dlp (YouTube, SoundCloud,
  Bandcamp), direct-media hosts fetched by ffmpeg after a DNS-based SSRF
  check, Spotify's oEmbed endpoint (track-title mapping only), LRCLIB
  (synced-lyrics lookup), and timed-caption fetches. The plugin sends no
  credentials of its own (a user-supplied URL may itself carry query
  parameters).
- **Subprocesses**: `ffmpeg` decodes audio; user-supplied URLs are passed as
  ffmpeg/yt-dlp inputs. `yt-dlp`, `discord.py`, and `numpy` are declared
  dependencies with bounded versions.
- **Disk writes**: per-guild state JSON, the panel-location JSON, and the
  voice-session JSON under the profile home's `discord-music/` directory
  (state writes are atomic via a `.tmp` file + rename). No audio files
  are downloaded or retained; spoken announcements write a transient TTS
  temp mp3 under the system temp `hermes_voice/` directory and delete it
  after decoding.
- **Background work**: a per-guild playback supervisor, stream-URL
  prefetch, timed-lyrics load tasks, autoplay batch fetches, periodic
  panel refreshes, and presence/channel display updates while music plays.
- **No telemetry, no ads, no credential access.** Spoken announcements use
  the instance's configured TTS provider.

### Use with content you have rights to

This plugin is code only (MIT). It does not host, bundle, index, or
distribute music, lyrics, or artwork, and is not affiliated with
YouTube/Google, Discord, Spotify, SoundCloud, Bandcamp, or LRCLIB. The
maintainer does not operate a public music service; the plugin runs only
on an instance and Discord server you control, with content supplied by
you. You are solely responsible for what you submit and play. Only use
material you own, have permission to play, that is public-domain or
appropriately licensed, or whose playback is otherwise permitted by law
and the relevant platform's terms — third-party platforms restrict
downloading, automated access, and playback outside their official
players/embeds, and you must check those yourself. Playback is
stream-only; no audio copies are written to disk. Rights holders: please
contact the maintainer
via GitHub (see [SECURITY.md](SECURITY.md)); valid concerns will be
reviewed promptly.

## Roadmap

- [ ] Upstream seam lands ([NousResearch/hermes-agent#166792](https://github.com/NousResearch/hermes-agent/issues/166792))
- [ ] Rewire `register()` against the seam: gateway command registration, voice access, persistent panel registration
- [ ] Sync the latest fork code, refresh locales, add panel/presence screenshots
- [ ] Submit the catalog entry pinned to an exact commit SHA
- [ ] `hermes plugins install discord-music` becomes the documented install path

(The full seam table — including mixer access,
inactivity-timer hooks, slash choices, presence/announce helpers, config,
and locales — is in [DESIGN.md](DESIGN.md).)

## Support

Bug reports and feature requests go to
[GitHub Issues](https://github.com/redivonaut/hermes-discord-music/issues).
For playback problems, please include: your Hermes version/commit, the
source site (YouTube/SoundCloud/…), the exact error line if one was shown
(e.g. `extract_failed`), and whether yt-dlp is up to date — that covers
most extraction failures. Maintainer support is best-effort; security
reports follow [SECURITY.md](SECURITY.md) instead of public issues.

Only English strings ship right now (`locales/en.yaml`); translations are
welcome via pull request (see [CONTRIBUTING.md](CONTRIBUTING.md)).

## Development

```
hermes plugins validate /path/to/this/repo --install-deps
```

Layout:

- `music_player.py` — extraction/queue/supervisor, providers, radio,
  synced-lyrics fetching, presets, stats, recommendations
- `music_lyrics.py` — pure LRC/VTT synced-lyrics parsers and the
  synced-window lookup (split out of the player to respect the 2,000-line
  file cap)
- `music_sources.py` — source URL validation/normalization (incl. the
  loopback/link-local SSRF guard in canonical and `inet_aton` numeric
  spellings) and the playback error type
- `music_panel.py` — persistent Discord panel view, More view, modals,
  radio-tuner embed rendering
- `__init__.py` — plugin entry point (inert until the seam)
- `locales/en.yaml` — plugin strings (extracted from core locales)
- `DESIGN.md` — the upstream seam this needs, and the extraction checklist
- `CHANGELOG.md` — notable changes per commit

### Syncing from the fork

The working implementation lives on the `music-youtube` branch of
[redivonaut/hermes-agent](https://github.com/redivonaut/hermes-agent).
To sync this repo after changes there:

1. Copy `plugins/platforms/discord/music_player.py`, `music_lyrics.py`,
   `music_sources.py`, and `music_panel.py` over verbatim (the player
   imports its lyrics parsers and URL normalization from the sibling
   modules — all four must move together). The fork player's
   `.ffmpeg_utils` ffmpeg resolution and the panel's `agent.i18n` strings
   are core-adjacent imports the seam must provide (see `DESIGN.md`);
   they are not shipped here.
2. Re-extract the locale subset (`gateway.music`,
   `platform.discord.command.music`, `platform.discord.music_panel`)
   from `locales/en.yaml` into `locales/en.yaml` here.
3. The adapter/gateway wiring intentionally is **not** copied yet — it
   waits on the seam (see `DESIGN.md`).
4. Byte-compile, run `hermes plugins validate`, update `CHANGELOG.md`,
   commit, and push.

Canonical tests for the feature live in the fork at
`tests/gateway/test_discord_music.py` and
`tests/gateway/test_discord_music_panel.py` (run via `scripts/run_tests.sh`;
note the pre-existing `TestMusicCommand` fixture errors under the
home-IO guard — handler logic there is verified by a standalone script).
