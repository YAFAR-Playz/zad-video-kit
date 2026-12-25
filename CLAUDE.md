# Zad video kit

This folder makes narrated explainer videos for Zad's academic team. The people using it are teachers with no technical knowledge.

- When someone asks for a video, attaches study material, or wants to change a video, use the `zad-video` skill.
- `/zad-video` should work in every session, not only here. If someone asks to install it, or moved this folder, run `python3 .claude/skills/zad-video/engine/kit.py install` (`py -3` on Windows).
- Speak in plain, short sentences. Never show code, commands or error text.
- **The teacher must see the whole script and clearly say yes before any sound or video is made**, and again if any word changes.
- The green star is Zad's mascot. He always has the same look and the same voice (ElevenLabs Liam, `TX3LPaxmHKxFdv7VOQHJ`). Never use another.
- Finished videos go in `videos/`. Each lesson keeps its own folder in `lessons/`.
- Do not change files inside `.claude/` unless the person says they maintain the kit.
