# how to set it up

**back up your files first. turning Developer Mode on or off wipes local data.** only do this on a chromebook you have permission to use in Developer Mode.

1. [enable Developer Mode](https://www.chromium.org/chromium-os/developer-library/guides/device/developer-mode/) if it’s off, then sign in to ChromeOS.
2. press **Ctrl + Alt + Forward** (the top-row key where F2 would be) to open VT-2.
3. log in as `chronos`. run `whoami` if you want to check.

run this without sudo. if you already [downloaded the zip](https://github.com/nyahco/ChromeOS-VT2-AI/archive/refs/heads/main.zip), unzip it and run `bash install.sh` inside the folder.

```bash
dir=$(mktemp -d) &&
curl -fL https://github.com/nyahco/ChromeOS-VT2-AI/archive/refs/heads/main.tar.gz -o "$dir/snap.tgz" &&
tar -xzf "$dir/snap.tgz" -C "$dir" &&
bash "$dir/ChromeOS-VT2-AI-main/install.sh"
```

the installer uses Python 3.11+ if it works. otherwise it downloads a [standalone Python](https://github.com/astral-sh/python-build-standalone/releases/tag/20261215) for ChromeOS-VT2-AI and checks its SHA-256 hash. this needs x86_64 or arm64, internet, curl, tar, gzip, sha256sum and a writable `/usr/local`. allow about 150 MB free.

press **Ctrl + Alt + Back** to return to ChromeOS. set your screenshot folder to **My files → StudyShots**. run this in VT-2, switch back and take a screenshot.

```bash
bash ~/snap --demo
```

if you get a notification, tap **Stop session**. get a [Gemini key](https://aistudio.google.com/apikey) and run this.

```bash
bash ~/snap
```

paste your key when it asks. you won't see it while you type.

before you type `START`, know that Gemini gets every new screenshot that matches the file filter in StudyShots, even full-screen ones. it also gets up to five previous turns. ChromeOS-VT2-AI permanently deletes the original after posting an answer. only send what you're allowed to share. Gemini may charge for requests.

<details>
<summary>commands and troubleshooting</summary>

| What happened | What to try |
| --- | --- |
| Installer can’t reach the display | Sign in to ChromeOS and run the installer in the host shell. A Linux container or unsupported ChromeOS build may lack the notification interface. |
| No demo notification | Set the Screen Capture folder to My files → StudyShots, then take a fresh partial screenshot after starting demo mode. Use a new filename like `Screenshot 1.png`, under 4 MiB. Old files, repeated images and links are skipped. |
| Another session is open | Tap **Stop session** on the active card or press Ctrl+C in the shell running it. Dismissing the card leaves the session running. |
| My shell is busy | A manual watcher runs in the foreground. Use another authorized shell for chat or start the watcher from another terminal and leave VT-2 free. |
| Gemini is busy | A 503 retries after 3 and 6 seconds. Each attempt counts. After repeated failures, take a new shot. A 429 means you should check your quota and rate limits. |

## Commands

| Command | What it does |
| --- | --- |
| `bash ~/snap --demo` | Test notifications without uploads or a key. |
| `bash ~/snap --save-key` | Validate and save a key for future runs. |
| `bash ~/snap` | Check model access, then wait for you to type `START`. |
| `bash ~/chat` | Join the session. Enter sends, `/reset` clears context and `/exit` leaves chat. |
| `bash ~/snap --reset` | Clear memory and pending retries without restarting the timer. |
| `bash ~/snap --save-fallback` | Save a backup key for authentication failures. |
| `bash ~/snap --forget-key` or `bash ~/snap --forget-fallback` | Remove the corresponding saved credential for future sessions. |
| `bash ~/snapclear` | **Permanently delete** completed screenshot PNGs in StudyShots, bypassing Trash. |

## What gets shared

- Sessions end at 2 hours or 80 requests. Live mode sends new PNGs starting with `Screenshot` followed by a space, dash or underscore, plus messages you type in chat. Never capture credentials or restricted content.
- Gemini receives up to five previous turns per request (8 MiB history limit). Even after an answered file is deleted, its session copy can be resent. Failed, partial and demo captures may stay on disk.
- Reset clears local context after the confirmation appears. It cannot recall a sent request or erase notifications, terminal output or provider records. The app keeps no answer log. Other people may see the screen.
- Keys are stored in plain text with owner-only permissions in `~/.local/state/chromeos-vt2-ai`. Processes running as your user or root can read them and use the local chat socket. A fallback can receive your context and incur charges if the primary key is rejected. Keep keys out of code, chat and Git.

[Older browser experiments](prototypes.md)

</details>
