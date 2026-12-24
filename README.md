# Zad video kit

Makes narrated explainer videos for Zad's lessons, presented by the green star. It works in the **Claude app** only.

## Install

1. Install the Claude app from [claude.com/download](https://claude.com/download) and sign in. You need a paid plan.
2. Open the **Code** tab, start a new session and choose any folder.
3. Paste this and send it:

```
Install the Zad video kit from https://github.com/YAFAR-Playz/zad-video-kit by following the "For Claude" part of its README, then help me connect ElevenLabs.
```

## Make a video

In the Code tab, start a new session and choose the folder **Zad Video Kit**. Type `/zad-video` and attach your material. You check the script first. No sound and no video is made until you say yes.

## Get the newest version

Claude tells you when there is a new version. You can also say **"update the Zad video kit"** at any time. Your lessons and videos are never touched.

Who owns the mascot and the logo: [NOTICE.md](NOTICE.md).

---

## For Claude

The person is a teacher with no technical knowledge. Use plain words, and do each step for them.

1. The kit goes in a folder called `Zad Video Kit` directly in the person's home folder. Do not put it in Desktop, Documents, iCloud Drive or OneDrive, because syncing makes it very slow.
2. If that folder already has a `VERSION` file, do not install over it. Run `python3 .claude/skills/zad-video/engine/kit.py update` from inside it (`py -3` on Windows) and go to step 5.
3. Otherwise, on a Mac:

   ```bash
   mkdir -p "$HOME/Zad Video Kit" && curl -fsSL https://github.com/YAFAR-Playz/zad-video-kit/archive/refs/heads/main.tar.gz | tar -xz --strip-components=1 -C "$HOME/Zad Video Kit"
   ```

   On Windows, in PowerShell:

   ```powershell
   $k = "$HOME\Zad Video Kit"; New-Item -ItemType Directory -Force $k | Out-Null; curl.exe -fsSL -o "$env:TEMP\zadkit.tar.gz" https://github.com/YAFAR-Playz/zad-video-kit/archive/refs/heads/main.tar.gz; tar.exe -xzf "$env:TEMP\zadkit.tar.gz" --strip-components=1 -C $k
   ```

4. From inside the folder, run `kit.py ready`. If it says "not installed", tell them it needs a few free tools, about 300 MB, and ask if that is OK. On yes, run `kit.py setup`. It needs Python 3.10 to 3.13. If there is none, ask them to install Python 3.13 from python.org (on Windows, tick "Add Python to PATH").
5. If the ElevenLabs tools are missing, tell them: Settings, Connectors, ElevenLabs, Connect, then sign in. Never ask for a password, key or code.
6. Finish by telling them: start a new session in the Code tab, choose the folder **Zad Video Kit** in the home folder, and type `/zad-video`. Offer to open that folder for them now.
