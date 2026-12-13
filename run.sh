#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
for env_dir in .venv .venv312; do
  if [[ -x "$env_dir/bin/python" ]]; then
    exec "$env_dir/bin/python" -m passgen
  fi
done
echo 'Create .venv and install requirements.txt first (see README.md).' >&2
exit 1
