#!/usr/bin/env bash
# Sync pipeline outputs to the web application.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

sync_file() {
  local source="$1"
  local target="$2"
  if [ ! -f "$source" ]; then
    echo "Error: required pipeline output not found: $source" >&2
    echo "Run the ETL/EDA pipeline before syncing." >&2
    exit 1
  fi
  mkdir -p "$(dirname "$target")"
  cp "$source" "$target"
  cmp -s "$source" "$target" || {
    echo "Error: sync verification failed for $target" >&2
    exit 1
  }
}

echo "Syncing pipeline outputs into the dashboard..."
sync_file "cosmicwatch_pipeline/data/database/cosmicwatch.db" "db/cosmicwatch.db"
sync_file "cosmicwatch_pipeline/data/processed/asteroids_clean.csv" "db/asteroids_clean.csv"
sync_file "cosmicwatch_pipeline/data/processed/analysis_report.json" "public/data/report.json"
echo "Sync complete and verified."
