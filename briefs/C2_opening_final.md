# Brief C2: the opening "The long walk" (shot 12) final, music, and the full film with it

Randy approved the opening preview (`renders/b1d/s12_preview_cycles.mp4`): "Excellent. I liked it".
**Do not change its animation, camera or timing.** Read `briefs/C1_finish.md` (rules, look, grade, sound) and
`renders/c1/REPORT.md`. Another contributor is finishing C1 (shots 8-11) right now in this folder.

## Phase 1, start now
- Final render of `build/shot12.blend` (192 frames) exactly as C1 renders shots 8-11: same render_setup, samples
  chosen to match their noise, **motion blur on (0.5 shutter), verified in the saved file**, 12-frame
  self-contained jobs, EXR to `renders/c2/`, logged and resumable. Use `tools/srv.py`.
- **The Blender server takes ONE request at a time.** While C1's jobs run, the port refuses connects: that is
  busy, not down. srv.py waits with no cap. Never resubmit, never /restart, never cancel C1's jobs.
- Grade with C1's settings so shot 12 cuts into shot 8 without a jump. qc and flicker at C1's levels.

## Phase 2, only after C1 is done
Wait until `renders/c1/completion.md` is non-empty and `output/Welcome_Home.mp4` exists. Then:
- **Music:** in `audio/score.py --home`, add an 8 s opening (192 frames) before the current cue: the weary solo
  piano of shot 8's opening (Keep Warm's theme in its cold version), sparse, with a quiet wind bed, flowing without
  a seam into the existing cue at shot 8 frame 1. The rest of the cue stays note for note. Same loudness.
  Update `audio/HOME_CUE.md`.
- **Effects:** add cues for shot 12 to `audio/sfx_cues.json` (heavy trudging footsteps in snow on each foot plant,
  the stumble-catch, the wind bed) and re-render the mix.
- **Join:** Welcome Home = shot 12 + shots 8-11. How it follows Go On stays as C1 chose. Rebuild
  `output/Welcome_Home.mp4`, `output/Welcome_Home_phone.mp4`, `output/Keep_Warm_Go_On_Welcome_Home.mp4` and
  `..._phone.mp4` (keep C1's versions as `output/c1_without_opening/`). Joined film at -16.7 LUFS, no gap at joins.
- `renders/c2/REPORT.md`: samples, s/frame, qc, music and sound changes. Leave changes for the publisher.
