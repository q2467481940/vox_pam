#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
MODEL_ID="${MODEL_ID:-$SCRIPT_DIR/pretrained_models/VoxCPM2}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8810}"

# Parse arguments
LOAD_DENOISER=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --load-denoiser) LOAD_DENOISER="--load-denoiser"; shift ;;
    --model-id) MODEL_ID="$2"; shift 2 ;;
    --host) HOST="$2"; shift 2 ;;
    --port) PORT="$2"; shift 2 ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

echo "=== VoxCPM2 Streaming TTS Server ==="
echo "Model:  $MODEL_ID"
echo "Host:   $HOST"
echo "Port:   $PORT"
[[ -n "$LOAD_DENOISER" ]] && echo "Denoiser: enabled"
echo "====================================="

python "$SCRIPT_DIR/voxcpm2_stream_server.py" \
  --model-id "$MODEL_ID" \
  --host "$HOST" \
  --port "$PORT" \
  $LOAD_DENOISER
