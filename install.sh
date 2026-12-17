#!/usr/bin/env bash
set -euo pipefail
umask 077
export LD_LIBRARY_PATH="/usr/local/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

# StudySnap installer for compatible Chromebooks (ChromeOS VT-2 / developer shell)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="${HOME}/.local/share/studysnap"
SHOTS_DIR="${HOME}/MyFiles/StudyShots"

echo "Checking StudySnap compatibility..."

if (( EUID == 0 )); then
  echo "Run this as the signed-in Chromebook user without sudo." >&2
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 is required (Python 3.11+)." >&2
  exit 1
fi

cd "$SCRIPT_DIR"
python3 -B - <<'PY'
import sys
if sys.version_info < (3, 11):
    sys.exit("StudySnap needs Python 3.11 or newer.")
try:
    import study
    from desktop import Desktop
    ui = Desktop()
    ui.finish()
except (ImportError, OSError, RuntimeError, AttributeError) as error:
    sys.exit(f"StudySnap cannot start here. Sign in and use a compatible ChromeOS host shell. {error}")
PY

for file in snap snapclear chat; do
  if [[ -L "$HOME/$file" ]] || { [[ -e "$HOME/$file" ]] && ! grep -qE 'studysnap|HOME/snap' "$HOME/$file"; }; then
    echo "Please move the existing $HOME/$file before installing." >&2
    exit 1
  fi
done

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
echo "  1. Set Screen Capture to save in My files -> StudyShots."
echo "  2. Run bash ~/snap --demo and take a new screenshot."
echo "  3. Tap Stop session, then run bash ~/snap for live mode."
