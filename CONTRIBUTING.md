# Contributing

Thanks for helping improve discord-music. The working implementation lives
on the `music-youtube` branch of
[redivonaut/hermes-agent](https://github.com/redivonaut/hermes-agent);
this repo carries the extracted plugin modules. See `DESIGN.md` for the
upstream seam this all waits on.

## Development setup

```
git clone https://github.com/redivonaut/hermes-discord-music.git
cd hermes-discord-music
hermes plugins validate . --install-deps
```

`register()` is intentionally inert until the seam exists, so validation
(probe runs `register()` in isolation) is the main local check here.

### CI

`.github/workflows/ci.yml` runs on every PR and push to `main`: byte-compile
all modules, a conservative `ruff check` (E4/E7/E9/F; no formatter and no
style rewrites, since these files are synced verbatim), and a
`plugin.yaml`/`pyproject.toml` metadata drift check, on Python 3.11 and 3.13.
`hermes plugins validate` comes from the app-bundled CLI and is not in the
PyPI CLI, so that check stays a local step (see step 4 below).
`codeql.yml` additionally runs GitHub CodeQL security analysis (Python) on
the same triggers plus a weekly schedule; findings appear as code-scanning
alerts in the Security tab.

Behavioural changes are made and tested in the fork checkout:

```
# in a hermes-agent checkout on the music-youtube branch
scripts/run_tests.sh tests/gateway/test_discord_music.py -k "not TestMusicCommand"
scripts/run_tests.sh tests/gateway/test_discord_music_panel.py
```

(`TestMusicCommand` has a pre-existing home-IO fixture error in the
canonical runner, unrelated to this feature; its handler logic is verified
by a standalone script. Everything else — player, panel, parsers — runs
under the canonical runner.)

## Syncing code from the fork

1. Copy `plugins/platforms/discord/music_player.py`, `music_lyrics.py`,
   `music_sources.py`, and `music_panel.py` over verbatim (all together:
   the player imports its lyrics parsers and URL normalization from the
   sibling modules). The fork player's `.ffmpeg_utils` ffmpeg resolution
   and the panel's `agent.i18n` strings are core-adjacent imports the seam
   must provide (see `DESIGN.md`); they are not shipped here.
2. Re-extract the locale subset (`gateway.music`,
   `platform.discord.command.music`, `platform.discord.music_panel`) from
   the fork's `locales/en.yaml` into `locales/en.yaml` here.
3. Add a `CHANGELOG.md` entry under **Unreleased**.
4. Byte-compile all four modules, run `hermes plugins validate .`,
   commit, push.

Adapter/gateway wiring is deliberately **not** synced yet — it is exactly
what the seam replaces (see `DESIGN.md`).

## Gotchas worth knowing

- **Discord modal limits**: modal titles and text-input labels must be
  1–45 characters, or Discord rejects the whole modal with a 400 and the
  button silently does nothing. There is a regression test for this in
  the fork's test suite — keep new labels short.
- **Panel layout**: Discord allows 5 action rows × 5 buttons; the main
  panel uses 3 rows and everything else lives in the ephemeral More view.
  Keep the main panel to everyday controls.
- **Native `/music` choices are capped at 25** by Discord. New verbs
  beyond that must be typed-only (like `duplicates`/`recommend`).
- **Locales**: English only ships right now (`locales/en.yaml`).
  Translations are welcome as PRs.
- **Dependencies** stay bounded (`>=floor,<next-major`) in
  `pyproject.toml`.

## Pull requests

Docs and code PRs are welcome. Please include: what changed, how it was
tested (validate output and/or test names from the fork suite), and a
`CHANGELOG.md` entry. For anything touching network calls, subprocesses,
disk writes, or config defaults, call it out explicitly — reviewers need
it for the catalog disclosures in the README.
