#!/usr/bin/env bash
set -euo pipefail

# Download whisper.cpp models to a configurable MODELS_ROOT (default: ~/AI/models/whisper).
# Usage:
#   MODELS_ROOT=~/AI/models ./scripts/download_whisper_cpp.sh small
# Models: tiny, base, small, medium, large-v2, large-v3

MODEL_SIZE="${1:-small}"
MODELS_ROOT="${MODELS_ROOT:-$HOME/AI/models}"
DEST_DIR="${MODELS_ROOT%/}/whisper"
mkdir -p "$DEST_DIR"

case "$MODEL_SIZE" in
  tiny|base|small|medium|large-v2|large-v3) ;;
  *)
    echo "Unsupported model size: $MODEL_SIZE"
    echo "Supported: tiny, base, small, medium, large-v2, large-v3"
    exit 1
    ;;
esac

MODEL_FILE="ggml-${MODEL_SIZE}.bin"
URL="https://huggingface.co/ggerganov/whisper.cpp/resolve/main/${MODEL_FILE}"

echo "Downloading ${MODEL_FILE} to ${DEST_DIR} ..."
curl -L --fail --progress-bar "$URL" -o "${DEST_DIR}/${MODEL_FILE}"
echo "Done. Saved at ${DEST_DIR}/${MODEL_FILE}"
