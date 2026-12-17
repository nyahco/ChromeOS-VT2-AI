# StudySnap for ChromeOS

![StudySnap](assets/main.jpg)

![ChromeOS](https://img.shields.io/badge/ChromeOS-Dev%20Mode-4285F4?logo=googlechrome&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-3.5%20Flash--Lite-8E75B2?logo=googlegemini&logoColor=white)

> Capture a practice question on a Chromebook and get the answer in a native ChromeOS desktop notification—no browser extension, background web server, pip packages, or remote PC required.

## How it works

1. **Capture:** You take a partial screenshot on ChromeOS (saved to `~/MyFiles/StudyShots`).
2. **Watch & Send:** `study.py` watches `~/MyFiles/StudyShots` for new screenshots and sends them to Gemini via HTTPS.
3. **Notify:** `desktop.py` posts the answer directly to ChromeOS using the Exo Wayland notification interface (`/run/chrome/wayland-0`).
4. **Follow-up:** You can send multi-part questions, chat in VT-2 with `bash ~/chat`, or reset/stop the session from the notification card.

## Setup on any compatible Chromebook

Requirements:
- An authorized ChromeOS shell (e.g. VT-2 on a compatible Chromebook)
- Python 3.11+
- `libwayland-client` and `/run/chrome/wayland-0` (Exo Wayland notification interface)
- A Gemini API key (for live mode; demo mode works offline)

Clone or copy this repository onto the Chromebook and run the installer:

```sh
bash install.sh
```

Then:
1. Run `bash ~/snap --demo` to verify notifications without using an API key.
2. In ChromeOS Screen Capture settings, set the save folder to **My files → StudyShots**.
3. Run `bash ~/snap --save-key` to save your Gemini API key, then `bash ~/snap` to start a live session.

## Session controls & features

Use `bash ~/snap --save-fallback` to validate and replace the optional backup credential or `bash ~/snap --forget-fallback` to remove it for future sessions. Saved-key sessions try the fallback on authentication or access rejection (401, 403 or explicit invalid-key 400). A retried request includes recent context and counts toward the session limit. The backup project may incur charges. Rate limits and service errors retain their normal handling. Each new session tries the primary first.

During a live session, run `bash ~/chat` in VT-2. Type a message at the `You>` prompt and press Enter. Typed messages and screenshots share the last five turns, request limit and timer. Use `/reset` for a new topic or `/exit` to leave chat while the watcher continues. Chat uses a local socket in the private profile state directory. Other processes running as the same user can also use this socket. Replies are visible in the terminal and desktop notifications.

Live replies also print in the signed-in VT-2 shell. No answer log is created. If VT-2 is logged out or unavailable, notifications still work. Resetting the conversation leaves previous terminal output visible.

Native sessions keep up to five previous screenshots (8 MiB total) and their replies in RAM. Each request resends this context to Gemini, which may increase charges. Send related parts in order. A “Got this part” reply keeps the partial screenshot in context and leaves its file on disk. Answered files may be deleted while their session copies remain in RAM.

Tap **Reset conversation** on an active notification or use `bash ~/snap --reset`. Wait for “Conversation cleared” before switching topics. This drops conversation history and pending retries without renewing the session limits. It does not recall requests already sent, remove local files or erase provider records. Ending the session also clears memory.

Capture a practice question and see the answer in a native ChromeOS notification. The Python helper uses the Exo Wayland notification interface directly. The native path has no browser component, background web server, package downloads, or remote PC requirement.

## Native setup

The target Chromebook already has the files installed. For another compatible device use an authorized shell with Python 3.11, libwayland-client, and the accessible ChromeOS Exo notification interface at /run/chrome/wayland-0. This interface is not guaranteed to exist on every build. Use only where your administrator permits cloud processing. Run these commands from the extracted repository as your ordinary user.

```sh
mkdir -p ~/.local/share/studysnap ~/MyFiles/StudyShots
cp desktop.py study.py test_study.py ~/.local/share/studysnap/
cp snap snapclear chat ~/
bash ~/snap --demo
```

1. Sign in to the intended ChromeOS account. Start the demo in VT-2. Return to the desktop with Ctrl + Alt + Back.
2. In Screen Capture settings, choose **Select folder → My files → StudyShots** if allowed. This changes the save destination for all future screenshots until you change it back.
3. Press Ctrl + Shift + Show windows, choose partial capture and drag around a practice question. Look for a demo notification. Press **Stop session** before starting a live session.
4. For live use, run `bash ~/snap` in VT-2. Type `START` after the saved key is validated. Without a saved key you can enter one for a single session. The launcher checks model access before enabling uploads. A blank key prompts again. Use the explicit demo option to skip Gemini. The session also accepts GEMINI_API_KEY from the terminal environment. Avoid putting keys into shell history, chat or Git. The Windows shortcut provided separately works on the configured home network via SSH. Leave that window open if using SSH.
5. Return to the desktop. New screenshots in StudyShots automatically go to Gemini. The notification gives only the final answer. For multiple choice it requests the letter and exact option text. Expand it to see more. The model can make mistakes.

## Sign-in prompt on the configured Chromebook

The optional `studysnap.conf` job is specific to this ChromeOS developer image. It runs as chronos after ChromeOS starts a user session, with no elevated privileges for Python. It requires both an opt-in marker and a saved key in the current profile. The installed job is separate from the SSH server. A ChromeOS update can replace the system job.

After signing in, choose **Start session** on the StudySnap notification. The helper waits up to 15 minutes. Dismissing the prompt leaves uploads off. Only pressing the start button triggers key validation and starts watching for new captures. Manual use through `bash ~/snap` remains available. The helper stops with the ChromeOS UI.

Run `unlink ~/.local/state/studysnap/login-enabled` to turn off future prompts for this profile, or `touch ~/.local/state/studysnap/login-enabled` to turn them back on. These commands do not interrupt an active session. Stop that separately with **Stop session**. The optional prompt also requires login.py alongside the other native files. The offline checks in test_login.py exercise the prompt logic.

## Remember a key

Run `bash ~/snap --save-key` once, or use the separate Windows key setup launcher. Paste an authorized key only into the hidden terminal prompt. The helper validates it with Google before saving it, outside the repository, in `~/.local/state/studysnap/gemini.key` with permissions 0600. The key relies on the profile filesystem for encryption at rest. Programs running as the same user or root can read it while signed in. The GEMINI_API_KEY environment variable takes precedence.

Run `bash ~/snap --forget-key` to remove that copy. This does not revoke the key at Google or clear an active session. Use the save command again to replace it.

## Scope and privacy

Live mode sends **every new matching screenshot in StudyShots**, including full-screen shots. Never capture credentials, private or restricted materials during a live session. For a different save destination or language, check the filename filter in study.py before use. The current filter expects English names beginning with Screenshot followed by a space, dash or underscore, and ending in .png.

- The session stops after 2 hours or 80 requests. Tap **Stop session** on an active card or press Ctrl+C in the terminal. Dismissing a card does not stop the watcher. A request already transmitted cannot be recalled. No automatic restarts.
- Old filenames, symbolic links, duplicates and PNGs over 4 MiB are excluded. Original screenshots remain in your folder. Review or remove them in Files when finished.
- Native mode uses Gemini 3.5 Flash-Lite via HTTPS with a key in a header. Charges and Google data policies may apply. The program does not save answers. Keys entered during a normal launch are used only for that session. ChromeOS notifications may be seen by other people. The native client does not require pip.
- The [Google API key guide](https://ai.google.dev/gemini-api/docs/api-key) explains credentials. Network access is needed for real responses.
- Live sessions permanently delete the original screenshot after posting its answer notification. Demo shots, failed requests, requests for a clearer crop and changed files stay in StudyShots. Posting cannot confirm that you saw the notification.
- Run `bash ~/snapclear` to permanently delete completed screenshot PNGs from My files / StudyShots. This bypasses Trash and reports the number and total size of deleted files. Stop the session first if you want to cancel pending retries.
- HTTP 503 triggers two retries after 3 and 6 seconds. Each screenshot attempt counts toward the original session limit. After repeated 503s the watcher accepts new captures, including a retake of the failed shot. Other provider errors stop the session. If the initial model check still fails after retries, start again later.

## Verification

From the native installation folder, run `LD_LIBRARY_PATH=/usr/local/lib64 python3 -B test_study.py`. Add `--notify` for a test through the real ChromeOS desktop. These checks use temporary files, a synthetic PNG and a mock response, without external image uploads.

## Earlier prototypes

The following browser experiments are independent of the native setup. Do not run them for the native workflow.

## Try the notification test

1. Use an account where local scripts, notifications, screen capture and cloud processing are permitted. Use Python 3.11+, OpenSSL and Bash. From this directory run `bash start.sh`. ChromeOS developer shells may need the library path set by the launcher.
2. Visit http://127.0.0.1:8765 in Chrome on that device. Select **Connect notifications** and allow notifications. Close the tab after pairing. Wait about eight seconds for the test. If Chrome blocks this, consult the account administrator.
3. In ChromeOS Screen Capture settings choose **My files → StudyShots**. This changes the destination for future captures. Switch back when finished. Use Ctrl + Shift + Show windows for a partial screenshot. Without an API key the result is a local test message only.
4. Stop with Ctrl+C in the foreground terminal. The helper does not start automatically after reboot. If launched remotely from its installation folder, check the process ID in run.pid belongs to this instance before stopping it.

## Enable explanations

Stop the test instance first. Run `bash start.sh --key` in a private terminal. The prompt hides your Gemini API key and uses it for this process only. Keep secrets out of chat, Git and managed browser forms. The helper also accepts GEMINI_API_KEY in its environment. The default Gemini REST client needs no pip installation. Set GEMINI_MODEL to an available Gemini image-capable model if the default gemini-flash-latest alias is unavailable.

Optional SDK mode requires the official google-genai package in a compatible Python environment. Run `USE_GENAI_SDK=1 bash start.sh --key`. See [Google GenAI libraries](https://ai.google.dev/gemini-api/docs/libraries) and [image input](https://ai.google.dev/gemini-api/docs/image-understanding).

## What leaves the device

The helper watches only new or changed .png files directly inside ~/MyFiles/StudyShots. It holds one crop up to 4 MiB for two minutes. Old files are ignored on startup. An empty Web Push message goes to Google's FCM endpoint. Push traffic exposes timing and subscription metadata. The worker gets the filename and an expiring ID from the local helper.

**Tapping the notification body or Explain sends the crop to Gemini** if a key is configured. Dismiss to skip. One request can incur API charges. Only share material you have permission to send. Notifications may be visible on screen or in notification history. Original files remain in the folder and use storage. No automatic deletion. Other programs with local access may interact with the loopback service. Use on a trusted device.

The signing key and subscription endpoint live under ~/.local/state/studysnap with owner-only access. The browser can revoke notifications in site settings. For a deployment, set VAPID_CONTACT to a real mailto URI. The built-in placeholder is for testing.

## Checks

Run `LD_LIBRARY_PATH=/usr/local/lib64 python3 -B check.py` for offline signature, request, and consent checks. Run `node worker-test.cjs` on a development machine for simulated service worker events. Neither test uses live AI or proves notification delivery. The helper assumes one signed-in profile and a Chrome FCM subscription. Chrome may delay notifications when offline or asleep.

## Standalone toolbar extension

The extension folder is an alternative to the Python helper. It runs independently and requires no localhost page, Python process or remote PC. It requires approval on managed browsers with an extension allowlist. An installable distribution through the Chrome Web Store or an administrator is a separate step. An unpacked test ID is not a published extension ID.

On an approved installation, open the toolbar button on a permitted HTTP or HTTPS page. Drag over a practice question in the preview. Enter an authorized Gemini API key in the popup and choose **Explain selection**. Leave the popup open until the response arrives. Use **Forget key** to remove the session key. Closing the popup discards the preview and answer.

The activeTab permission allows a visible-tab snapshot after a user gesture. The extension holds that snapshot locally in popup memory. Only the selected PNG crop and a study prompt are included in the Gemini request. The storage permission keeps the key in Chrome session storage. The only server permission is for generativelanguage.googleapis.com. There is no background worker, automatic capture, extension telemetry, notification permission or remote control. Use only on material you can share. Gemini requests may incur charges. The API key is accessible to the local extension runtime. Do not use sensitive credentials on a device you do not trust.
