# From a director’s note to a checked frame

Randy chose the story and judged the acting. Claude Opus 5.5 in Claude Code translated each decision into a brief, checked full-size frames and kept the review page current. Codex gpt-6.3-astra wrote and ran the modelling, animation, render and sound code. MiniMax H3 supplied short movement studies. The film uses Blender pictures and a new soundtrack throughout.

## Lines of work and decisions

The first plan had four lines. The extra opening became a separate fifth pass while the four-shot finish continued. The letters on a brief identify a production task and can differ from the line on the review page.

| Line | Work and handoff | What Randy decides |
|---|---|---|
| A · Models | A1 supplies the seal, igloo, rig tests, turnarounds and a two-shot. | Does this pup belong beside this chick? |
| B · Reference | Watch the clips and mark what moves first. Write a chart in reference frames. | Which performances can guide the animation? |
| C · Acting | B1, B1b and B1c block shots 9–10, 8 and 11. B2 polishes the approved keys. | First the greeting and walk, then the complete draft, then fur and music. |
| D · Finish | S1 and S2 supply sound. C1 locks light, renders, grades, mixes, checks and joins. | Does the decoded cut preserve the acting and match the preceding film? |
| E · Extra opening | B1d and C2 isolate shot 12, add eight seconds of sound and rebuild the edits. | Does the trudge last long enough? Review the finished join separately. |

The [brief index](../briefs/README.md) records the parallel work. Separate output directories allowed one job to work on the long walk while another rendered approved scenes.

## Write one brief per decision

Start with the director’s exact concern. Identify the approved files, the allowed changes and who owns the overlapping work. Give the shot length, the poses that matter and the acceptable clearance. Name the files for review and the point to stop. [B1c](../briefs/B1c_shot11_door.md) leaves the first three shots alone. It asks for a turn led by the eyes and head, a tail that disappears last, a pause on the threshold and a wave that overlaps the landing. Stepped blocking is enough for that review.

## How a verdict moves

On the production [board](../board/index.html), each review has an ID, media and a question. The director can approve, request a redo or select an offered choice, with a note. A verdict keyed by the same ID moves the card from *Waiting for you* to *Decided*. Updating that ID revises the decision. Claude read the note, checked the relevant frames, recorded the outcome in the decision log and wrote the next brief. A click alone never submitted render work.

Open the public HTML from a local copy. Try **Redo**, add a specific note and open **Decided** to revise it. The example keeps verdicts in memory until reload. The original subscription code can use a supplied `window.reviewDatabase` adapter with document writes and collection snapshots for lines, status, reviews, verdicts, feed and decisions. No database is connected here.

## Animation and contact

[Shot code](../src/welcome_home_shots.py) builds the stepped and polished versions from the same authored channels. A blocking run samples only the listed poses, holds them with constant interpolation and saves the scene before applying Workbench colors. [Polish](../src/b2_motion.py) offsets the curl behind the shoulder, swings the spine through the seal’s catches and solves the moving hand against the rotating door. [Review](../src/b2_review.py) checks every old channel at every exposed key, saves a separate scene and measures it again.

The [contact audit](../src/audit_contact.py) measures evaluated skin surfaces. A small positive clearance lets the fur fill the gap. The first pat measured 0.0136–0.0240 scene units at frames 58–67. The flipper lifted clear at 68–76, then returned to 0.0133–0.0140 at 77–81. The cheek stayed against the belly. Inspect the actual fur as well as the numbers.

## Render in independent ranges

1. Open the approved scene, apply final light and save a copy. Reopen it to compare animation and camera, shutter, groom visibility, resolution and sample count.
2. Check a few full-resolution frames. Use them again in the finished sequence. C1 needed 46 ranges across four shots. The opening adds 16 ranges.
3. Each range opens its own scene and renders up to twelve frames. Write a temporary file before renaming it. Skip completed frames. Leave the EXRs until review.
4. For the optional queue, record pending work before submitting a final job. Keep its receipt and poll that same job. If the reply is lost, check status before any retry. [Recovery](../tools/c1_recover.py) checks the shot, frames, samples and shutter against a pending C1 request. A second submission can duplicate expensive work.

The [local runner](../tools/local.py) uses the same scene functions directly. The historical queue scripts require a compatible service. Their receipt statistics apply only to queued runs.

## Quality checks

**Light and blur.** Check a stationary edge beside a moving one. The 0.5-frame shutter gives 1/48 s at 24 fps. Ice, terrain, mountains and stars stay sharp. On shot 11 watch the threshold dim with the hinge until the warm strip disappears.

**Grade.** Filter the previous and next frames against the current one after motion compensation. Keep the neighbors inside the same shot. Apply +0.28 EV, saturation 1.04, contrast 1.05, bloom 0.090, vignette, AgX Medium High Contrast, glint roll-off and grain seeded by frame. Save 16-bit PNGs. C1 and the opening each start their own grade folder at index 630. The [standalone encoder](../tools/standalone.py) reads the opening first.

**Picture.** Decode all EXRs and check finite RGB. Look for isolated hot pixels, clipped white, near-duplicates and brightness or structure jumps away from cuts. C1 had none across 538 frames. Recheck whiskers and the door ring at full size after denoising.

**Flicker.** Measure the residual after aligning a neighbor in five-frame windows. C1’s 15 windows gave stabilized medians of 0.08–0.32 and 90th percentiles of 0.45–3.35 on an eight-bit scale. At 11/179 the latter went from 4.23 raw to 3.82 initially and 3.35 with the door-specific motion range. Use the same measurement around the opening’s footfalls.

**Delivery.** Decode both streams, count distinct pictures, check presentation times and listen across each edit. The production joined cut preserves the outgoing 629 video packets, holds the wave over a 12-frame dissolve and begins the wind eight frames early. A standalone export starts directly on the walk.

## Sound as a cue sheet

At 48 kHz and 24 fps each picture spans 2,000 samples. The [74 entries](../audio/sfx_cues.json) use a unique name, a path relative to `audio/`, time in seconds, gain in dB and pan from −1 to 1. Time zero is the first frame of shot 12. A negative start allows preroll. Cue-specific trim, rate, fade and hit offsets align the attack.

To replace a pat, change its file, keep its picture time, then set the hit offset to the attack in the new recording. Check both pats against the crown dip. The [mix](../audio/home_mix.py) uses the music-only stem because the audition already has two wind beds. Each effect should play exactly once.
