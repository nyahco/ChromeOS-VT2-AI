#!/bin/bash
set -eu
umask 077
cd "$(dirname "$0")"
export LD_LIBRARY_PATH="/usr/local/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
if [ "${1:-}" = "--key" ]; then
  read -rsp "Gemini API key (hidden, this session only): " GEMINI_API_KEY
  echo
  export GEMINI_API_KEY
fi
exec python3 -B snap.py
