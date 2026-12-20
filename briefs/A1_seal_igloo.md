# Brief A1: build the seal pup and the igloo (Welcome Home, Line A)

You are the modeller/rigger. This project is a copy of the Go On toolkit (`src/`: geo, chick, world, anim,
film...). Read `DECISIONS.md` first. Work only in this folder. Leave changes for the publisher.

## The film (for context)
The penguin chick from Keep Warm walks home through the snow to a glowing igloo. A white harp seal pup
slides out of the doorway, wriggles over, nuzzles in, and the chick pats its head with a flipper; the seal
closes its eyes, happy. Same night world, aurora and look as Keep Warm. Format 1920x804.

## Deliverable 1: `src/seal.py`, the seal pup (same pattern and API as `src/chick.py`)
Design: a **white harp seal pup** (lanugo coat), made to be as cute as the chick and to read in the same
world. The appeal comes from:
- **Shape:** a soft plump teardrop, wider at the chest, tapering to the rear flippers. No neck pinch; the head
  flows out of the body. Head big for the body (pup proportions).
- **Eyes:** large, very dark, wet and glossy (eye/cornea system like the chick: recessed iris, separate
  cornea, strong catch-light), set forward and slightly low on the head. These carry the acting.
- **Muzzle:** small black nose, puffy whisker pads with clear whiskers (thin strands, 10-14 per side), small
  mouth line under the pads. Short fur on the face; long, fluffy, slightly clumped fur on the body.
- **Fur:** cream-white with a faint warm-yellow tint near the belly and flippers (real pups), long and soft,
  longer and fluffier than the chick's. Reuse `fur_gn` / `add_fur` / `fur_mat` from chick.py. Keep the
  strand count reasonable for render time (target at or below the chick's ~108k).
- **Flippers:** short fore-flippers with tiny dark claw tips; rear flippers held together like a tail.
- **Scale:** the chick stands about 2.0 units tall. Seal body length about 2.6 units nose to tail; head
  height about 0.9 lying flat and about 1.3 with the head raised, so the chick's flipper can reach its head.

Build it like `chick.py`: SDF sculpt -> `sdf_mesh` quad mesh -> carve eye sockets -> colour attribute ->
shape keys -> fur -> `rig()`.

**Rig** (must support the shots): root; a spine chain of 5-6 bones for the galumph wave (body hump travels
front to back) and a side-to-side wriggle; neck; head; jaw; eyes with sockets and upper/lower lids like the
chick; fore-flippers L/R (2 bones each); rear flippers (2 bones). Weights smooth; check deformation at
extreme poses.

**Face shape keys, left and right separately from day one** (Go On lesson): `blink_L/R`, `happy_L/R`
(contented eyes closed in an upward curve), `browUp_L/R`, `browSad_L/R`, `squint_L/R`, `cheek_L/R` (whisker
pads puff up as it smiles), `smile` and `nose` (a little sniff wiggle), `mouthOpen`. Add a seal control class
in `src/anim.py` modelled on `ChickCtl` (channels, bake), with a shared value plus per-side offsets.

## Deliverable 2: `src/igloo.py`, the igloo set
- Dome of cut snow blocks in rising rings with visible seams, soft wind-rounded edges, snow drifted against
  the base, and a little snow on the ledges. Reuse `world.snow_mat`.
- An entry tunnel facing the camera side, big enough for the seal to slide out of and for the chick.
- **Warm amber light inside** spilling out of the doorway onto the snow and glowing through the block seams
  (thin emission or light through translucent seams), the only warm light in a cold blue night. That warmth
  is the point of the film: home.
- A function `build_igloo(coll, loc, rot)` that drops into `film.py`'s `base()` world.

## Deliverable 3: review stills (Randy judges these; make them beautiful)
Render on the server, Cycles, full fur, 1920x804, 32 spp, in the Keep Warm night light (cool key,
aurora rim, snow bounce):
1. `renders/a1/seal_turn_{front,34,side,back}.png`: the seal on snow, neutral, a 4-view turnaround.
2. `renders/a1/seal_face_{neutral,happy,curious,blinkL}.png`: face close-ups. `curious` = head tilt plus one
   brow up; `blinkL` = **left eye closed only**, which proves the left/right keys work.
3. `renders/a1/igloo_wide.png`: the igloo at night, warm doorway glow, with the chick standing nearby for
   scale (build/chick.blend or chick.build()).
4. `renders/a1/together.png`: the chick and the seal face to face by the igloo door, the seal's head raised,
   for the scale check.
Also `renders/a1/REPORT.md`: what you built, strand counts, render seconds per still, anything you could
not do.

## Server rules (shared server, another render is running in the same queue)
- Client `tools/srv.py` (health, upload, exec; async plus polling). Server project root
  `$BLENDER_PROJECT/`. Upload `src/*.py` there first.
- **Every job must be self-contained**: it resets or builds its own scene from scratch, builds, renders and
  saves (`build/seal.blend`, `build/igloo_test.blend`) in one exec job. Never rely on scene state between jobs.
  Go On's final render shares the queue and opens its own file each job, so this is safe.
- Never call `/restart` or `/reset` endpoints. A port that does not answer means Blender is busy; wait and retry.
- Fast checks inside your loop: Workbench or 960-px 16-spp stills. Full 1920x804 32-spp only for the final stills.

## Stop when
All stills and REPORT.md exist. Do not animate anything.
