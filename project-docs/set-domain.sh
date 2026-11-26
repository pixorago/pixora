#!/usr/bin/env bash
# Usage: bash project-project-docs/set-domain.sh new-domain.com [old-domain.com]
# Replaces the domain everywhere it is written (canonical, sitemap, robots,
# Open Graph, JSON-LD, CMS config). Run from the repo root, then review with
# `git diff --stat` before committing.
set -euo pipefail
NEW="${1:?usage: set-domain.sh new-domain.com [old-domain.com]}"
OLD="${2:-zaokalyamamah.online}"
[ "$NEW" = "$OLD" ] && { echo "Nothing to do."; exit 0; }
grep -rIl --exclude-dir=.git --exclude-dir=docs --exclude-dir=project-docs --exclude=sveltia-cms-0.226.0.js -F "$OLD" . | while read -r f; do
  sed -i "s#${OLD}#${NEW}#g" "$f"; echo "updated $f"
done
echo "Remaining mentions of $OLD:"; grep -rIn --exclude-dir=.git --exclude-dir=docs --exclude-dir=project-docs --exclude=sveltia-cms-0.226.0.js -F "$OLD" . || echo "none"
