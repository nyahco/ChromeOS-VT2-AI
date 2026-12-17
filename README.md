# StudySnap

A small ChromeOS experiment for studying from cropped PNGs. Python listens only on 127.0.0.1. A Chrome service worker handles notifications. No browser extension, always-open tab, or PC connection is required by the design. Real delivery depends on Web Push support, site permissions and network policy.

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
