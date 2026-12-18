#!/usr/bin/env bash
set -euo pipefail
umask 077
export LD_LIBRARY_PATH="/usr/local/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

# ChromeOS-VT2-AI installer for compatible Chromebooks (ChromeOS VT-2 / developer shell)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="${HOME}/.local/share/chromeos-vt2-ai"
# Keep existing sign-in jobs and local launchers working on upgrade.
if [[ ! -d "$INSTALL_DIR" && -d "$HOME/.local/share/studysnap" ]]; then
  INSTALL_DIR="$HOME/.local/share/studysnap"
fi
SHOTS_DIR="${HOME}/MyFiles/StudyShots"

echo "Checking ChromeOS-VT2-AI compatibility..."

if [[ $(id -un) != chronos ]] || ! command -v crossystem >/dev/null || [[ $(crossystem cros_debug) != 1 ]]; then
  echo "Back up your files first. Enabling Developer Mode wipes local data." >&2
  echo "Use Developer Mode, sign in to ChromeOS, then open VT-2 (Ctrl+Alt+Forward)." >&2
  echo "Log in as chronos and run bash install.sh without sudo." >&2
  exit 1
fi

if [[ ! -S /run/chrome/wayland-0 ]]; then
  echo "Sign in to the ChromeOS desktop before installing. No Wayland display found." >&2
  exit 1
fi

die() { echo "$*" >&2; exit 1; }
usable() {
  [[ -x "$1" ]] && "$1" -IB -c 'import sys, ctypes, fcntl, ssl, socket, urllib.request; sys.exit(sys.version_info < (3,11))' >/dev/null 2>&1
}

release=20261215
version=3.12.16
runtime="/usr/local/chromeos-vt2-ai-python-$version-$release"
python=$(type -P python3 || true)
if ! usable "$python"; then
  python="$runtime/bin/python3"
  if ! usable "$python"; then
    case "$(uname -m)" in
      x86_64) arch=x86_64; digest=482ab7e324d42b0701f9ae88a8a86e9591b84a9a89d69e91d760796474609aad ;;
      aarch64|arm64) arch=aarch64; digest=377068f63325422b75679c9c1b3f9a73d5630ea545b289cfe4bc6b969dfd1c20 ;;
      *) die "Automatic Python installation supports x86_64 and arm64. Install Python 3.11+ first on this device." ;;
    esac
    for tool in curl tar gzip sha256sum mktemp; do
      command -v "$tool" >/dev/null || die "Python setup needs $tool on this Chromebook."
    done
    [[ -w /usr/local ]] || die "Python setup needs a writable /usr/local. Ask the device owner to install Python 3.11+."
    [[ ! -e "$runtime" && ! -L "$runtime" ]] || die "The Python installation at $runtime is unusable. Check it before retrying."
    echo "Installing Python $version for ChromeOS-VT2-AI in $runtime..."
    stage=$(mktemp -d /usr/local/.chromeos-vt2-ai-python.XXXXXXXX)
    trap 'rm -rf -- "$stage"' EXIT
    url="https://github.com/astral-sh/python-build-standalone/releases/download/$release/cpython-$version%2B$release-$arch-unknown-linux-gnu-install_only_stripped.tar.gz"
    curl --proto '=https' --proto-redir '=https' -fLsS --retry 2 --connect-timeout 15 --max-time 180 "$url" -o "$stage/python.tgz" || die "Python download failed. Check your connection and retry."
    printf '%s  %s\n' "$digest" "$stage/python.tgz" | sha256sum -c - || die "Python checksum failed. Nothing was installed."
    tar -xzf "$stage/python.tgz" -C "$stage" --no-same-owner
    usable "$stage/python/bin/python3" || die "The downloaded Python cannot run on this ChromeOS build."
    mv -Tn "$stage/python" "$runtime"
    usable "$python" || die "Could not start Python at $python."
  fi
fi
echo "Using $python"

cd "$SCRIPT_DIR"
"$python" -B - <<'PY'
import sys
if sys.version_info < (3, 11):
    sys.exit("ChromeOS-VT2-AI needs Python 3.11 or newer.")
try:
    import study
    from desktop import Desktop
    ui = Desktop()
    ui.finish()
except (ImportError, OSError, RuntimeError, AttributeError) as error:
    sys.exit(f"ChromeOS-VT2-AI cannot start here. Sign in and use a compatible ChromeOS host shell. {error}")
PY

for file in snap snapclear chat; do
  if [[ -L "$HOME/$file" ]] || { [[ -e "$HOME/$file" ]] && ! grep -qE 'chromeos-vt2-ai|studysnap|HOME/snap' "$HOME/$file"; }; then
    echo "Please move the existing $HOME/$file before installing." >&2
    exit 1
  fi
done

mkdir -p "${INSTALL_DIR}" "${SHOTS_DIR}"
printf '%s\n' "$python" > "$INSTALL_DIR/python-path"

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
echo "ChromeOS-VT2-AI installed to ${INSTALL_DIR}"
echo "Screenshot folder: ${SHOTS_DIR}"
echo ""
echo "Next steps:"
echo "  1. Set Screen Capture to save in My files -> StudyShots."
echo "  2. Run bash ~/snap --demo and take a new screenshot."
echo "  3. Tap Stop session, then run bash ~/snap for live mode."
