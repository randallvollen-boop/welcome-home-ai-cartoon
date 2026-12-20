# Brief S1: Welcome Home sound-effects sampler (you are the sound designer)

## Goal
All sound for Welcome Home is new and made in code, like Keep Warm (`audio/score.py`: `noise`, `bp`, `lp`, `tone`,
`peep`, `crunch`, `rustle`, `whoosh`, `place`, `hall`). H3 audio is never used. This brief makes a **sampler** for
Randy to hear before anything is mixed to picture. Do not touch `src/` (the animator is working there) and do not
change Keep Warm's existing cues in `score.py`; put new code in `audio/sfx_home.py` (import helpers from score.py).

## Sounds to make (2-3 variants each, natural and cute, matching Keep Warm's warm, soft palette)
1. **Seal pup voice**: a happy greeting chirp/coo as it sees the chick; a soft contented hum/purr during the
   nuzzle; a blissful little sigh at the pat. Real harp seal pups make soft, nasal "maa" bleats; keep it tiny,
   sweet and clearly not a bird (the chick's `peep` is the bird). This is the riskiest sound: make it good.
2. **Seal body on snow**: a hump-hop series (soft fur thump, snow compress, slight slide), 4 hops; a pivot/turn shuffle.
3. **Pats**: two soft flipper pats on thick fur (the second smaller).
4. **Wooden door**: a small creak as it swings, a soft wooden thud as it shuts, a tiny latch tick; muffled by snow.
5. **Chick**: a happy little "hup" for the hop, a bright peep for the wave (use `peep`), quick light footsteps
   hurrying on snow (use `crunch`).
6. **Ambience**: calm night wind bed (gentler than Keep Warm's blizzard), and a faint warm interior hum/crackle
   heard only through the open door, which cuts to a muffle when it shuts.

## Deliverables
- `audio/sfx_home.py` (reproducible, seeded).
- `audio/sampler/*.wav` (48 kHz stereo, one per sound/variant) and `audio/sampler/welcome_home_sfx_sampler.mp3`:
  all sounds in the order above, about 0.8 s silence between, with a short spoken-free order list.
- `audio/sampler/SAMPLER.md`: the timestamp of every sound in the mp3, what it is, and how it was made.
Use the project's Python (`.venv` if present, otherwise create it from requirements.txt). Loudness: in line with
Keep Warm's effects, no clipping. Leave changes for the publisher. Stop after.
