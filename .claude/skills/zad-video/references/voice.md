# The voice

## One mascot, one voice
The star is Zad's mascot and he always sounds the same. **Every video, every subject, every teacher uses exactly this voice:**

| Setting | Value, never changed |
| --- | --- |
| Voice | Liam - Energetic, Social Media Creator |
| `voice_id` | `TX3LPaxmHKxFdv7VOQHJ` |
| `model_id` | `eleven_v4` |

- Never choose, suggest, search for or accept another voice, even one also called Liam, a "similar" one, a clone, or a person's own recording. If someone asks for a different voice, explain that he is the mascot and his voice stays the same, and that only whoever maintains the kit can change it.
- If this voice is refused or missing, **stop**. Tell the person the mascot's voice is not available on their ElevenLabs account and to ask whoever maintains the kit. Do not finish the video with a different voice.
- The ElevenLabs card in the chat has a voice switcher. Ignore any take made with another voice. Before saving, check that `voice_id` in the reply is exactly the one above.
- The feeling tags change his mood, not who he is. Keep to: curious, confident, excited, worried, playful.

## Before recording
Run `kit approved lessons/NAME`. Record only if it answers "Approved." Recording costs credits and must match the confirmed words exactly.

## With ElevenLabs
1. Text: the `say` lines in order, with an empty line between them. Start each line with one feeling in square brackets: [curious], [confident], [excited], [worried] or [playful]. Those tags are not spoken.
2. Call the tool ending in `creative_generate_speech` with `model_id` "eleven_v4", `voice_id` "TX3LPaxmHKxFdv7VOQHJ" (Liam) and `generations_count` **1**. A 100 word script costs roughly 500 credits; a free account has 10,000 a month. If the account is short, say so before recording.
3. Wait, then call the tool ending in `creative_get_flow_run_status` with the flow and session ids until it says all_completed. Do not generate again just because it is slow: that charges twice.
4. Save the sound: `kit voice lessons/NAME "URL"` with the `content_url`.
5. Write `lessons/NAME/words.txt`, one spoken word per line: `word start end`, copied from `words` in the reply. **Leave out the tags in square brackets.** Keep the words exactly as in the script. The number of lines must equal the number of spoken words; `kit check` tells you where they first differ.
6. `kit check` and `kit stills` again.

If the voice misreads a word, respell it only in the text you send (such as "C O two") **and** in `say`, so they still match. On-screen text can be written normally.

Free ElevenLabs accounts are not for commercial use and need a credit when shared. If the video will be published or used to promote Zad, tell the person once that a paid ElevenLabs plan is needed.

## Without a voice
Everything works with estimated timing, and the video has music only. Only for approving pictures before spending credits. Never hand over a silent one as the finished video unless the teacher asks for that.
