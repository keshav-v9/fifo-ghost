#!/usr/bin/env bash
# Downloads one Nasdaq TotalView-ITCH 5.0 sample day, verifies it, and decompresses it once.
#
# Usage: scripts/fetch_itch.sh MMDDYYYY
#   The day must be listed in data/manifest.yaml.
#   FIFO_GHOST_DATA_DIR  where the files go (default: data/ in this repo)
#   FIFO_GHOST_ITCH_URL  the server directory to download from (default: Nasdaq's)
#
# Safe to run again: a finished day is left alone and an interrupted download resumes. See docs/data.md.
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[[ $# == 1 && "$1" =~ ^[0-9]{8}$ ]] || { echo "usage: $0 MMDDYYYY" >&2; exit 2; }
date=${1:4:4}-${1:0:2}-${1:2:2}

manifest=$(realpath "$(dirname "$0")/..")/data/manifest.yaml
data_dir=${FIFO_GHOST_DATA_DIR:-$(dirname "$manifest")}
base_url=${FIFO_GHOST_ITCH_URL:-https://emi.nasdaq.com/ITCH/Nasdaq%20ITCH}

# manifest_get KEY: prints this day's value, or nothing if it is null or missing.
manifest_get() {
  awk -v date="$date" -v key="$1:" '
    $1 == "-" && $2 == "date:" { found = ($3 == date) }
    found && $1 == key && $2 != "null" { print $2 }
  ' "$manifest"
}

# manifest_check KEY VALUE: compares VALUE with the manifest, or records it if the manifest has null.
manifest_check() {
  local want
  want=$(manifest_get "$1")
  if [[ "$want" ]]; then
    [[ "$want" == "$2" ]] || die "$1 of $date is $2, but $manifest says $want"
    return
  fi
  awk -v date="$date" -v key="$1:" -v value="$2" '
    $1 == "-" && $2 == "date:" { found = ($3 == date) }
    found && $1 == key { sub(/null/, value); done = 1 }
    { print }
    END { exit !done }
  ' "$manifest" > "$manifest.tmp" || { rm -f "$manifest.tmp"; die "$manifest has no $1 line for $date"; }
  mv "$manifest.tmp" "$manifest"
  echo "recorded $1: $2"
}

size_of() { stat --format=%s "$1"; }
sha256_of() { sha256sum "$1" | cut -d' ' -f1; }

filename=$(manifest_get filename)
[[ "$filename" ]] || die "$date is not in $manifest; add it there with its regime first"
[[ "$filename" == *.gz && "$filename" != */* ]] || die "bad filename in $manifest: $filename"

mkdir -p "$data_dir"
gz=$data_dir/$filename
raw=${gz%.gz}

# One lock for every day, because they all write the manifest.
exec 9> "$(dirname "$manifest")/.fetch_itch.lock"
flock --nonblock 9 || die "another fetch_itch.sh is running"

if [[ -e "$raw" && "$(manifest_get uncompressed_sha256)" \
      && "$(size_of "$raw")" == "$(manifest_get uncompressed_bytes)" ]]; then
  echo "$raw is already here"
  exit 0
fi

compressed_bytes=$(manifest_get compressed_bytes)
[[ "$compressed_bytes" ]] || die "$date needs compressed_bytes in $manifest; copy it from $base_url/"

if [[ ! -e "$gz" ]]; then
  have=0
  [[ ! -e "$gz.part" ]] || have=$(size_of "$gz.part")
  if (( have > compressed_bytes )); then
    rm "$gz.part"
    have=0
  fi

  # ITCH files grow about threefold when decompressed.
  uncompressed_bytes=$(manifest_get uncompressed_bytes)
  need=$(( compressed_bytes - have + ${uncompressed_bytes:-compressed_bytes * 3} ))
  free=$(df --output=avail --block-size=1 "$data_dir" | tail -n 1)
  (( free >= need )) || die "$data_dir has $(( free / 10**9 )) GB free, but $date needs about $(( need / 10**9 )) GB"

  if (( have < compressed_bytes )); then
    echo "downloading $filename to $data_dir"
    curl --fail --location --retry 5 --speed-limit 1000 --speed-time 60 \
      --continue-at - --output "$gz.part" "$base_url/$filename"
  fi
  size=$(size_of "$gz.part")
  (( size == compressed_bytes )) || die "$gz.part has $size bytes, not $compressed_bytes; run this again to resume"

  # Nasdaq publishes an MD5 for most days. It matters only until the manifest has a SHA-256.
  if [[ ! "$(manifest_get compressed_sha256)" ]]; then
    status=$(curl --silent --show-error --location --retry 5 --output "$gz.md5sum" --write-out '%{http_code}' \
      "$base_url/$filename.md5sum")
    case "$status" in
      200)
        want=$(grep -oiE '\b[0-9a-f]{32}\b' "$gz.md5sum" | head -n 1 | tr '[:upper:]' '[:lower:]') \
          || die "no MD5 in $gz.md5sum"
        got=$(md5sum "$gz.part" | cut -d' ' -f1)
        if [[ "$got" != "$want" ]]; then
          rm "$gz.part"
          die "$filename has MD5 $got, but Nasdaq says $want; deleted it, run this again"
        fi
        echo "MD5 matches Nasdaq's"
        ;;
      404) echo "warning: Nasdaq publishes no MD5 for $filename; checking only its size and gzip CRC" >&2 ;;
      *) die "could not get $filename.md5sum: HTTP $status" ;;
    esac
    rm -f "$gz.md5sum"
  fi
  mv "$gz.part" "$gz"
fi

echo "verifying and decompressing $gz"
sha256=$(sha256_of "$gz")
want=$(manifest_get compressed_sha256)
[[ ! "$want" || "$sha256" == "$want" ]] \
  || die "$gz has SHA-256 $sha256, but $manifest says $want; delete it and run this again"

# gzip checks its own CRC here, and a failure stops the script before anything is recorded.
raw_sha256=$(gzip --decompress --stdout "$gz" | tee "$raw.part" | sha256sum | cut -d' ' -f1)
manifest_check compressed_sha256 "$sha256"
manifest_check uncompressed_bytes "$(size_of "$raw.part")"
manifest_check uncompressed_sha256 "$raw_sha256"
mv "$raw.part" "$raw"
echo "done: $raw"
