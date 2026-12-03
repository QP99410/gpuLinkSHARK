#!/usr/bin/env bash
set -euo pipefail

PLUGIN_PATH="${1:?plugin_path is required}"
DB_USER="${2:-}"
DB_PASSWORD="${3:-}"
DB_DATABASE="${4:?db_database is required}"
DB_HOSTNAME="${5:?db_hostname is required}"
DB_PORT="${6:?db_port is required}"
DB_AUTH="${7:-}"
SSL_ENABLED="${8:-}"
LOG_LEVEL="${9:-INFO}"
PROJECT_NAME="${10:?project_name is required}"
CLEF_URL="${11:-http://127.0.0.1:30000/v1/systemone}"
CLEF_MODEL="${12:-Cloudflare/clef-flash}"
THRESHOLD="${13:-0.7}"

if [ "$LOG_LEVEL" = "None" ] || [ -z "$LOG_LEVEL" ]; then LOG_LEVEL="INFO"; fi
if [ "$CLEF_URL" = "None" ] || [ -z "$CLEF_URL" ]; then CLEF_URL="http://127.0.0.1:30000/v1/systemone"; fi
if [ "$CLEF_MODEL" = "None" ] || [ -z "$CLEF_MODEL" ]; then CLEF_MODEL="Cloudflare/clef-flash"; fi
if [ "$THRESHOLD" = "None" ] || [ -z "$THRESHOLD" ]; then THRESHOLD="0.7"; fi

export HF_HOME="/shared/$USER/hf_cache"
[ -f "/shared/$USER/.hf_token" ] && export HF_TOKEN="$(cat "/shared/$USER/.hf_token")"
export APPTAINER_CONFIGDIR="/shared/$USER/.apptainer"
export APPTAINER_TMPDIR="/local/$USER/apptainer_tmp"
export APPTAINER_CACHEDIR="/local/$USER/apptainer_cache"
SGLANG_SIF="/shared/$USER/containers/sglang-clef.sif"
GPULINK_SIF="$PLUGIN_PATH/gpulinkshark.sif"
mkdir -p "$HF_HOME" "$APPTAINER_CONFIGDIR" "$APPTAINER_TMPDIR" "$APPTAINER_CACHEDIR" "/shared/$USER/containers"

[ -f "$SGLANG_SIF" ] || apptainer pull "$SGLANG_SIF" docker://lmsysorg/sglang:dev-clef
[ -f "$GPULINK_SIF" ] || apptainer build "$GPULINK_SIF" "$PLUGIN_PATH/gpuLinkSHARK.def"

apptainer exec --nv --bind "/shared/$USER:/shared/$USER" "$SGLANG_SIF" sglang serve \
    --model-path "$CLEF_MODEL" \
    --host 127.0.0.1 \
    --port 30000 \
    --mem-fraction-static 0.88 \
    --max-running-requests 8 &
SGLANG_PID=$!

cleanup() {
    kill "$SGLANG_PID" 2>/dev/null || true
    rm -rf "$APPTAINER_TMPDIR" "$APPTAINER_CACHEDIR"
}
trap cleanup EXIT

GPULINK_ARGS=(
    --db-database "$DB_DATABASE"
    --db-hostname "$DB_HOSTNAME"
    --db-port "$DB_PORT"
    --log-level "$LOG_LEVEL"
    --project-name "$PROJECT_NAME"
    --clef-url "$CLEF_URL"
    --clef-model "$CLEF_MODEL"
    --threshold "$THRESHOLD"
    --wait-for-clef-s 600
)
if [ -n "$DB_USER" ] && [ "$DB_USER" != "None" ]; then
    GPULINK_ARGS+=(--db-user "$DB_USER")
fi
if [ -n "$DB_PASSWORD" ] && [ "$DB_PASSWORD" != "None" ]; then
    GPULINK_ARGS+=(--db-password "$DB_PASSWORD")
fi
if [ -n "$DB_AUTH" ] && [ "$DB_AUTH" != "None" ]; then
    GPULINK_ARGS+=(--db-authentication "$DB_AUTH")
fi
if [ -n "$SSL_ENABLED" ] && [ "$SSL_ENABLED" != "None" ]; then
    GPULINK_ARGS+=(--ssl)
fi

apptainer exec --bind "/shared/$USER:/shared/$USER" "$GPULINK_SIF" python3 -m gpulinkshark.main "${GPULINK_ARGS[@]}"
