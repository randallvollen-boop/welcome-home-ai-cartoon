# Brief B1: Welcome Home shots 9 + 10, key poses + blocking (you are the animator)

## Goal
Two new shots with the Keep Warm chick (`src/chick.py`) and the approved seal pup (`src/seal.py`, `SealCtl` in
`src/anim.py`) at the approved igloo (`src/igloo.py`, `build_igloo`). Take both through **key poses and stepped
blocking** only. Stop there and report. Polish, final light and render are later briefs. The bar is
feature-film acting: every beat one readable thought. Read `DECISIONS.md` first. Shots 1-7 belong to Keep Warm
and Go On: do not touch them. Numbering: shot 8 = walk home (later), **9 = the seal comes out**, **10 = the
welcome**, 11 = the door closes (later).

## The performance
The chick has just hurried home to the igloo. **Shot 9 (medium, ~4 s):** the seal pup bursts out of the glowing
doorway, sees the chick, and hump-hops across the snow to it, all joy, then settles in front of it and looks up.
**Shot 10 (close two-shot, ~5 s):** the seal nuzzles its cheek into the chick's tummy; the chick looks down, fond;
the chick lifts a flipper and pats the seal's head twice; the seal melts, eyes closed in a happy curve, whisker
pads puffed. Hold. This closed-eye smile is the moment the film is for.

## Timing: approved by Randy (`reference/TIMING.md`, `reference/ref_v1.mp4`, `reference/grid.jpg`)
Reference f0-44 is shot 9 (slide over, arrive, look up); f44-124 is shot 10 (nuzzle, fond look, lift, pat 1,
pat 2, rest). Re-time to fit the shot lengths below but keep the order, the holds and what leads.
- Shot 9, `LEN[9] = 96`: f1-14 seal appears in the doorway, head first, eyes find the chick (anticipation: a little
  crouch back before it goes); f15-60 three or four hump-hops toward the chick (spine wave front to back, fore
  flippers plant, fur and whiskers drag); f60-72 arrives with overshoot and settle; f72-96 looks up at the chick,
  a held look between them (at least 16 frames), the chick's head tips down, eyes soften.
- Shot 10, `LEN[10] = 132`: f1-24 nuzzle in (seal's head pushes up and in, eyes half-lid on contact, the chick
  leans back a touch to receive it); f24-44 fond look (chick: slow blink, small smile); f44-52 flipper lifts
  (shoulder, then flipper, tip drags); **the seal's eyes close at the lift, before the touch**; f52-64 pat 1 lands
  (seal's head dips, whisker pads puff, closed-eye smile); f64-82 pat 2, smaller; f82-132 rest: flipper stays on
  the head, both breathing. Long hold; the film fades later.
- **Sharpen, don't copy:** the H3 chick barely moves its body. Ours leans into the pat and settles after it.
- Successive breaking of joints at every change: eyes, head, body, flipper, flipper tip.

## Decisions already made (do not reopen)
- **The seal moves like a seal.** It never slides as if pulled: every move comes from the spine (hump-hop,
  fore-flipper plants). Randy: "Seal needs to TURN and go inside, not get vacuumed in." Same spirit here.
- Lopsided faces on both characters (per-side offsets in `ChickCtl` and `SealCtl`); never fully mirrored.
- No beak mouth-corner shapes on the chick. Emotion comes from eyes, lids, brows, cheeks, head and body.
- Blinks: at most two per character per shot, each on a thought change.
- Use existing controls. Do not build new rig controls; if a beat cannot read, say so in REPORT.md.

## Contact (the hard part of shot 10)
The chick's flipper must rest **on** the seal's head fur, never through it, and the seal's cheek must press the
chick's tummy without passing through. Extend `audit.py` (or add `audit_contact.py`) to report per frame the
closest distance between the chick's flipper tip/underside and the seal's head skin, and between the seal's cheek
and the chick's body skin. Target: contact frames sit 0.00-0.03 units above skin (fur thickness), no negative.

## Camera, set and light
Format 1920x804 (Keep Warm). Locked cameras, no moves. Shot 9: medium-wide, eye level to the chick, igloo
doorway behind and to one side so the seal's path to the chick reads left to right or right to left (pick one and
keep it for shot 10). Shot 10: close two-shot, ~65 mm, both faces and the patting flipper readable. Keep Warm
night world via `base()`, aurora, igloo with its warm doorway light (it is the only warm light). Simple, readable
light in B1, not final.

## Where the code goes
`shot9()` and `shot10()` in `src/film.py`, following `shot7()`'s structure (base, ck.set with K((frame, value)),
plant_feet, breathing, follow_through, bake_all, aim_eyes, camera, lights). Add the seal and igloo to the scene the
way `src/a1_review.py` does. `finish()` saves `build/shot9.blend` / `build/shot10.blend`.

## How to run (shared Blender server: read and obey)
- Client `/usr/bin/python3 -I tools/srv.py` (health, upload, exec). Async only; never resend a POST. A silent port
  means busy, not broken. **Never call /restart or /reset.** Server root
  `$BLENDER_PROJECT/`. Upload changed `src/*.py` first.
- Every job self-contained (builds or opens its own scene). Another project's render may share the queue.
- Previews: **Workbench only** in B1. Fast checks every loop: audit (feet, penetration, contact) and 3 stills at
  the frames you changed. No full-video review per loop.

## Deliverables
1. `renders/b1/poses/s9_pose_{1..4}.png` (doorway, mid-hop, arrive, look up) and `s10_pose_{1..5}.png`
   (nuzzle, fond look, lift, pat 1, rest). Workbench, 960 px wide, shot cameras.
2. `renders/b1/s9_blocking.mp4`, `renders/b1/s10_blocking.mp4`: stepped blocking, Workbench, full length.
3. `renders/b1/REPORT.md`: what you built, key-frame tables (frame, pose intent) per shot, audit and contact
   numbers, anything you could not do, and the one beat you are least sure reads.
Stop after these. Leave changes for the publisher.

## Limits
Work only in this folder. If the server is unreachable for more than 20 minutes, stop and report.
