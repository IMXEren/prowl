"""Browser impl exceptions."""


class BrowserError(Exception):
    """Base Browser exception."""


class BrowserStartError(BrowserError):
    """Implies failed to start the browser process."""


class BrowserContextError(BrowserError):
    """Implies the requested browser context is unusable or owned by another identity."""


class BrowserTabError(BrowserError):
    """Implies error propagated by the browser's tab."""


class BrowserShutdownError(BrowserError):
    """Implies failed to shutdown the browser process."""


class PageLoadError(BrowserError):
    """Implies that the page load checker mechanism failed."""


class ClassifiedLoadError(PageLoadError):
    """A load failure whose fixed reason and message are safe to return to callers."""

    reason: str
    public_message: str

    def __init__(self) -> None:
        super().__init__(self.public_message)


class ChallengeRequiredError(ClassifiedLoadError):
    """The fetch ended with a confirmed main-document challenge unresolved."""

    reason = "challenge_required"
    public_message = "browser verification required"


class AccessBlockedError(ClassifiedLoadError):
    """The fetch ended on Cloudflare's block page, which offers no challenge."""

    reason = "access_blocked"
    public_message = "access blocked by Cloudflare"


class JSONExtractError(BrowserError):
    """Implies that the json extractor mechanism failed or no such json."""
