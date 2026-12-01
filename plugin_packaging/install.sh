#!/usr/bin/env bash
set -euo pipefail

PLUGIN_PATH="${1:?plugin_path is required}"
pip3 install --user --no-deps "$PLUGIN_PATH"
