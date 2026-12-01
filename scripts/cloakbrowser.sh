#!/usr/bin/env bash
# Install the CloakBrowser binary and the GeoIP database its SDK reads, for the current user.
set -euo pipefail

python -c "import httpx; from cloakbrowser import download; from prowl.browser.engines import ensure_binary; download.DOWNLOAD_TIMEOUT = httpx.Timeout(300.0, connect=120.0); ensure_binary()"

geoip_dir="${CLOAKBROWSER_CACHE_DIR:-$HOME/.cloakbrowser}/geoip"
mkdir -p "$geoip_dir"
curl --fail --location --retry 5 --retry-all-errors --connect-timeout 30 --max-time 300 \
    --output "$geoip_dir/GeoLite2-City.mmdb" \
    "https://github.com/P3TERX/GeoLite.mmdb/raw/download/GeoLite2-City.mmdb"
