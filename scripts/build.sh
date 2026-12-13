#!/usr/bin/env bash
# Build the two downloadable archives from this repo:
#   dist/dodin.zip       the plugin (for Claude: Customize > Plugins > Upload; ChatGPT plugin import)
#   dist/dodin-menu.zip  the skill alone (for skill-only uploads)
# Deterministic: fixed timestamps and file order, so unchanged sources give identical zips.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf dist && mkdir dist
export TZ=UTC
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT

copy() { rsync -a --exclude __pycache__ --exclude .DS_Store "$@"; }

# Plugin: manifest + skills (+ .mcp.json once the connector is live).
mkdir -p "$stage/dodin"
copy .claude-plugin "$stage/dodin/"
rm -f "$stage/dodin/.claude-plugin/marketplace.json"
copy skills "$stage/dodin/"
[ -f .mcp.json ] && cp .mcp.json "$stage/dodin/"
cp LICENSE "$stage/dodin/"

# Skill only.
mkdir -p "$stage/skill"
copy skills/dodin-menu "$stage/skill/"

zipit() { # dir, output
  (cd "$1" && find . -type f | LC_ALL=C sort | sed 's#^\./##' > "$stage/list" \
    && touch -t 202601010000 $(cat "$stage/list") \
    && zip -X -q "$2" -@ < "$stage/list")
}
zipit "$stage/dodin" "$PWD/dist/dodin.zip"
zipit "$stage/skill" "$PWD/dist/dodin-menu.zip"
ls -l dist
