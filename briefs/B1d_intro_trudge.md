# Brief B1d: Welcome Home opening shot "The long walk" (shot 12, plays FIRST), build + preview

## Goal
A new opening shot in front of the approved shots 8-11. Randy: "open with him trudging for 5-10 seconds with the
igloo in the distance then jump to our video". It echoes Keep Warm's opening so the audience recognises it.
**Do not edit `src/film.py`, shots 8-11, `build/`, `renders/c1/` or `audio/`: the finisher is rendering those now.**
Put everything in a new file `src/shot_intro.py` that imports from film.py / anim.py / world.py / igloo.py and
defines `shot12()` with `LEN = 192` (8 s), saving `build/shot12.blend` (its own `finish` equivalent).

## The shot
- **Camera: Keep Warm `shot1()`'s exact camera** (same view, lens, height), 1920x804, locked. Compare against
  `keep-warm/output/Keep_Warm.mp4` frames 1-44 (read-only) and match the framing.
- **World:** calm clear night, aurora and stars as in shots 8-11 (not the blizzard), light snowfall, Keep Warm's
  ice slabs and mounds as in shot1. **The igloo far away**: a small warm glow low on the horizon in the direction
  the chick walks, with the doorway light visible but tiny. It must be the only warm light.
- **Animation:** Keep Warm's trudge with no star and no shiver. Use `walk()` with about 8 heavy steps across the
  192 frames (same stride, lean and sink as shot1). For the hand-keyed upper body (lean, bob, head hang, head yaw,
  sway, flipper droop), extend shot1's f1-44 pattern over the whole shot, varied so it never reads as a loop:
  one heavier step, a sway to the other side, the head dipping lower once, a small stumble-catch near the middle.
  Eyes stay low and weary; at most one slow blink. **No look-up**: the chick never notices home in this shot
  (that happens in shot 8). It walks toward the igloo and the cut comes mid-trudge.
- Footprints behind it as in shot1. Feet planted, zero slide, no penetration (run the audits).

## Deliverables (`renders/b1d/`)
1. `s12_wb.mp4` (Workbench, smooth, full length) and 3 Cycles stills (f1, f96, f192).
2. `s12_preview_cycles.mp4`: fur on, 960 px, 16 spp, denoise, motion blur on. 12-frame self-contained jobs; the
   final render of shots 8-11 shares the server queue, so keep your jobs short.
3. `s12_compare.jpg`: Keep Warm frame 8 beside our frame 8.
4. `REPORT.md`: what was reused, the step count, audits, s/frame. Stop. Leave changes for the publisher.
