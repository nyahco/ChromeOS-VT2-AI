#!/usr/bin/env bash
set -euo pipefail

# StudySnap installer for compatible Chromebooks (ChromeOS VT-2 / developer shell)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="${HOME}/.local/share/studysnap"
SHOTS_DIR="${HOME}/MyFiles/StudyShots"

echo "Installing StudySnap..."

if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 is required (Python 3.11+)." >&2
  exit 1
fi

if [[ ! -S /run/chrome/wayland-0 ]]; then
  echo "Warning: /run/chrome/wayland-0 was not found."
  echo "Native ChromeOS notifications require running on a compatible ChromeOS shell with Exo Wayland access."
fi

mkdir -p "${INSTALL_DIR}" "${SHOTS_DIR}"

cp "${SCRIPT_DIR}/desktop.py" \
   "${SCRIPT_DIR}/study.py" \
   "${SCRIPT_DIR}/login.py" \
   "${SCRIPT_DIR}/test_study.py" \
   "${SCRIPT_DIR}/test_login.py" \
   "${SCRIPT_DIR}/test_chat.py" \
   "${SCRIPT_DIR}/test_recovery.py" \
   "${SCRIPT_DIR}/test_terminal.py" \
   "${SCRIPT_DIR}/test_keys.py" \
   "${INSTALL_DIR}/"

cp "${SCRIPT_DIR}/snap" "${SCRIPT_DIR}/snapclear" "${SCRIPT_DIR}/chat" "${HOME}/"
chmod +x "${HOME}/snap" "${HOME}/snapclear" "${HOME}/chat"

echo ""
echo "StudySnap installed to ${INSTALL_DIR}"
echo "Screenshot folder: ${SHOTS_DIR}"
echo ""
echo "Next steps:"
echo "  1. Test with demo mode:   bash ~/snap --demo"
echo "  2. Save your Gemini key:  bash ~/snap --save-key"
echo "  3. Start a live session:  bash ~/snap"
echo "  4. In ChromeOS Screen Capture settings, set folder to: My files -> StudyShots"
