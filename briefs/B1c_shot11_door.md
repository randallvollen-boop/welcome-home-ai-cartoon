# Brief B1c: Welcome Home shot 11 "The door closes", key poses + blocking (you are the animator)

## Goal
The last shot of the film. Same characters, set and rules as `briefs/B1_blocking_s9_s10.md` (read it; its server
rules, checks and limits apply). Shots 8, 9 and 10 are approved by Randy: **do not change them**. Add `shot11()`
to `src/film.py`, `LEN[11] = 200`. Key poses + stepped blocking only, then stop.

## The performance (approved references)
- **The seal's way in: `reference/ref_door10.mp4`.** Randy: "seal goes in the right way". It TURNS its whole body
  to face the door and goes in head first, tail flippers last. Never slides as if pulled.
- **The chick's ending: `reference/ref_door_hop.mp4`** (approved), plus Randy's notes: on the threshold the chick
  looks up at the sky, smiles, gives **a small hop and a wave**, then goes in and **closes the door from inside**,
  its face visible in the narrowing gap, and the warm light on the snow narrows to a thin line, then out.

## Beats (frames are a guide; keep the order, holds and leads)
| Frames | Beat |
|---|---|
| 1-14 | Continue from shot 10's mood: the seal looks up at the chick, a happy lopsided squint, one blink. |
| 14-40 | The seal pivots to face the doorway: head and eyes lead, spine curves, fore-flippers step it round, tail follows. |
| 40-86 | Hump-hops in head first (spine wave, flipper plants); the body then the tail flippers disappear into the glow. A last flick of the tail. |
| 86-106 | The chick waddles to the threshold, unhurried, and stops. |
| 106-130 | Turns to face out and looks up at the sky (where the star went in Go On), eyes soft, a long beat; then a small lopsided smile. |
| 130-140 | The small hop: anticipation dip, up (stretch), land (squash), settle. |
| 136-154 | The wave, overlapping the hop's landing: near flipper up, two small decaying waves (Go On's wave in miniature). |
| 154-182 | Steps back inside, takes the door's edge with a flipper, pulls it closed toward itself. Face in the shrinking gap until the last frames. The warm light band on the snow narrows with the door angle. |
| 182-200 | Door shut (gentle settle), warm light through the cracks, empty snow with the seal's trail and the chick's footprints, a little snow falling. Hold. |

## Set notes
- Door: `igloo.py` hinge `'Door | right hinge'`, open at 166 deg about Z. Animate its rotation to closed. Contact:
  the chick's flipper on the door edge must not pass through the wood (extend the contact audit).
- The doorway light band on the snow must be driven by the door angle (a light or emissive card occluded by the
  door is fine), ending as a thin line around the closed door.
- Camera: locked, wide, facing the doorway at chick eye height, 1920x804. The seal's entry path and the chick's
  threshold both readable.

## Deliverables
`renders/b1/poses/s11_pose_{1..6}.png` (seal looks up, seal turned, seal half inside, chick looks up, wave, face
in the gap), `renders/b1/s11_blocking.mp4`, and a shot 11 section in `renders/b1/REPORT.md` (key table, audit
and contact numbers, least certain beat). Leave changes for the publisher. Stop after.
