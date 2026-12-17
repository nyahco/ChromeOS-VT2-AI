# StudySnap setup help

[Back to the demos](../README.md)

The animations illustrate a sample conversation. Actual notifications depend on your ChromeOS build, and Gemini can make mistakes.

## First run

Use an authorized ChromeOS host shell while signed in. The native app needs Bash, Python 3.11+, libwayland-client and the Exo notification interface at `/run/chrome/wayland-0`. The quick install also uses curl and tar. The ZIP option works without those tools. No pip packages, extension or server setup required.

If you already have the repo, run `bash install.sh` from the repo folder. Stop any old session before updating. The installer leaves your saved keys alone. It does not enable a background job.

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
- Keys are stored in plain text with owner-only permissions in `~/.local/state/studysnap`. Processes running as your user or root can read them and use the local chat socket. A fallback can receive your context and incur charges if the primary key is rejected. Keep keys out of code, chat and Git.

[Older browser experiments](prototypes.md)
