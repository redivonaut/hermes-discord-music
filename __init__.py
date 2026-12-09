"""discord-music: music playback for Hermes Discord voice channels.

Status: scaffold. The playback engine (`music_player`) and panel
(`music_panel`) are extracted from the working in-core implementation, but
the public upstream seam they need (gateway command routing, live voice
mixer access, persistent panel registration — see DESIGN.md and
https://github.com/NousResearch/hermes-agent/issues/166792) does not exist
yet. Until it lands, `register()` loads inert instead of patching core
(catalog Rule 9 forbids runtime core overrides).
"""

import logging

logger = logging.getLogger(__name__)


def register(ctx) -> None:
    """Plugin entry point. Wires the music feature once the upstream
    platform voice-extension seam is available; inert until then."""
    logger.warning(
        "[discord-music] upstream voice-extension seam not available yet "
        "(see DESIGN.md); plugin loaded inert"
    )
