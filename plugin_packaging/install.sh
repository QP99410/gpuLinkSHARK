#!/usr/bin/env bash
set -euo pipefail

PLUGIN_PATH="${1:?plugin_path is required}"
cd "$PLUGIN_PATH"

export APPTAINER_CONFIGDIR="/shared/$USER/.apptainer"
mkdir -p "$APPTAINER_CONFIGDIR" "/shared/$USER/containers"

SGLANG_SIF="/shared/$USER/containers/sglang-clef.sif"
GPULINK_SIF="$PLUGIN_PATH/gpulinkshark.sif"

[ -f "$SGLANG_SIF" ] || apptainer pull "$SGLANG_SIF" docker://lmsysorg/sglang:dev-clef
apptainer build --force "$GPULINK_SIF" "$PLUGIN_PATH/gpuLinkSHARK.def"
