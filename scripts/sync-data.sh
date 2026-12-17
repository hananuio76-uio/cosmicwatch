#!/bin/bash
# Sync pipeline outputs to web application
set -e

SOURCE_DIR="cosmicwatch_pipeline/data/database"
TARGET_DIR="db"

echo "Syncing data from $SOURCE_DIR to $TARGET_DIR..."

if [ ! -f "$SOURCE_DIR/cosmicwatch.db" ]; then
  echo "Error: Database not found in pipeline! Run python load.py first."
  exit 1
fi

cp "$SOURCE_DIR/cosmicwatch.db" "$TARGET_DIR/"
cp "cosmicwatch_pipeline/data/processed/asteroids_clean.csv" "$TARGET_DIR/"
cp "cosmicwatch_pipeline/data/processed/analysis_report.json" "public/data/report.json"

echo "Sync complete."
