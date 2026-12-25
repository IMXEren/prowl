#!/usr/bin/env bash
# Install the ChimpBrowser binary and the GeoIP database its SDK reads, for the current user.
set -euo pipefail

python -c "from prowl.browser.engines import ensure_binary; ensure_binary()"

geoip_dir="${CHIMPBROWSER_CACHE_DIR:-$HOME/.chimpbrowser}/geoip"
mkdir -p "$geoip_dir"
curl --fail --location --retry 5 --retry-all-errors --connect-timeout 30 --max-time 300     --output "$geoip_dir/GeoLite2-City.mmdb"     "https://github.com/P3TERX/GeoLite.mmdb/raw/download/GeoLite2-City.mmdb"
