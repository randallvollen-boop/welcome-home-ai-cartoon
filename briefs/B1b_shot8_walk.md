# Brief B1b: Welcome Home shot 8 "Going home", reuse + blocking (you are the animator)

## Goal
Shot 8 opens the film. It **reuses Keep Warm `shot1()`'s animation** (in `src/film.py`; do not edit shot1 itself)
and changes the world and the second half. Deliver key poses + stepped blocking, then stop. Read `DECISIONS.md`.

## What to reuse, exactly
- Copy `shot1()` into a new `shot8()` and keep its first ~44 frames of chick animation unchanged: the `walk()` call
  (three heavy steps), the lean, bob, squash, sit, twist, head and flipper channels up to f44.
- **Remove:** the falling star, its trail, burst, flash, glow light and everything else star-driven; the blizzard
  gust, heavy snowfall and the cold `shiver` term (the chick is tired, not freezing). Keep a light, calm snowfall.
- **New world:** calm clear night, aurora (as in the A1 stills), the igloo from `src/igloo.py` glowing ahead in frame
  from the first frame, in the direction the chick walks (warm doorway, door open). Footprints behind it as in shot1.

## The second half (from the approved `reference/ref_walk.mp4`)
- f44-56: where Keep Warm's chick looked up at the star, ours lifts its head and **sees the igloo glow**: eyes lead,
  then head; a beat of stillness.
- f56-64: the face brightens: lids open wide, brows up, cheeks lift (lopsided, never mirrored). A small
  anticipation dip.
- f64-~110: it hurries toward the igloo, quicker, bouncier waddle (use `walk()` with shorter, faster steps), flippers
  lifted a little out to the sides, smiling. It exits frame or reaches the door area; shot 9 picks up at the door.
- `LEN[8]` about 110. Blinks: at most one, on the "sees home" change.

## Camera
Same side-on wide idea as shot1 but **not identical**: a slightly different height or lens, so it reads as an echo,
not reused footage. 1920x804. Locked.

## Run, check, deliver (same rules as briefs/B1_blocking_s9_s10.md)
Shared server rules, self-contained jobs, never /restart or /reset, Workbench only, audit (foot slide, penetration)
+ 3 stills per loop.
Deliver `renders/b1/poses/s8_pose_{1..4}.png` (trudge, sees home, brightens, hurry), `renders/b1/s8_blocking.mp4`,
and a shot 8 section appended to `renders/b1/REPORT.md`. Leave changes for the publisher. Stop after.
