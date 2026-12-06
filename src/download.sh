#!/bin/sh
# Fetch OMB's consolidated inventories into data/raw/ (not committed).
set -e
cd "$(dirname "$0")/../data/raw"
[ -d inv2024 ] || git clone --depth 1 https://github.com/ombegov/2024-Federal-AI-Use-Case-Inventory inv2024
[ -d inv2025 ] || git clone --depth 1 https://github.com/ombegov/2025-Federal-Agency-AI-Use-Case-Inventory inv2025
git -C inv2024 log -1 --format='2024 repo at %H (%cd)'
git -C inv2025 log -1 --format='2025 repo at %H (%cd)'
