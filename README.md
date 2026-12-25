# prowl

A reusable browser automation core, a FlareSolverr-compatible HTTP service, and a
small CLI for loading pages through a real Chromium browser driven by Playwright and PyDoll. Prowl renders
JavaScript, persists browser state, performs browser-origin GET and POST requests, and
returns the resulting document, headers, and cookies to callers that need more than a
plain HTTP client.

## Architecture

One repository owns the whole stack:

```
src/prowl/
  browser/            browser identity, tabs, and challenge handling
    browser.py        Browser process manager + TabGroup
    page_handler.py   PageHandler/PageResponse, challenge handling, DOM tree building, POST fetch
    cookies.py        cookie persistence helpers
    driver/           concrete Playwright + pydoll driver ownership
    engines/          browser engine selection (ChimpBrowser, CloakBrowser, Clearcote)
    lifecycle/        startup, profile warm/pack, shutdown state machine
    profile/          Chromium search-engine injection
  shutdown.py         generic process signal/cancellation coordinator
  service/            FlareSolverr-compatible HTTP service (aiohttp)
  cli.py              `prowl fetch` / `prowl serve`
```

The browser core uses Playwright and PyDoll for rendering and input, with persistent profiles and request-scoped cleanup. The Chromium build comes from a selectable browser engine. The service adds configuration, request routing, and the HTTP API.

## Profiles are persistent trust assets

The default egress's browser runs from the configured persistent Chrome profile directory
(`PROWL_PROFILE_DIR`, `/state/profile` in Docker), packed on shutdown into
`PROWL_PROFILE_ARCHIVE` (`/state/browser-profile.zip` in Docker) on the same writable
`prowl-state` volume. By default, each egress named in `PROWL_EGRESSES` gets its own browser,
with a profile beside the default (`/state/profile-<name>`) and an archive beside it
(`/state/browser-profile-<name>.zip`). Profile trees and archives are checked for cross-identity
collisions at configuration time. Existing nested profiles require an owner-run migration with
Prowl stopped before using this layout; see [profile ownership](docs/identity-profiles.md).
Cookies, storage, login state, and site reputation can be bound to a profile and to
the browser fingerprint, so a profile is a long-lived asset rather than scratch state:

* On startup the profile is restored from `PROWL_PROFILE_ARCHIVE` when present, otherwise it
  is primed headlessly once and the search engine is injected.
* On shutdown the profile is packed back to the archive, skipping caches and journals.
* Warm the profile once against the target site; later requests reuse the established trust.

## Logical sessions: shared by default, isolated on request

The service keeps one browser process and one persistent profile per egress. A logical
session (`sessions.create`, or a `session` name on a request) is a name with an optional TTL
and a serialization lock. By default it is **shared**: it uses the egress's one persistent
profile, so sessions on the same egress share cookies and trust, and an idle session retains
**no** tab group and consumes no browser capacity. Every fetch creates a fresh tab group, runs
inside it, and closes it on success, error, and cancellation.

An opt-in `sessionMode: isolated` gives the session its own browser context beside the
persistent one, inside the same browser process. That context keeps its own cookies,
`localStorage`, IndexedDB, and permissions while staying on the same device identity, because
fingerprint, proxy, locale, and timezone are process-wide launch properties rather than
per-context overrides. By default, isolated state lives only as long as its context: created
on first use and discarded on destruction, expiry or browser-process loss.

`sessionMode` may be set on `sessions.create`, `request.get`/`request.post`, and `browser.open`,
so a named session can be created isolated and later reused by its id. An isolated session
requires a session id, and a session's mode is fixed once it exists: asking for a different mode,
or a different egress, for an existing session fails instead of silently changing it. A shared
session that never named an egress binds the default egress on first use, and a request that
names an egress binds it for the session's life.

`PROWL_MAX_CONTEXTS` defaults to 8 per browser identity: one shared persistent context
and up to seven isolated sessions. `PROWL_MAX_SESSIONS` additionally bounds logical session
metadata. Admission may evict an eligible idle session through its cleanup fence; active and
queued leases are never evicted. Closing or failed-cleanup generations retain their slots.
If no eligible victim exists, admission returns a caller-safe limit error.
New isolated sessions default to a 60-minute idle TTL (`PROWL_SESSION_TTL_MINUTES`).
Shared sessions without an explicit TTL remain unlimited. `session_ttl_minutes` on
`sessions.create` or a request overrides the default. Omitted refreshes preserve an existing
TTL; its idle countdown restarts after the final active/queued lease drains. Expiry cleanup
runs periodically and on access; `sessions.list` omits expired sessions.

### Optional isolated state persistence

Set `PROWL_SESSION_STATE_DIR` to an operator-owned private directory to retain native cookies,
`localStorage` and IndexedDB on eviction or orderly shutdown. Recreating the same isolated
session ID on the same named identity restores its last saved snapshot. Explicit
`sessions.destroy` deletes that binding's snapshot. Persistence is disabled by default.

Snapshots contain sensitive plaintext browsing data. Keep the directory outside source control
with private filesystem permissions/ACLs. This is not a full profile, permissions/persona backup
or session-registry recovery. Live contexts remain authoritative; crash recovery can restore only
an earlier saved snapshot, not unflushed changes. Injected custom backends manage their own storage.

## Concurrency

* `PROWL_MAX_CONCURRENCY` bounds how many browser operations run at once: a fetch, a
  `browser.open`, and a `cookies.list` each take a slot. It is also the capacity at which an open
  interactive tab may be taken over, so open tabs and in-flight operations count together against
  it (default `1`: this stack intentionally owns one persistent trust profile and one free browser
  session).
* Interactive takeover considers only the requested identity's tabs and in-flight work, and
  never closes that identity's last tab. Other egresses do not cause a takeover.
* Each logical session has its own lock, so per-session work is serialized.
* Anonymous (session-less) requests are serialized against each other within their egress.
* Each request runs under a deadline derived from `maxTimeout` plus a small cleanup slack;
  every fetch closes its tab group on every path, including cancellation.

## Metrics and recovery

`GET /metrics` serves Prometheus text under the same access policy as `/v1`. It exposes
aggregate request/HTTP/escalation/challenge counters, context and group gauges, and cumulative
context creation/automatic eviction/restart counters. Timing summaries provide `_count` and
`_sum` for request duration and TabGroup acquisition. Scraping does not launch a browser.
There are no URL, session, identity or proxy labels; custom backends without metrics return 501.

Owned browser crashes are recovered before subsequent requests without replaying failed work.
Existing nonempty profile directories take precedence over archives. Persisted shared state
survives; isolated contexts are recreated empty unless optional persistence supplies a prior
snapshot, and stale interactive tabs are retired.
Unflushed writes are not guaranteed to survive a crash. Disconnected remote attachments require
explicit reconnect. Failed native cleanup retains ownership and exposes an explicit
`Browser.retry_shutdown()` operation rather than silently admitting a replacement.

## Forward proxy

Set `PROWL_FORWARD_PROXY_PORT` to enable an additional HTTP/1 forward-proxy listener on
`PROWL_HOST`. It is disabled by default, uses the shared default browser identity, and shares
service admission and cookie state. Restrict access with your network policy: there is no
separate proxy authentication. Containers also need the chosen port published explicitly.

For HTTPS CONNECT interception, supply `PROWL_PROXY_CA_CERT` and `PROWL_PROXY_CA_KEY` together:
a PEM signing CA and its matching unencrypted private key. Keep the key private. Clients must
explicitly trust this CA; Prowl never installs certificates or changes machine trust. Without
a CA, CONNECT returns 501 rather than opening a raw tunnel.

```sh
curl --proxy http://127.0.0.1:8192 --cacert /private/proxy-ca.pem https://example.com/
```

GET uses automatic HTTP/browser routing. POST forwards exact bytes through explicit HTTP only,
without browser replay. Encoded request bodies are rejected. Responses carry
`X-Prowl-Representation: origin` for decoded HTTP entity bytes or `rendered` for browser DOM
HTML; this is not a transparent transfer of compressed origin bytes. Hop-by-hop and stale
representation headers are removed, with repeated supported headers preserved. Each connection
serves one request and closes; intercepted requests cannot escape the CONNECT authority.

## Egress / proxy

`PROWL_PROXY_URL` configures the default egress. By default, each named egress has its
own browser process and profile. Authenticated HTTP(S) and all SOCKS5 upstreams use
private HTTP loopback bridges, so Chromium never receives credentials. Unauthenticated
HTTP(S) and SOCKS4 use Chromium's native proxy setting.

`PROWL_EGRESSES` adds more egresses as a comma separated `name=url` list, for example
`PROWL_EGRESSES=one=http://127.0.0.1:8081,two=http://127.0.0.1:8082`. Each named
egress owns its own browser process, profile directory, and profile archive by default.
`PROWL_EGRESS_BOUNDARY=context` instead puts named egresses in isolated contexts in the
default browser process. Each context uses its configured proxy; HTTP requests use the same
upstream with remote DNS for SOCKS5. Named contexts have separate cookies and storage but
share browser-level characteristics. SOCKS4 is unsupported in context mode. When
`PROWL_SESSION_STATE_DIR` is configured, each named shared context saves cookies, localStorage,
and IndexedDB on retirement or orderly shutdown and restores them on next use. Isolated
sessions use the same store with separate files. Without it, named shared state is lost on
retirement. Per-egress Chromium profile preferences and extensions cannot be stored in
context snapshots. Named profile archives are neither loaded nor changed in context mode.
The default `process` mode keeps the existing per-egress profiles and archives. Names are
limited to letters, digits, dot,
dash, and underscore, because they become path components; `default` is reserved for
`PROWL_PROXY_URL`.

A request selects an egress with `proxy`:

* `proxy.url` retains its FlareSolverr-compatible meaning for credential-free configured
  egress URLs only. Caller-supplied URLs containing credentials are always rejected.
* `proxy.name` selects one configured egress by name, including an authenticated upstream
  whose credentials are supplied privately by the operator.

The same `proxy` selector binds a `sessions.create` (or the first request naming that session)
to one egress. A session on one egress is never silently served by another: a later request
naming a different egress fails.

Anything else is rejected deterministically, and an unlisted URL or an unknown name is
reported without echoing a URL. A named egress starts on first use and is retired after
`PROWL_EGRESS_IDLE_SECONDS` without work (default `300`). In process mode this shuts down
its browser; in context mode it closes its context and loopback bridge. A logical session
is bound to the egress of its first use. A request naming another egress for that session fails.

The main browser keeps running by default. Set `PROWL_BROWSER_IDLE_SECONDS` to close it after
that many seconds without work, which frees most of the memory Prowl uses. Open interactive tabs,
isolated sessions and, in context mode, live named egresses keep it open. The next request starts
it again with the same profile.

Authenticated HTTP(S) and SOCKS5 upstream credentials remain in the service process memory.
The loopback bridge authenticates upstream and tunnels HTTPS without intercepting TLS or
changing browser trust. It binds only to `127.0.0.1`, closes with its owning egress, and
does not include the upstream URL in Chromium settings or responses.
Authenticated SOCKS5 requires an explicit port. All SOCKS5 browser traffic uses the
loopback HTTP-to-SOCKS5 bridge because direct SOCKS5 proxy settings did not keep Chromium
contexts isolated. HTTP requests use the same SOCKS5 upstream with remote DNS. Select
authenticated egresses with `proxy.name`; never send credentials in a request. Do not put
credential-bearing operator settings in tracked files.

## HTTP API (FlareSolverr v1 subset)

`POST /v1` with a JSON body. Command responses include a generated `X-Request-ID` that
correlates service logs; inbound values are ignored. Response JSON is unchanged.

| cmd | fields |
| --- | --- |
| `request.get` | `url`, `maxTimeout`, `session`, `session_ttl_minutes`, `sessionMode`, `mode`, `headers`, `headerScope`, `cookies`, `returnOnlyCookies`, `waitInSeconds`, `returnScreenshot`, `disableMedia`, `solveCaptcha`, `proxy` |
| `request.post` | as `request.get` except `headerScope` and `solveCaptcha`, plus `postData` (string, or object sent as JSON) |
| `sessions.create` | optional `session` name, optional `session_ttl_minutes`, optional `sessionMode` (`shared` or `isolated`), optional `proxy` |
| `sessions.list` | none |
| `sessions.destroy` | `session` |
| `browser.open` | `url`, optional `maxTimeout`, `session`, optional `sessionMode`, `cookies` (installed before the navigation), optional `newTab` (a second tab for a url already open), optional `wait` (defaults to `true`), `proxy` |
| `browser.close` | optional `tab`; without it every interactive tab is closed |
| `browser.list` | optional `tab`; refreshing only the named tab keeps it alive |
| `cookies.list` | optional `url` (only the cookies the browser would send there), optional `session` (read that session's own context), `proxy` |

Fetches accept `mode: browser|http|auto`; omitted means `auto`. Explicit `browser` always uses the browser. `http` uses an
identity-matched HTTP client and never escalates. `auto` tries HTTP for GETs and uses the
selected browser context for explicit challenges or unsupported HTTP identity/cookie
semantics. Auto POST goes directly to the browser, preventing speculative replay.
HTTP and browser requests share the selected context's cookie state and fixed proxy.
Routed responses include execution mode and classification diagnostics; a browser retry
is not a guarantee that a challenge was solved.

HTTP currently supports verified native identity profiles and the verified default English
language case. Uncaptured language variants, partitioned/SameParty cookies, overlapping
host-only/domain cookie scopes and unsupported cross-site redirect cookie semantics fail
closed. Use browser mode when those semantics are needed.

Unknown fields are rejected rather than ignored. A GET without custom headers leaves all
headers under browser control. `waitInSeconds` accepts a nonnegative numeric delay within
`maxTimeout`; `returnScreenshot` adds a Base64 PNG in `solution.screenshot`. Both require
browser execution: `auto` selects the browser directly, and explicit `http` rejects them.
`returnOnlyCookies` skips the delay but keeps a requested screenshot. Enabled POST capture
renders its already-fetched body locally without resending the POST. Original response
status and headers remain the initial fetch metadata.

`disableMedia` is a boolean that blocks page-routed image, stylesheet and font requests
for this fetch only. It selects browser execution in `auto` and is rejected by explicit
`http`. Audio/video are unaffected. Service-worker-handled requests can bypass page
routing; this option does not disable or modify service workers.

`solveCaptcha: true` attempts one recognized widget on browser/auto GET, including
embedded Turnstile. Auto mode goes directly to the browser. A successful attempt
returns `solution.captcha_provider` and `solution.captcha_token`; cookie-only replies
retain both. Turnstile first uses the native checkbox click, then a visible-checkbox
fallback that temporarily widens the Cloudflare frame. Interaction stays within the
request deadline. Ordinary fetches still handle blocking Cloudflare interstitials
automatically, but do not request embedded widget solving.

Custom GET headers require an explicit `headerScope`:
`document` applies them only to the initial main-frame navigation, while `origin` applies
them only to requests with the target URL's exact scheme, host, and effective port. Neither
scope sends headers to redirects on another origin, subdomains, or third-party resources.
Browser-controlled and fingerprint headers (`Host`, `Cookie`, `User-Agent`, `Accept`,
`Origin`, `Referer`, `Sec-*`, and similar) are always rejected. `request.post` accepts only
`Content-Type`, scoped naturally to its single page-context fetch.

For an authenticated initial navigation without exposing the credential to subresources:

```json
{
  "cmd": "request.get",
  "url": "https://example.com/private",
  "headers": { "Authorization": "Bearer token" },
  "headerScope": "document"
}
```

Use `origin` instead only when every request to that exact origin needs the custom header.

Response envelope:

```json
{
  "status": "ok",
  "message": "",
  "startTimestamp": 1710000000000,
  "endTimestamp": 1710000001234,
  "version": "prowl/0.1.0",
  "solution": {
    "url": "https://example.com/",
    "status": 200,
    "headers": { "content-type": "text/html" },
    "response": "<!DOCTYPE html>...",
    "cookies": [{ "name": "session_id", "value": "...", "domain": ".example.com", "path": "/" }],
    "userAgent": "Mozilla/5.0 ..."
  }
}
```

`request.post` first loads the request URL's origin root in the same tab and profile, then
issues a real `POST` from the page's own `fetch` implementation, so it keeps the browser's
origin, cookies, TLS fingerprint, and headers and is never downgraded to GET. Loading the
origin root also warms the page for same-origin APIs and supported site protections. A
challenge that appears only on the POST response itself is not automatically solved.

Errors return `"status": "error"` with a caller-safe `message`. Validated command errors
use HTTP 200 (FlareSolverr clients read `status` from the body); malformed transport
payloads use HTTP 400. Messages and logs never contain tracebacks, credentials, proxy
passwords, profile paths, or browser internals.

Other endpoints: `GET /healthz`, `GET /readyz`.

### Example

```bash
curl -s http://127.0.0.1:8191/v1 -H 'Content-Type: application/json' -d '{
  "cmd": "request.get",
  "url": "https://example.com/",
  "maxTimeout": 60000,
  "session": "example"
}' | jq '.solution.cookies'
```

## Interactive browser tabs

A fetch closes its tab group when it returns, so nothing stays on screen. An interactive tab is
the other case: it is opened, navigated, and left open, so a person can watch and drive it on
the headed browser's X display, for example over VNC.

`browser.open` returns the tab's `id`, `url`, `title` and `status`. By default it waits for navigation and
challenge handling to finish. Set `wait: false` to return the tab immediately while Prowl continues
loading it in the background; `browser.list` reports the final url, title and status when the load
finishes. A failed background load leaves the tab open. The egress is never part of a response, so
a reply cannot disclose a proxy url.

Opening a url that is already open on that egress does not open a second tab: the existing tab is
handed back unchanged with `reused: true` and the message `Tab reused`, and only its idle
countdown is refreshed. That is what stops a caller whose own request timed out from leaving a
tab nobody can close by asking again. `newTab: true` overrides the reuse and forces a second tab
for the same url.

An interactive tab runs in the egress's own browser, and therefore shares that egress's profile
directory and profile archive with its fetches. That is deliberate: a Cloudflare clearance
earned by a person clicking through a challenge is bound to the address that solved it, so it
has to be the clearance the fetches then use. While a tab is open the egress is held, so the
idle pool cannot shut that browser down underneath it.

Tabs share the profile, not the work. A fetch still runs in its own transient tab group, so an
open tab does not block fetches and a fetch never closes an open tab. Anonymous `browser.open`
calls serialize per egress, like anonymous fetches, because they touch the one profile.

An isolated session's tab opens in that session's own context instead of the shared profile, and
tab reuse is scoped to the session and its context: a `browser.open` never hands back a shared or
another session's tab. Destroying or expiring the session closes its tabs and its context, while
the persistent profile and every shared tab are left alone.

A tab is kept until it is closed. Set `PROWL_INTERACTIVE_IDLE_SECONDS` to a positive number of
seconds to close one that has gone untouched for that long; `browser.list` refreshes the
countdown only for the `tab` it names, so a client displaying one tab keeps that tab open
without holding every other forgotten tab alive. Unset or `0` disables the timeout.

A caller that loses track of its tabs cannot crowd out the fetch path. When open tabs and
in-flight operations together reach `PROWL_MAX_CONCURRENCY` and a fetch or a new tab is about to
run, the least recently used tab is taken over first, but never the only one: a lone tab is always
left alone because it is the one most likely being watched. `browser.list` refreshes the position
of the named `tab`, so a client displaying a tab protects it from takeover. This is on by default
(`PROWL_STEAL_LEAST_RECENT=true`); set `PROWL_STEAL_LEAST_RECENT=0` to keep every tab until its
idle timeout or an explicit `browser.close`.

```json
{ "cmd": "browser.open", "url": "https://example.com/", "proxy": { "name": "work" } }
```

```json
{
  "status": "ok",
  "message": "Tab opened",
  "tab": { "id": "tab-1", "url": "https://example.com/", "title": "Example Domain", "status": 200 },
  "reused": false
}
```

`browser.close` reports the ids it closed, and closing a tab that is not open is a no-op, so the
command is safe to retry.

## Browser engine

The Chromium build Prowl launches comes from an engine, installed as an extra and picked with
`PROWL_BROWSER_ENGINE`: `chimpbrowser` (default, `prowl[chimpbrowser]`), `cloakbrowser`
(`prowl[cloakbrowser]`) or `clearcote` (`prowl[clearcote]`). Install several with
`pip install "prowl[chimpbrowser,cloakbrowser,clearcote]"`. One engine runs per Prowl process.

The engine owns the binary, its fingerprint switches, the persistent launch and humanized input.
Everything else, including contexts, egress, the CDP gateway and challenge solvers, is the same
for both. Prowl translates its own settings for each engine SDK, so no SDK-specific variables are
needed, and it never lets an SDK update its binary on its own.

The binary comes from, in order:

1. `PROWL_BROWSER_BINARY`, a supplied executable.
2. The engine SDK, which downloads and verifies its build. CloakBrowser's SDK does this only
   with a license key.
3. For CloakBrowser without a key, CloakHQ's last keyless build, downloaded from its GitHub
   releases and checked against the signed checksums published there.
4. For ChimpBrowser, the pinned 159 build from its release, downloaded by its SDK: the
   parts are joined and checked against the pinned checksum.

Prefer a 159 build over a 146 one wherever both are available; the 146 keyless build that
CloakBrowser's fallback installs is a legacy last resort.

`scripts/chimpbrowser.sh`, `scripts/cloakbrowser.sh` and `scripts/clearcote.sh` install an
engine's binary and the GeoIP database its SDK reads, ahead of the first launch. The image
build runs the one for its engine.

The Clearcote engine keeps the persona seed in the profile directory, so a profile presents the
same machine on every launch.

## Window size and display

The browser opens a window on the container's X display. Its default launch size is `1920x980`,
which may be larger than the display. `PROWL_WINDOW_SIZE` sets the launch size explicitly as
`WIDTHxHEIGHT`, for example `1600x900`.

The configured size sets the initial window and reported screen size. With ChimpBrowser and
CloakBrowser, the page viewport follows the space available inside the window and can be smaller.
Clearcote also uses the
configured dimensions for its page viewport. Leaving the setting unset keeps the default size.

The window is always placed at the origin, so the window manager fits it to the screen rather than
Chromium restoring a placement saved for a larger display, which would leave the window's right and
bottom edges out of reach.

## CLI

```bash
# one-shot URL fetch
prowl fetch https://example.com/ --timeout 60 -o page.html

# run the service
prowl serve --host 0.0.0.0 --port 8191
```

Exit status: `0` on success, `1` when the fetch fails, `2` for CLI usage errors.

## Docker

```bash
cp .env.example .env
docker compose up --build
```

The compose file runs the service next to an Xvfb display (headed browser needs a
display), mounts the `prowl-state` volume at `/state` for the persistent profile, sets
`shm_size: 2gb`, and
healthchecks `/healthz`. The service listens on `8191` on the Compose network only; it is
not published to the host by default. For an opt-in localhost-only debugging bind, use the
commented `ports` block in `docker-compose.yml`. The image installs one browser engine with
its binary and GeoIP database, ChimpBrowser by default; build with
`--build-arg PROWL_BROWSER_ENGINE=clearcote` for Clearcote. The image runs as a non-root user,
and keeps Chromium's `--no-sandbox` because containers do not grant the user namespaces its
sandbox needs. Compose builds
locally from this public source with the tag `prowl:local`. Release builds also publish an
authenticated, private image at `ghcr.io/imxeren/prowl`; no public Prowl image is published.

Prowl's image helper optionally improves fingerprint fidelity with a trusted Windows font
archive while keeping it outside the source context and Git history:

```bash
# Public-source build without private fonts
bash .github/scripts/build-image.sh --load --tag prowl:local

# Local archive (resources/fonts.zip is also accepted)
bash .github/scripts/build-image.sh \
  --font-archive /private/path/fonts.zip \
  --load --tag prowl:local

# Or fetch fonts.zip from a private Git LFS repository
PROWL_FONT_GITHUB_TOKEN=github_pat_... \
PROWL_FONT_REPOSITORY=owner/font-assets \
bash .github/scripts/build-image.sh --load --tag prowl:local
```

`PROWL_FONT_REPOSITORY` defaults to Prowl's configured font repository;
`PROWL_FONT_REF` and `PROWL_FONT_ARCHIVE_PATH` select another revision or path. Temporary
checkout and font material are removed after every build. If neither a local archive nor a
font token is supplied, the same helper builds successfully with the Dockerfile's empty
font context. Advanced callers can still provide a directory containing `fonts.zip` as
Docker's read-only `windows_fonts` named build context. BuildKit secrets are not used
because their payload is limited to 500 KiB, which is too small for the font archive.

## Browser-backed access and live smoke tests

The service keeps one persistent, warmed CloakBrowser profile and performs requests inside
that real browser session. This preserves site-issued cookies and browser state across
requests instead of fabricating or synthesizing them. Supported challenge pages can be
handled as part of normal navigation, while ordinary JavaScript-heavy pages use the same
browser path without any challenge-specific behavior.

Live websites are **smoke tests**, not deterministic CI. The default test suite never
touches the network: the browser is replaced by a fake backend and a local HTTP fixture, so
runs are reproducible offline. Any live target check is opt-in and must be run explicitly.

## Extensions and managed policy

Both are deployment configuration rather than per-request input, because the browser and its
persistent profile are shared by every request. Both are read at launch, so a change needs a
restart.

`PROWL_EXTENSIONS_DIR` points at a directory of unpacked extensions. Each immediate
subdirectory holding a `manifest.json` is loaded with `--load-extension` and
`--disable-extensions-except`, so the browser runs exactly that set. A subdirectory without a
manifest, or with one that will not parse, is skipped with a warning rather than failing the
launch. An absent or empty directory launches exactly as it did before the option existed.

Use Manifest V3 extensions. Page-accessing extensions are visible to sites and can affect
browser identity.

`PROWL_POLICY_DIR` points at a directory of managed policy JSON files. Chromium reads managed
policy from a system directory whose path depends on how the build is branded: a Chromium build
reads `/etc/chromium/policies/managed` and a Chrome-branded build reads
`/etc/opt/chrome/policies/managed`. Prowl writes policy files into both directories where
permitted; only the path read by the browser applies. An unprivileged container must mount the
policy directory at the appropriate path.

For unpacked extensions, `ExtensionSettings` controls permitted hosts and toolbar pinning:

```json
{
  "ExtensionSettings": {
    "*": {
      "toolbar_pin": "force_pinned",
      "runtime_allowed_hosts": ["https://*"],
      "runtime_blocked_hosts": []
    }
  }
}
```

Prowl does not pre-grant permissions that require a user click in the browser. Grant them there; the persistent profile retains them across restarts.

## Releases

- `main` produces stable GitHub Releases and immutable `ghcr.io/imxeren/prowl:<version>`
  image tags, with `latest` moving to the newest stable image.
- `dev` produces prerelease GitHub Releases on the `dev` channel and immutable versioned
  image tags, with `dev` moving to the newest prerelease image.
- Release assets are the audited Python wheel and source archive.
- Each published image is a multi-platform index covering `linux/amd64` and `linux/arm64`.
  Both platforms are built natively on their own runner, `amd64` by the release job and
  `arm64` on an arm64 runner that merges its manifest into the tags the release created,
  so no emulation is involved. A failure there leaves the `amd64` image published and
  unchanged rather than replacing it with something incomplete.
- The GHCR package is private and requires authorization; it is not a public distribution
  channel. Retention keeps the newest two stable and three prerelease image versions.
  A multi-platform image is one tagged index plus one untagged manifest per platform, so
  retention resolves the platform manifests of every image it keeps and never removes one
  a retained image still references; only manifests whose parent it removed are pruned, and
  a resolution failure leaves untagged manifests in place.
- The image is published with a personal access token, never `GITHUB_TOKEN`. A
  `GITHUB_TOKEN` push links the package to the workflow repository, and a package linked to a
  public repository is created public. A token push creates an unlinked package, and an
  unlinked package is private, so the published image is private by construction.
  `PROWL_GHCR_TOKEN` needs `write:packages`, and `delete:packages` as well if retention is to
  prune old versions.
- The guards around that are checks, not the mechanism. Before anything is uploaded, an
  existing package must report private, and the same is verified after the push. A package
  that does not exist yet is allowed through, because the token push creates it unlinked and
  private, so the first release needs no manual bootstrap.

Prowl is not published to a public package or container registry. Install from source, a
GitHub Release asset, or a pinned Git revision, build locally, or authenticate to the
private image when access has been granted.

## License

Prowl source is distributed under **GPL-3.0-only**. See `LICENSE`.

Powered by [CloakBrowser](https://github.com/CloakHQ/CloakBrowser). The image build
downloads the CloakBrowser Binary from the official CloakHQ channel. That Binary is
proprietary and is **not** covered by Prowl's GPL license; it is governed by its own
[CloakBrowser Binary License](https://github.com/CloakHQ/CloakBrowser/blob/main/BINARY-LICENSE.md).
An image built here that contains the Binary is for personal/internal use and must not be
redistributed or published without a separate license from CloakHQ.

## Development

```bash
uv venv
uv pip install -e '.[dev,cloakbrowser]'
uv run pytest
uv run ruff format --check . && uv run ruff check .
uv run python -m build
```

For an opt-in manual browser check against a URL:

```bash
uv run python -m prowl.browser.test https://example.com/ --timeout 60
```
