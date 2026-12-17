![StudySnap on ChromeOS. Crop a question about planets and the notification answers B. Uranus.](assets/capture.gif)

i made **StudySnap** because i got tired of switching tabs just to ask Gemini one thing. screenshot a practice question and the answer pops up on your Chromebook.

[try it](#try-it) · [ask a follow-up](#ask-a-follow-up) · [setup help](docs/guide.md)

## try it

You need a Chromebook with an authorized VT-2 shell, Python 3.11+ and ChromeOS notification support. Run this as your regular user. The installer checks compatibility first.

**1. Grab the repo** in VT-2. Already [downloaded the ZIP](https://github.com/nyahco/StudySnap/archive/refs/heads/main.zip)? Extract it and run `bash install.sh` inside the folder instead.

```bash
dir=$(mktemp -d) &&
curl -fL https://github.com/nyahco/StudySnap/archive/refs/heads/main.tar.gz -o "$dir/snap.tgz" &&
tar -xzf "$dir/snap.tgz" -C "$dir" &&
bash "$dir/StudySnap-main/install.sh"
```

**2. Try it offline.** In Screen Capture settings, save screenshots to **My files → StudyShots**. Then run this and take a new screenshot.

```bash
bash ~/snap --demo
```

see “Screenshot received”? you’re good. Tap **Stop session**.

**3. Go live.** Grab a [Gemini key](https://aistudio.google.com/apikey). Run this, paste it at the hidden prompt and type `START`.

```bash
bash ~/snap
```

> **Heads up** — Live mode sends every new matching screenshot, even full-screen shots, plus up to five previous turns to Gemini. **Answered screenshots are permanently deleted** after the notification posts. Only capture stuff you’re allowed to share. API charges may apply.

## ask a follow-up

question won’t fit? send the screenshots in order. or run `bash ~/chat` in a free VT-2 shell while StudySnap is running.

![Illustrated VT-2 chat. You ask how tilted Uranus is and StudySnap answers about 98 degrees.](assets/chat.gif)

`/exit` leaves chat. **Reset conversation** clears memory. **Stop session** ends uploads.

[Save your key, troubleshoot or see all commands →](docs/guide.md)
