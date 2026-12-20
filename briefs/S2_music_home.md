# Brief S2: Welcome Home music cue (you are the composer)

## Goal
A new music cue for Welcome Home, made in code like Keep Warm's score and Go On's goodbye cue (`audio/score.py`:
read `score()` and `goodbye()`; same sampled orchestra in `audio/samples`, same sampler, hall, EQ, stereo placement
and loudness, -16.7 LUFS integrated like the joined film). Add a `home()` cue run by `score.py --home`. Do not change
`score()` or `goodbye()`. Work only in `audio/` (another contributor is editing `src/` and `renders/`).

## The picture (timing is locked; polish does not move key frames)
Read `renders/b1/REPORT.md` (key tables) and `DECISIONS.md`. Shots in order: 8 (110 f), 9 (96 f), 10 (132 f),
11 (200 f) at 24 fps = 538 f, 22.4 s. The film follows Go On, which ends in D major on a falling F#-E-D reply.
- Shot 8: tired trudge (f1-44): sparse, low, piano alone, a little weary. Sees home (f44-56): a held breath, a
  warm string chord blooms. Brightens and hurries (f56-110): a lighter, quickening figure.
- Shot 9: the seal bursts out and hops (f15-60): playful, bouncy pizzicato or harp in time with the hops; arrival
  and the held look (f72-96): it settles, a soft suspension.
- Shot 10: nuzzle and fond look; the pat (f52-64) is the emotional peak: the main melody, tender (piano + strings),
  resolving on the closed-eye smile; the long rest breathes.
- Shot 11: the seal's turn and entry (light, playful, smaller); the chick looks up at the sky (quote Go On's
  goodbye reply F#-E-D softly, glockenspiel, it remembers the star); the hop and wave (a bright glockenspiel
  sparkle); the door closes: the strings narrow with the light and resolve on a soft D major chord under the
  closed door, then let it ring out over the last snow.
Leave space for the effects (seal voice, pats, door): no busy music over them. Mickey-mousing only on the hops
and the hop/wave, nowhere else.

## Deliverables
- `audio/score.py` with `home()`; `audio/home_cue.wav` (48 kHz stereo, exactly 538 frames long at 24 fps) and
  `audio/home_cue.mp3`.
- `audio/HOME_CUE.md`: the cue sheet (time, shot/frame, what the music does) and loudness numbers.
Leave changes for the publisher. Stop after.

## Consistency with Keep Warm (Randy: "We want it to be consistent with Keep Warm") - this section rules
Study `score()` first; Welcome Home is its third movement, not a new score.
- **The theme is A-D-E-F#** (Keep Warm's motif, minor in the cold, major in the D-major bloom; Go On's piano
  A4-D5-E5-F#5 and its falling reply F#5-E5-D5). Build the cue from it: weary and fragmentary on the trudge
  (piano, low, maybe in D minor or modal), the full theme in D major at the pat/closed-eye smile (violins with
  flute an octave up and the horn countermelody, exactly as in Keep Warm's bloom), Go On's falling reply on
  glockenspiel when the chick looks up at the sky.
- **Same instruments and gestures:** VSCO samples via the existing `ens`, `chord`, `hp` (harp), `gl` (glockenspiel),
  `pn` (piano), flute/oboe notes, horn, timpani/cymbal swell; harp arpeggios up through each warm chord; glockenspiel
  sparkles for magic; flute/oboe flourish for joy (the hop and wave); harp notes in time with footsteps (Keep Warm
  shot 2 did this for the steps; do it for the hurry and the seal's hops); tiny harp tickles for the wiggle.
- **Same harmony world:** D minor to D major; Keep Warm's warm progressions (Bbmaj7, Gm9, D - F#m7 - G - Gm6 -
  D(add9)). End on D(add9) like Keep Warm, held under the closed door.
- Same buses, PAN, hall, EQ, humanised timing and loudness. It must sound like the same orchestra in the same room.
