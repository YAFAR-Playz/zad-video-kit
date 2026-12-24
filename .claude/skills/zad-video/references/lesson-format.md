# lesson.json

```json
{"title": "...", "subject": "Chemistry", "course": "Cambridge IGCSE 0620, 2.4", "star_starts": "centre", "lead_in": 0.6,
 "lines": [ {"say": "One spoken line.", "do": [ {"when": "spoken", "star": "point"} ]} ]}
```
Line options: `pause` (silence after it, default 0.35), `wait` (extra silence before it). Film options: `hold` (time the last picture stays before the Zad ending, default 1.3).

## When
Every action has `when`: a **word in that line** (`"electron"`, second time `"electron#2"`, shifted `"electron+0.3"`), `"start"`, `"end"`, or seconds from the line's first word (`0`, `-0.25`). Prefer words. **Capitals do not matter**, so `"water"` also matches "Water": if a word is spoken twice in a line, always write `#1` or `#2`. Several things can be in one action if they happen together.

## The star
`{"when": "...", "star": GESTURE, "mood": MOOD, "look": LOOK, "jump": true}`
- Gestures: rest, open, wide, point, point_up, point_down, show, finger, thumbs, cheer, shock, wave
- Moods: happy, excited, curious, serious, worried, sad, surprised, proud
- Look (optional): viewer, content, up, down. After pointing he looks back by himself.

## Titles
`{"when": "...", "title": "Only *one shape* fits", "until": "end+0.6"}` Words appear as they are spoken, so **start a title on or before its first spoken word**. Orange between stars. One at a time; a new title replaces the old one. `"stay": true` keeps it until the next.

## Moving to a new place
`{"when": -0.25, "through": "star", "into": "na", "place": "left", "world": "hot", "keep": ["graph"]}`
The camera dives into the star's green (or into an object: `"through": "cell"`) and comes out of `into` (an object shown at the same `when`, with `"enter": "cut"`) or the star. Everything on screen is cleared except `keep`. `place`: left, right, centre, off. This is the **only** way the star changes place.

## World and camera
`{"when": "...", "world": "hot"}`: calm, hot, cold, sunny, violet, pink, sand.
`{"when": "...", "camera": {"on": "cell.nucleus", "zoom": 2}, "take": 0.7}` then later `{"when": "...", "camera": "wide"}`. `on` is an object, a part of a drawing, or [x, y]. Zoom 1.3 to 3. In a close-up the star usually leaves the frame, which is fine for 1.5 to 3 seconds.

## Objects
Show: `{"when": "...", "show": "ID", "kind": KIND, "at": [x, y], ...}`. Change: `{"when": "...", "move": "ID", ...}`. Remove: `{"when": "...", "hide": "ID"}` or a list, or `"all"`, with optional `"exit": "fade"` or `"cut"`.
- `enter`: pop (default), fade, fall (drops in and lands), draw (lines, graphs), cut (already there).
- `move` changes any property: `at`, `by` [dx, dy], `size`, `rot` (degrees), `alpha`, `color`, `text`, `shape` (morphs), and those below. `take` seconds (default 0.55), `ease`: smooth, pop, fall, out, linear. `arc`: 150 makes it fly in an arc. `move` accepts a list of IDs.
- `sound`: pop, thunk, whoosh, ding, wrong, boing, bend, strike, click, or leave it out for the automatic one.

| kind | what it is | main settings |
| --- | --- | --- |
| clay (default) | a soft clay piece | `shape`, `color`, `size` (height in pixels; for the wide shapes pill, leaf, bean and minus it is the width), `aspect` (width stretch), `text`, `rot`, `bend` 0 to 1 (warps it, for denaturing or damage), `squash`, `half`: left or right, `pocket`: {"shape":"star","y":-0.5,"size":0.5}, `inside`: {"shape":"circle","color":"purple","size":0.35} |
| model | a ready science drawing | `model` name, `size` (default 620), its own settings, `focus`: ["nucleus"] dims the rest, `without`: ["plasmid"], `only`: [...] . See drawings.md |
| orbit | a shell with dots | `around`: ID or `at`, `size`, `slots` 8, `dots` 7 or [0,1,2], `dot_color`, `rot` |
| text | words on the stage | `text` with *key* words, `text_size` 76, `strike` 0 to 1 crosses it out |
| frac | a fraction | `top`, `bottom`, `text_size` |
| label | small name with a pointer | `text`, `to`: ID, "ID.part" or [x, y], `at`: where the words start, on the side nearest the pointer. Right of the thing: `at` is the left end of the words, so leave room to the right (about 24 pixels a letter) |
| arrow | points from one thing to another | `from`, `to` (ID or [x, y]), `curve` 80 bends it, `width`, `color`, use `"enter": "draw"` |
| path | any line | `points` or `circle`: [x, y, r], `smooth`, `closed`, `fill`, `width`, `color`, `head`, `"enter": "draw"` |
| particles | many moving bits | `shape`, `color`, `size` 50, `count` up to 40, `box`: [left, top, right, bottom], `speed` 1, `gather` 0 to 1 (1 = packed solid), `jitter` 0 to 8 |
| graph | axes and a curve | `at` = bottom left corner, `w`, `h`, `x_label`, `y_label`, `curve_points`: [[0,0],[0.5,0.8],[1,1]], `amount` 0 to 1 draws it, `marker`: "star", `marks`: [{"x":0.5,"text":"Optimum","under":"37 °C"}], shown when `mark` moves to 1, 2, ... |
| meter | thermometer or gauge | `at`, `value`, `min`, `max`, `unit`, `name`, `decimals` |

Colours: green, orange, red, yellow, purple, blue, teal, pink, cream, white, grey, brown, black, or [r, g, b].
Shapes: arrow, bean, blob, bolt, cell, circle, cloud, cross, diamond, drop, flame, gear, heart, hexagon, leaf, minus, pentagon, pill, plus, ring, spiky, square, star, tick, triangle, tube, or a list of [x, y] points between -1 and 1.

A second graph curve: show another graph with the same `at`, `w`, `h` and no labels.

## The exam line
```json
{"say": "So in the exam, never say they share electrons. They transfer them.", "do": [
 {"when": -0.2, "through": "star", "place": "left"},
 {"when": "exam", "star": "finger", "mood": "serious"},
 {"when": "never", "show": "x1", "kind": "text", "text": "They share electrons", "at": [1310, 480], "text_size": 82, "enter": "fade"},
 {"when": "electrons", "move": "x1", "strike": 1, "take": 0.3, "star": "open", "mood": "worried"},
 {"when": "They#2", "show": "x2", "kind": "text", "text": "They *transfer* electrons", "at": [1310, 640], "text_size": 82, "enter": "fade"},
 {"when": "transfer", "star": "thumbs", "mood": "proud", "sound": "ding"}]}
```
The last line should end with the star on the left.
