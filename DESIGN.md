# Design: what this plugin needs from upstream

The working implementation currently lives as core patches (fork branch
`music-youtube` of `redivonaut/hermes-agent`). Catalog Rule 9 forbids a
listed plugin from patching core at runtime, so extraction is blocked on a
public seam. Upstream issue: https://github.com/NousResearch/hermes-agent/issues/166792

## Since the scaffold

The in-core implementation has moved on since the first extraction; none
of it added new seam surface:

- The panel split into a persistent 3-row main view plus an ephemeral
  **More** view (`MusicMoreView`). The ephemeral view needs no persistent
  registration and no seam — only the main view does (row 5 below).
- Synced lyrics (timed LRCLIB/caption lines loaded per track) and the
  periodic progress tick both ride the existing player→adapter
  state-change hook for panel refreshes; no new callback surface needed.
- The download cache was **removed entirely** (stream-only playback; no
  cache config key, no on-disk audio copies).
- Producer restarts reuse the resolved stream URL (`_stream_cache`) —
  internal to `music_player.py`, no touchpoint change.
- The pure lyrics parsers moved to a sibling `music_lyrics.py` and URL
  normalization to `music_sources.py` (2,000-line file cap); the sticky
  panel (repost-on-track-change while in VC, delete-on-leave/off) keeps
  its location in an adapter-side `panels.json` and uses only own-message
  send/delete — same client-access seam as row 5. A review pass hardened
  the SSRF host guard (all `inet_aton` spellings), deferred panel
  interactions before slow work, and made gateway teardown preserve the
  persisted queue — all inside existing touchpoints. A later pass added
  the same pattern for voice: an adapter-side `voice-sessions.json`
  records the bot's VC on join (cleared on explicit/manual leave, kept on
  teardown), and connect-time restore rejoins + resumes (gated on
  unpaused + a human present) and reattaches the panel — the player-side
  half is the persisted `paused` flag in the state file.

## Touchpoint mapping (today → needed public surface)

| Today (private/core) | Plugin needs (public) |
| --- | --- |
| `CommandDef("music", ...)` in `hermes_cli/commands.py` + `_handle_music_command` in `gateway/slash_commands.py` (delegating to `_handle_music_control` in `gateway/run_voice.py`) | Register a gateway-only command whose handler receives `(adapter, guild_id, user_id, args)` and returns a reply string; mid-turn dispatch preserved |
| `DiscordAdapter.music_*` methods + `_music_player_for` in `plugins/platforms/discord/adapter.py` | Documented adapter facade (or duck-typed service registry) so the plugin's player can be constructed per guild with the adapter's mixer |
| `adapter._voice_mixers`, `_voice_clients`, `join_voice_channel`, `get_user_voice_channel` | Public voice-session API: join/move, user-channel lookup, install/get mixer, music-child controls (set stream / gain / pause / clear) |
| `_cancel_voice_timeout` / `_reset_voice_timeout` hooks | Public inactivity-timer hooks (playback counts as activity) |
| `_register_music_panel_view` (`client.add_view`) | Register a persistent `discord.ui.View` on the adapter's client |
| Native `/music` spec in adapter `_SLASH_SPECS` | Declare app-command choices for a plugin-registered command |
| `_update_music_now_playing_display` (presence + VC status) in adapter | Presence/channel-status helpers, or documented client access |
| `_announce_music_track` (TTS over mixer) in adapter | Speech-over-music helper (mixer `play_speech` + ducking), or documented mixer access |
| `_on_music_state_change` hook in adapter | State-change callback surface (panel/display refreshes, announcements, persistence) — rides the existing hook today |
| `voice_fx` config keys (`music_gain`, …) in adapter config | Plugin `config_schema` keys read via scoped config |
| `locales/en.yaml` `gateway.music.*`, `platform.discord.*` | Plugin locales via `provides_locales` / `ctx.register_locale_dir` |
| `voice_mixer.py` music slot in bundled adapter | **Stays in core** behind the seam — the plugin should not ship its own mixer copy |

## Extraction checklist (once the seam exists)

1. `music_player.py` + `music_lyrics.py` + `music_sources.py` — move
   as-is; the player is already adapter-duck-typed (`_voice_mixers` dict +
   timeout hooks) and imports its lyrics parsers and URL normalization
   from the sibling modules. Adapt those seams to the facade. The fork
   player's `.ffmpeg_utils` ffmpeg resolution and `music_panel.py`'s
   `agent.i18n` strings are core-adjacent imports the seam must provide
   (or the modules shipped with the plugin).
2. `music_panel.py` — move as-is; register its view through the seam
   instead of `adapter._music_panel_view`.
3. Gateway handler (`_handle_music_command` and friends) — move into the
   plugin as the registered command handler; depends only on adapter
   `music_*`-style calls + `join/get_user_voice_channel`.
4. Adapter `music_*` methods — become thin facade delegations or move into
   the plugin, constructed per guild by the seam.
5. Locales — ship `locales/en.yaml` from this repo (already extracted);
   declare `provides_locales` in `plugin.yaml`.
6. Config — declare `music_gain`, `music_duck_gain`,
   `music_announce_enabled`, `music_display_enabled` in `config_schema`.
7. Dependencies — `pyproject.toml` already declares bounded
   discord.py / yt-dlp / numpy.
8. Validate: `hermes plugins validate . --install-deps` clean, capabilities
   block matching what `register()` actually registers.
9. Catalog PR: one `plugin-catalog/discord-music.yaml` pinned to the exact
   commit SHA, `tier: community`, `category: voice`, disclosures in the PR
   body (see README).

## Open questions for maintainers

- Seam shape preference (new `ctx.register_*` vs adapter-ready facade)?
- Feature upstream in the bundled adapter instead (Rule 15)?
- Any display/announcement surface we should reuse rather than reimplement?
