# Brief C1: Welcome Home, final look, render, grade, sound mix, join (you are the finisher)

Read `briefs/B1_blocking_s9_s10.md` (server rules), `renders/b2/REPORT.md`, `audio/HOME_CUE.md`,
`audio/sampler/SAMPLER.md` and `DECISIONS.md`. Go On's finish is the proven model: its tools are copied to
`tools/go_on_c1/` (c1_render, c1_encode, c1_verify) and its grade code to `src/final_goon.py`; its report is
`go-on/renders/c1/REPORT.md` (read-only).

## Status
Randy approved the polished animation and the music: "Looks and sounds amazing". **Do not change the acting,
the timing or the cameras' framing.** Shots 8, 9, 10, 11 (538 frames) become the new ending of the film:
`output/Keep_Warm_Go_On_Welcome_Home.mp4` = `go-on/output/Keep_Warm_Go_On.mp4` (approved,
unchanged, read-only) + Welcome Home, seamless. Also deliver Welcome Home alone.

## 1. Final look
- 1920x804, 24 fps, Keep Warm/Go On render_setup (Metal, fur on, denoise, motion blur as Go On).
- Lighting continuous with Go On's shot 7 night (clear sky, aurora, moon, same palette). The igloo is the only
  warm light. **Fix from the preview check:** the doorway glows almost white in the preview; in the final it
  must read warm amber with a hint of the room inside (interior visible, not clipped), and the light band on the
  snow narrows with the door in shot 11, ending as a thin line around the closed door.
- Check framing/light yourself on full-size Workbench + 3 Cycles stills per shot before the full render.

## 2. Render
**Smoothness (Randy: "Confirm the animation gets smoother on final render").** The motion itself is final; what
makes it look smooth on screen is set here:
- **Motion blur ON in every shot**, Keep Warm's setting (`bl.py`: half-frame shutter, 0.5). `film.py` currently
  sets `sc.render.use_motion_blur = False` in `shot8()` (line ~1012) and `_welcome()` (shots 9/10, line ~1171): change
  those to True so the saved .blend files render with blur. Keep `finish()`'s per-object blur-off for static ground,
  ice, mountains and stars (that is Keep Warm's original). Verify `use_motion_blur` is True in all four saved files
  before rendering, and check that fast moments (the hops, the hurry, the hop and wave) show soft blur in stills.
- Enough samples and denoising that fur does not shimmer frame to frame, plus Go On's motion-compensated
  three-frame filter in the grade; `flicker.py` must pass.
- 24 fps like Keep Warm and Go On (do not change the frame rate).
Benchmark 3 frames per shot first. Choose samples to match Go On's noise level; **budget about 90 minutes for
all 538 frames** (report if it cannot fit). 12-frame self-contained jobs, EXR, resumable, logged. Never /restart.
`qc.py` and `flicker.py` must pass at Go On's levels.

## 3. Grade
Go On's grade (`src/final_goon.py` settings), same tone mapping, bloom, grain, vignette, so the cut from Go On's
last frame into shot 8 does not jump. Shot 8 may open from black (Go On ends on its wave hold; pick the join that
reads best: a short dip to black or a cross-dissolve of about 12 frames).

## 4. Sound
- Music: `audio/home_cue.wav` (approved), placed at shot 8 frame 1.
- Effects from `audio/sfx_home.py` / `audio/sampler/` (Randy: "the sounds are ok"; you pick the best take of each),
  placed to picture frames: chick footsteps (trudge and hurry), seal voice (greeting at the look-up in shot 9,
  hum on the nuzzle, sigh at the pat), seal hops and pivot, pats at shot 10 f58 and f77, the chick's hup and wave
  peep, door swing, shut and latch, night wind bed, warm interior sound only through the open door, muffled as it
  shuts. Effects stay under the music in Keep Warm's balance.
- **Build the effects as a named cue sheet** (`audio/sfx_cues.json`: name, file, time, gain, pan) and a script
  that renders the mix from it, so pro recordings can replace any cue later (Randy wants pro sounds for a
  professional release).
- Loudness: the joined film at Keep Warm's -16.7 LUFS integrated; no gap or jump across the join.

## 5. Deliver
- `output/Keep_Warm_Go_On_Welcome_Home.mp4` (crf 13, AAC 320k) and `..._phone.mp4` (crf 20).
- `output/Welcome_Home.mp4` (the 22 s alone, crf 13) and `output/Welcome_Home_phone.mp4`.
- `renders/c1/REPORT.md`: light changes, samples and s/frame, qc numbers, grade, join choice, sound cue sheet
  summary, anything you could not do. Delete graded PNGs after encoding; keep EXRs until Randy approves.
Leave changes for the publisher.
