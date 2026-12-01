#!/usr/bin/env bash
# Install the Clearcote binary and the GeoIP database its SDK reads, for the current user.
set -euo pipefail

PROWL_BROWSER_ENGINE=clearcote python -c "from prowl.browser.engines import ensure_binary; ensure_binary()"

geoip_dir="$(python -c "from clearcote.geoip import geo_cache_root; print(geo_cache_root())")"
archive="$(mktemp)"
trap 'rm -f "$archive"' EXIT
mkdir -p "$geoip_dir"
curl --fail --location --retry 5 --retry-all-errors --connect-timeout 30 --max-time 300 \
    --output "$archive" \
    "https://github.com/daijro/geoip-all-in-one/releases/latest/download/geoip-aio-all.mmdb.zip"
unzip -o -j -q "$archive" "*.mmdb" -d "$geoip_dir"
