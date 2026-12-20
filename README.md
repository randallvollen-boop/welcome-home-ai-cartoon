# Welcome Home

A tired penguin chick finds a light in the snow and a seal pup waiting at the door.

![The chick gives the pup two pats, then rests its flipper on the fur](media/pat.gif)

## Watch

| Film | Length | Where |
|---|---|---|
| **Welcome Home** (with sound) | about 30 s | YouTube link coming soon |
| **Keep Warm · Go On · Welcome Home**, the full story | about 75 s | YouTube link coming soon |
| **How we made it** | 94 s | [▶ Making-of on YouTube](https://www.youtube.com/watch?v=-DHjqqYqWT8) |

Silent work-in-progress clips from this repo: [blocking draft](media/blocking.mp4) · [polished preview](media/polish.mp4) · [the new opening](media/opening.mp4).

## The story in five shots

1. We can see a tiny amber doorway. The chick is still looking down.
2. Its eyes lift, it spots home and the heavy steps turn into a hurry.
3. A white pup bounds out, brakes in the snow and looks up.
4. The pup nuzzles in and closes its eyes before the first of two pats.
5. The pup turns and hops inside. The chick waves at the sky and pulls the door shut.

![A hop and a wave before the light narrows](media/wave.gif)

## What we made

| Cut or test | Result |
|---|---|
| Go On | 120 new frames. The approved film with Keep Warm runs 629 frames. |
| Welcome Home, four-shot cut (C1) | 538 frames, 22.417 s. Verified at 1920 × 804, 24 fps and −16.7 LUFS. |
| Joined C1 cut | 1,167 frames, 48.625 s. The first 629 video packets survived the join unchanged. |
| The long walk (shot 12) | 192 frames, 8 s. Randy approved the preview. The final render was still in progress at packaging. |
| Five-shot cut (C2) | Planned length 730 frames, 30.417 s alone or 1,359 frames, 56.625 s joined. The score and 74 effects cues already follow this edit. |
| Animation check | 72,497 values at approved poses matched after polish. |
| C1 picture check | 538 frames checked. No isolated hot pixels, white clipping, near-duplicates or unexplained brightness jumps. |

**Look at the first pat.** Find the flipper tip just above the pup’s head. The bare meshes leave a gap for fur. The three views below show shot 10, frame 58 in Workbench blocking, Cycles polish and the graded film, from top to bottom.

<img src="media/pat-triptych.jpg" width="640" alt="First pat in blocking, polish and final lighting, stacked vertically">

[Seal turnaround and expressions](media/a1/) · [The igloo](media/a1/igloo_wide.jpg) · [Both characters](media/a1/together.jpg) · [Walk comparison](media/reuse_compare.jpg) · [Opening comparison](media/s12_compare.jpg)

## Who did what

- **Randy** directed the film, chose the performances and approved the cuts. He added the turn, the wave and the longer opening.
- **Claude Opus 5.5 in Claude Code** wrote briefs, maintained the review page, coordinated jobs and checked the results.
- **Codex gpt-6.3-astra** modelled and rigged the seal, built the set, animated the shots, wrote the music and effects, rendered, graded, mixed and assembled the edits.
- **MiniMax H3** supplied [acting reference](media/ref_v1+ref_door10.mp4) only. No H3 image or sound enters the animated film.

## Credits

[Keep Warm by awesomeguy2323](https://github.com/awesomeguy2323/keep-warm) is the original film and the source of the penguin, world, animation toolkit, musical theme and sampler. Go On and Welcome Home extend that work. [Blender](https://www.blender.org/) built and rendered the scenes. The instruments come from [Versilian Studios’ VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) (CC0).

## Follow in our footsteps

Open [the review page](board/index.html) locally to try the approvals. To build, start in this repository on a Mac with a Metal GPU, Blender 5.3.1 on the command path, Python 3.12, Git, patch, FFmpeg with ffprobe and libx264, and LAME.

```sh
./setup.sh
cd keep-warm
. .venv/bin/activate
(cd audio && python fetch.py)
```

Setup clones Keep Warm at **HEAD** because the source copy has no upstream revision. It records the revision, checks the source files, applies [two insertion-only patches](patches/) and [exposes helpers](prepare_toolkit.py) inside that local download. These edits connect the face offsets, seal eyes, walk, shot registry, orchestra, grade and checks. The original toolkit and samples stay outside this distribution. The [build guide](docs/HOW_TO.md) gives the commands, times and approval points for each step.

1. Agree on the last image.
2. Watch the reference and chart the beats.
3. Approve the pup and the set.
4. Block the greeting, pats, walk and door.
5. Audition sound effects.
6. Polish the motion and compare the keys.
7. Score the exact picture.
8. Light and render the four approved shots.
9. Build and approve the longer opening.
10. Grade, check, mix and encode in story order.

[Pipeline and review](docs/PIPELINE.md) · [Evening timeline](docs/TIMELINE.md) · [Briefs](briefs/README.md) · [Reference prompts](docs/PROMPTS.md) · [Lessons](docs/LESSONS.md) · [Build notes](BUILD_NOTES.md)

## Licenses

Our code is under the [MIT License](LICENSE). Our docs and media are under [CC BY 4.0](LICENSE-docs-media.md). Keep Warm has no license in its repository, so none of its files are included here: `setup.sh` downloads it from the original repository. VSCO 2 CE samples are CC0 and downloaded separately.
