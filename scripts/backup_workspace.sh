#!/bin/bash

set -euo pipefail

script_dir="$(cd "$(dirname "$0")" && pwd)"
repo_dir="$(cd "$script_dir/.." && pwd)"
repo_name="$(basename "$repo_dir")"
parent_dir="$(dirname "$repo_dir")"
timestamp="$(date +%Y%m%d_%H%M%S)"
backup_dir="$parent_dir/${repo_name}_backup_${timestamp}"

rsync -a --delete-excluded \
  --exclude '.DS_Store' \
  --exclude '__pycache__/' \
  --exclude '*.pyc' \
  "$repo_dir/" "$backup_dir/"

printf 'Backup created: %s\n' "$backup_dir"