"""Signatures of the pages Cloudflare serves in place of the requested one."""

from typing import Final

#: Response header, and its value, that mark a challenge.
MITIGATED_HEADER: Final[str] = "cf-mitigated"
MITIGATED_CHALLENGE: Final[str] = "challenge"
#: Title prefix of the challenge page.
CHALLENGE_TITLE: Final[str] = "Just a moment"
#: Title prefix of the block page, which offers no challenge.
BLOCK_TITLE: Final[str] = "Attention Required! | Cloudflare"
