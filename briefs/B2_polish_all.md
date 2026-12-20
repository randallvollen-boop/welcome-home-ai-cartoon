# Brief B2: Welcome Home, polish all four shots (8, 9, 10, 11)

Read `briefs/B1_blocking_s9_s10.md` (server rules, limits), `briefs/B1b_shot8_walk.md`, `briefs/B1c_shot11_door.md`,
`renders/b1/REPORT.md` and `DECISIONS.md`.

## Status
Randy (the director) watched the full 22 s blocking draft and approved it: "Looks great". Earlier he approved
each shot's blocking as is (far flipper for the pat, the igloo distance in shot 8). **Do not change the acting.**
Same poses, same key frames, same timing, same gaze, same lids, same blinks, same pat sizes, same hop and wave.
Shot 8 frames 1-44 stay Keep Warm's walk exactly.

## Your job: turn stepped blocking into finished motion, all four shots
1. Remove the stepped holds and spline between the approved keys with the toolkit's non-overshooting splines.
   Keep every key value; add breakdowns only where an arc needs one.
2. Arcs: heads, beak tip, the chick's patting and waving flipper tips, the seal's nose on the hops and the turn,
   all on clean arcs.
3. Spacing: shot 9 hops with a real push-off and landing (fast in the air, a settle on each landing); shot 10
   pats land with a small cushion and the long rest is a moving hold (breathing only); shot 11 the seal's turn
   eases in and out, the hop has a crisp take-off and a squash on landing, the wave decays. **Shot 11 door grab
   (the animator’s concern, a spacing fix, not new acting):** let the chick's weight shift back one or two frames
   before the door starts to move, so the first contact reads as a pull.
4. Overlap and follow-through: flipper tips lag 2-3 frames; the seal's spine wave travels front to back and the
   tail flippers settle last; fur, tuft and whiskers follow through; nothing settles on the same frame as
   anything else.
5. Keep: no penetration (all existing contact audits: flipper on fur, cheek on belly, flipper on door), planted
   feet with zero slide, locked cameras, blink counts as blocked.

## Checks inside your loop (fast)
The audits + 3 stills per change. At the end, motion-path and per-frame speed plots (heads, flipper tips, the
seal's nose) per shot, as PNGs.

## Deliverables (`renders/b2/`)
1. `s{8,9,10,11}_polish_wb.mp4`: Workbench, full length, shot cameras.
2. `s{8,9,10,11}_polish_cycles.mp4` and `full_polish_cycles.mp4` (all four joined in order): Cycles preview for
   the director, fur ON, igloo glow and aurora on, 960 px wide, ~16 samples, denoise on, 24 fps. Send renders in
   12-frame jobs so other server users get turns; every job self-contained.
3. `s{n}_arcs.png`, `s{n}_speed.png`.
4. `REPORT.md`: what you changed per shot, audit numbers, render seconds per frame, anything you could not do.
Stop after these. No final-quality render, no grade, no score. Leave changes for the publisher.
