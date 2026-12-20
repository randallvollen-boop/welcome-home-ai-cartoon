# Welcome Home · Music cue

The first sample lands on shot 12, frame 1. Shot 8 begins exactly 384,000 samples later. Times below are elapsed seconds at 24 fps. Frames restart at 1 on each cut.

| Start (s) | Shot | Frames | Picture and score |
|---:|---:|---:|---|
| 0.000 | 12 | 1–97 | A quiet wind under the long walk. The upright stretches the cold theme across four steps, A2 at f12, D3 at f37, E3 at f65 and F3 at f82. |
| 4.042 | 12 | 98–192 | The piano leaves the catch to the snow. E3 at f125 and D3 at f157 answer as the chick recovers. The D rings into the next A through the same hall. |
| 8.000 | 8 | 1–43 | The tired walk. Low upright piano alone picks out A2–D3, then E3–F3, the cold version of Keep Warm’s theme. A pause lets the last note hang. |
| 9.792 | 8 | 44–67 | The chick sees home. Strings open into B♭maj7. A rising harp and a single high glockenspiel A pick up the glow. |
| 10.792 | 8 | 68–110 | Harp takes the quick steps every four frames through f108. Gm9 moves to A7sus4 as the flute lifts A–D–E and leaves the phrase open. |
| 12.583 | 9 | 1–14 | The nose appears. The flute and harp die away, leaving room for the pup. |
| 13.167 | 9 | 15–62 | Each bound gets a low harp pickup and a high answering pluck. The catches at f25, 36, 47 and 59 sing A4–D5–E5–D5 over D and G6. |
| 15.167 | 9 | 63–96 | The harp stops. A violin holds D over A7, easing down to C♯ at f88 as their eyes meet. |
| 16.583 | 10 | 1–30 | The nuzzle slips into Bm7. Two piano notes and a soft suspended cymbal crescendo lead through A7 into an ascending harp roll. |
| 17.833 | 10 | 31–60 | Low timpani and strings open D major. Piano and violins play A4–D5–E5 at f31, 41 and 50. The flute doubles an octave above. The horn rises F♯3–A3–B3. The first pat at f58 falls within the held E. |
| 19.083 | 10 | 61–85 | The closed-eye smile completes **A–D–E–F♯**. F♯5 settles over D major with D4 in the horn. The phrase softens through the second pat at f77 without a new attack. |
| 20.125 | 10 | 86–132 | A slower harp roll opens D(add9). Strings and the hall carry the breathing hold. |
| 22.083 | 11 | 1–41 | Bm7 returns quietly. Four small rising harp notes accompany the pup’s wiggle into the turn. |
| 23.792 | 11 | 42–85 | A smaller harp answer catches the three entry hops at f50, 61 and 72. A last E trails away inside. |
| 25.625 | 11 | 86–107 | Two spaced piano notes lead the chick to the sill. |
| 26.542 | 11 | 108–131 | Soft D major under the sky. Glockenspiel remembers Go On’s **F♯5–E5–D5** at f109, 119 and 130, keeping the original spacing. |
| 27.542 | 11 | 132–161 | Hop and wave. Flute and oboe run up F♯–G–A–B in octaves. Glockenspiel sparkles above rising harp rolls as F♯m7 gives way to Gmaj7. |
| 28.792 | 11 | 162–179 | The light narrows. G turns to Gm6, the upper strings step from B to B♭, and the harp rolls shorten. |
| 29.542 | 11 | 180–200 | The upper line settles on A over **D(add9)**. The last harp note precedes the latch. Strings hold under the closed door, then release into the hall over the snow. |

## Delivery and levels

Both files decode to **1,460,000 stereo sample frames at 48 kHz**, exactly 730 picture frames (30.416667 s). FFmpeg’s EBU R128 meter measured each complete file with true-peak detection enabled.

| File | Format | Integrated | Loudness range | True peak |
|---|---|---:|---:|---:|
| `home_cue.wav` | 24-bit PCM | −16.7 LUFS | 11.9 LU | −2.3 dBTP |
| `home_cue.mp3` | 320 kb/s CBR | −16.7 LUFS | 11.9 LU | −2.3 dBTP |

Run `.venv/bin/python audio/home_score.py --home` from the project root with FFmpeg and LAME on the path. The original shot 8–11 parts run with the same sampler seed, timing, orchestration and dynamics. The opening uses its own timing seed. All five shots share Keep Warm’s VSCO samples, stereo placement, bus gains, sends, 2.3-second hall, EQ and compressor.

The audition includes the two opening wind cues marked `bed` in [sfx_cues.json](sfx_cues.json). The score renderer also writes the music-only stem to `build/c2/music.wav`. Run `.venv/bin/python audio/home_mix.py` to combine that stem with the cue sheet so each effect plays once. The first wind starts eight frames before the dissolve in the joined film. The snow contacts land at 5, 29, 54, 80, 98, 122, 150 and 175, with a short scuff at 96.
