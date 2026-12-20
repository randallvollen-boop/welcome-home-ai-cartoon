# Build Welcome Home in ten steps

Times are Eastern on December 19, 2026. Some tasks overlapped. The [timeline](TIMELINE.md) separates decisions, job times and recorded milestones. The commands below run locally. The short clips and [board](../board/index.html) also work without a build.

## Before starting

Use the production setup where possible. Blender 5.3.1 supplies its own Python and the toolkit selects Metal. The post-production scripts used Python 3.12, FFmpeg with H.264 and AAC, ffprobe and LAME. Install Git and patch. On a different GPU backend, adapt the downloaded toolkit’s device selection first. Keep room for scenes, full-resolution EXRs and 16-bit grades.

From the public repository run the following once.

```sh
./setup.sh
cd keep-warm
. .venv/bin/activate
(cd audio && python fetch.py)
blender -b --factory-startup --python-exit-code 1 -P src/chick.py
home_stage() {
    blender -b --factory-startup --python-exit-code 1 -P tools/local.py -- "$@"
}
```

Stay in the downloaded `keep-warm/` directory with this shell function available. The project root for all remaining commands is that directory. If several Python versions are installed, use `PYTHON=python3.12 ./setup.sh` at the start. The installer refuses to overwrite an existing checkout. Source layout checks are described in [Build notes](../BUILD_NOTES.md).

The download command uses Keep Warm’s own fetcher to select about 500 MB of [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE) (CC0). For a manual installation, unpack the sample library into `audio/samples/` with `Strings/`, `Keys/`, `VSCO 1 Percussion/` and the other instrument folders directly underneath. Preserve case and spaces. The sampler loads instruments even for effects work.

## 1. Agree on the last image · 3:27 pm

Write the idea in the director’s words. Randy wanted a chick coming home to a pup it could pet. The first plan ended on the resting flipper. At 3:39 he added the door. At 3:44 the wave connected this ending to Go On.

**Approval** — Read the [five lines](../README.md#the-story-in-five-shots) aloud. Decide where the last light goes out before animating the door.

## 2. Watch and chart · 3:34–4:17 pm

Watch the [two silent references](../media/ref_v1+ref_door10.mp4) at speed. The second starts after 124 frames. In the [timing chart](../reference/TIMING.md), mark the lead body part, the response and the hold. These are reference frames. Retiming makes the two pats land at 58 and 77 in shot 10.

**Approval** — Randy accepted the nuzzle, rejected a five-second backward entry, then accepted the ten-second turn and a separate hop and wave. Use the [prompt record](PROMPTS.md) for what survives of the direction.

## 3. Approve the models · 3:29–3:51 pm

```sh
home_stage look seal_turn_front seal_turn_34 seal_turn_side seal_turn_back
home_stage look seal_face_neutral seal_face_happy seal_face_curious seal_face_blinkL
home_stage look igloo_wide together
```

Inspect the [ten stills](../media/a1/). Count 99,179 groom strands on the seal, excluding the whiskers. Check the raised head against the tunnel and test each eye independently. The wink tests the anatomical left lid. The two-shot took 4.98 seconds through PNG write, excluding setup and waiting.

**Approval** — Randy accepted the pup and igloo together. Freeze the silhouette, scale and face controls.

## 4. Block one thought at a time · 3:51–4:31 pm

```sh
for s in 9 10 8; do home_stage block "$s" || break; done
# After review of the first three shots
home_stage block 11
```

Each call builds a stepped scene in `build/`, audits contact and writes distinct poses to `renders/b1/checks/`. Hold each drawing to the next frame number in an editor at 24 fps. Compare the [complete draft](../media/blocking.mp4). The pup stops first, the eyes meet, then it leans into the chick. Watch the silhouette during the turn.

**Approval** — At 4:17 Randy kept the far flipper and the igloo distance. After shot 11 he approved the complete 538-frame draft at 4:31. Keep those scenes for the polish comparison.

## 5. Audition the sounds · 4:18–4:23 pm

```sh
python audio/sfx_home.py
```

Listen to the 31 takes in [sampler order](../audio/sampler/SAMPLER.md). Choose a call, hum and sigh that sound distinct from the chick. Try the hinge, shut and latch separately. Randy accepted synthesized sounds for this cut and wanted the option to replace them.

**Approval** — Agree on the voices before placing them. Preserve the chosen filenames and sync points in [the cue sheet](../audio/sfx_cues.json).

## 6. Polish between approved drawings · 4:33–4:59 pm

```sh
for s in 8 9 10 11; do
    home_stage polish "$s" && home_stage preview "$s" || break
done
python tools/b2_encode.py 8 9 10 11 join
```

The local runner checks the old keys before continuing. Inspect head and flipper paths, planted feet, closed lids and the gap for fur. Compare [frame 58](../media/pat-triptych.jpg). We checked 72,497 values with zero change. At 960 × 402, Workbench averaged 0.301 s/frame and 16-sample Cycles 1.230 s/frame.

**Approval** — Watch the [full fur preview](../media/polish.mp4) in motion and with the score. Keep the smaller second pat.

## 7. Write to picture · 4:49–5:01 pm

```sh
python audio/home_score.py --home
```

The published cue reflects the later opening. To audition the original four-shot timing, start playback eight seconds into `audio/home_cue.wav`. The score’s D major lands on the smile. At the threshold the glockenspiel answers with F♯–E–D. The [music chart](../audio/HOME_CUE.md) gives every entrance.

**Approval** — Randy approved picture and music together, recorded with the finish brief at 5:16 pm. Leave room around the pat, the wave and the latch.

## 8. Finish shots 8–11 · 5:19:57–7:36:11 pm

```sh
for s in 8 9 10 11; do
    home_stage prepare "$s" && home_stage check "$s" || break
done
# After inspecting the benchmark frames
for s in 8 9 10 11; do home_stage final "$s" || break; done
```

Reopen the saved scenes. Verify 1920 × 804, 24 fps, 48 Cycles samples, denoising, full groom and a half-frame shutter. Inspect the hurry, bound, pat and wave at full size. Look for a warm room behind the threshold. Render at most twelve frames per batch. Existing EXRs count toward the sequence.

**Approval** — Check blur and light before the long run. The shots averaged 5.62, 9.92, 12.97 and 8.88 seconds per frame respectively. Frame work took 84 min 19 s. With waits and transfers it took 2 h 16 min 14 s. C1 delivery was recorded at 7:41.

## 9. Make the extra opening · 5:23–7:25 pm for approval

```sh
home_stage intro 12
home_stage preview 12
# After approval
home_stage prepare 12
home_stage check 12
home_stage final 12
```

The opening uses a separate scene. Check the [framing](../media/s12_compare.jpg) and watch [all eight seconds](../media/opening.mp4). Keep the eyes low through the catch at frame 98. The Cycles preview averaged 1.055 s/frame. The first three final benchmarks averaged 4.151 s/frame.

**Approval** — Randy approved the preview at about 7:25. The final checks matched 40,596 animation key points. The complete C2 render had no finish time in the record at packaging.

## 10. Grade, check, mix and encode · C1 delivered at 7:41 pm, C2 pending

Run after the final EXRs are present. The C2 watcher waits for a complete sequence. Grading uses neighboring frames within each shot, so the doorway never leaks across a cut.

```sh
python tools/c1_grade.py
python src/qc.py 8 9 10 11
python src/flicker.py renders/c1 8 9 10 11
python tools/c2_grade.py watch
python tools/c2_grade.py qc
python tools/c2_grade.py flicker
python audio/home_mix.py
python tools/standalone.py
```

Inspect the flicker windows and compare the [C1 results](PIPELINE.md#quality-checks). Listen across the cut between shots 12 and 8. The encoder checks timestamps, 730 distinct pictures, audio packet continuity and length before installing `output/Welcome_Home.mp4`. Move a previous output aside before encoding again.

**Approval** — Watch the decoded file at full resolution and on a phone. Log the verdict before releasing. The joined editions require previous masters and the historical edit inputs listed in [Build notes](../BUILD_NOTES.md). The local standalone route needs neither.

### Optional queue

Only use the remote runners with your own compatible service. Set `BLENDER_URL` to its base URL, `BLENDER_TOKEN` through your environment’s secret manager and `BLENDER_PROJECT` to the absolute remote project directory ending in `/welcome-home`. Prefer HTTPS. Install the prepared toolkit and build inputs there before submitting jobs. The adapter expects asynchronous execution, job status and file transfer routes. The local commands above make no requests to that service.
