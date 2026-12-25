# Zad video kit

Makes narrated explainer videos for Zad's lessons, presented by the green star. It works in the **Claude app** only.

## Install

1. Install the Claude app from [claude.com/download](https://claude.com/download) and sign in. You need a paid plan.
2. Open the **Code** tab and start a new session. Any folder is fine.
3. Paste this and send it:

```
Install the Zad video kit from https://github.com/YAFAR-Playz/zad-video-kit by following the "For Claude" part of its README, then help me connect ElevenLabs.
```

## Make a video

In **any** session in the Code tab, type `/zad-video` and attach your material. You do not need to open a special folder. You check the script first. No sound and no video is made until you say yes. Finished videos are in the folder **Zad Video Kit**, inside **videos**. It is in your home folder (on a Mac, press Cmd + Shift + H to jump there).

## Get the newest version

Claude tells you when there is a new version. You can also say **"update the Zad video kit"** at any time. Your lessons and videos are never touched.

Who owns the mascot and the logo: [NOTICE.md](NOTICE.md).

---

## For Claude

The person is a teacher with no technical knowledge. Use plain words, and do each step for them.

1. The kit goes in a folder called `Zad Video Kit` directly in the person's home folder. Do not put it in Desktop, Documents, iCloud Drive or OneDrive, because syncing makes it very slow.
2. If that folder already has a `VERSION` file, do not install over it. Run `python3 .claude/skills/zad-video/engine/kit.py update` from inside it (`py -3` instead of `python3` on Windows) and go to step 4.
3. Otherwise, on a Mac:

   ```bash
   mkdir -p "$HOME/Zad Video Kit" && curl -fsSL https://github.com/YAFAR-Playz/zad-video-kit/archive/refs/heads/main.tar.gz | tar -xz --strip-components=1 -C "$HOME/Zad Video Kit"
   ```

   On Windows, in PowerShell:

   ```powershell
   $k = "$HOME\Zad Video Kit"; New-Item -ItemType Directory -Force $k | Out-Null; curl.exe -fsSL -o "$env:TEMP\zadkit.tar.gz" https://github.com/YAFAR-Playz/zad-video-kit/archive/refs/heads/main.tar.gz; tar.exe -xzf "$env:TEMP\zadkit.tar.gz" --strip-components=1 -C $k
   ```

4. From inside the folder, run `python3 .claude/skills/zad-video/engine/kit.py install` (`py -3` instead of `python3` on Windows). This adds a small link in Claude's personal skills folder, so `/zad-video` works in every session. The kit, the lessons and the videos stay in `Zad Video Kit`. If it says there is already a different zad-video skill, tell the person and ask before touching it. Then run the same command with `ready`. If it says "not installed", tell them it needs a few free tools, about 300 MB, and ask if that is OK. On yes, run the same command with `setup` instead of `ready`. It can take several minutes. It needs Python 3.10 to 3.13. If there is none, ask them to install Python 3.13 from python.org (on Windows, tick "Add Python to PATH").
5. Look for the ElevenLabs tools (names ending in `creative_generate_speech`). If they are there, say it is already connected. If not, tell them: open Settings in the Claude app, then Connectors, choose ElevenLabs, press Connect and sign in or make a free account. If it is not listed, whoever manages their Claude team has to allow it. Never ask for a password, key or code.
6. Finish by telling them: from now on, type `/zad-video` in any session in the Code tab, whichever folder is open, and attach the material. If it does not appear, start a new session. Finished videos are in **Zad Video Kit**, inside **videos**. Offer to open that folder for them now.

To remove the link: the same command with `uninstall`. Lessons and videos stay.
