# Brief R1: assemble the public repo "welcome-home-ai-cartoon" (local only; maintainer publishes)

Goal: one GitHub repo that shows all our work tonight, what we did, and how anyone can follow in our footsteps.
Build it in `welcome-home-public/` (empty, yours). Read from `welcome-home/`
and `go-on/` (read-only). Never contact the Blender server. No git (maintainer handles it).

## Rule 1: only what WE wrote (legal)
`github.com/awesomeguy2323/keep-warm` has NO license, so none of its files may be copied, even modified:
its `src/` (anim, audit, bl, chick, comp, film, final, flicker, geo, msheet, patch, preview, qc, rend,
render_final, seam, sheet, view, world, scripts), `tools/` (render_server.py, srv.py, jobs/), `audio/score.py`, `ocio-5.1`.
- Ours and included: `src/` seal.py, igloo.py, shot_intro.py, audit_contact.py, a1_review.py, b1_*.py, b2_*.py,
  c1_finish.py; `tools/` a1.py, b2*.py, b2_plots.swift, c1_*.py, c2_*.py, makingof.py, full_length.py; `audio/`
  sfx_home.py, home_mix.py, sfx_cues.json, HOME_CUE.md, sampler/SAMPLER.md; `board/index.html`; `briefs/*.md`;
  `reference/TIMING.md`, `reference/PROMPT_*.md`.
- Our additions INSIDE their files (shot8()-shot11() and `_welcome` in film.py, the Go On face offsets in anim.py,
  `goodbye()` and `home()` in score.py, shot7 from go-on): extract ONLY our functions into new files
  `src/welcome_home_shots.py` and `audio/home_score.py`, written so they import the toolkit's helpers from the
  downloaded Keep Warm (`from film import ...`). Where our code cannot work without editing their file, ship a
  small unified diff in `patches/` that touches only our lines, and say so in the README. If anything is ambiguous,
  leave it out and list it in `renders/R1_REPORT.md` (put that report in the repo root as BUILD_NOTES.md instead).
- `setup.sh`: clones keep-warm (pin the commit our toolkit came from if you can identify it; else HEAD and say so),
  copies our files in, applies patches, creates the venv from requirements, and prints next steps. Samples: download
  instructions for VSCO 2 CE (CC0), linked, not copied.

## Rule 2: nothing private (security)
Remove private addresses, service details, local paths, account names, email and private review links.
Use BLENDER_URL and BLENDER_TOKEN for optional remote jobs. Report the privacy scan and file sizes.

## Rule 3: size
No file over 25 MB, repo under ~150 MB. No EXRs, .blend files, WAV masters or renders folders.
`media/`: the stills (seal turnarounds, igloo, faces, together), the frame comparisons, blocking/polish/final
triptych of the pat (JPG), 3-4 short MP4s re-encoded small (blocking draft, polish preview, H3 reference
ref_v1 + ref_door10, opening preview), each under 15 MB, plus 2-3 GIFs (<8 MB) for the README. The final films
go in a GitHub Release (list the files to attach in BUILD_NOTES.md: output/Welcome_Home.mp4,
output/Keep_Warm_Go_On_Welcome_Home_phone.mp4, the full length when it exists, the making-of).

## Docs (plain, specific, no hype; Randy is the director, name him "Randy")
- `README.md`: one-line pitch; hero GIF; watch links (placeholder `YOUTUBE_URL` for the making-of); the story in
  5 lines; results table; who did what (Randy; Claude Opus 5.5 in Claude Code; Codex gpt-6.3-astra; MiniMax H3
  as acting reference only, never in the film); "Follow in our footsteps" quick start (setup.sh, then the 10 steps);
  credits first-class: Keep Warm by awesomeguy2323 with link, VSCO 2 CE, Blender; licenses section (placeholder
  `LICENSE_TBD`: Randy is choosing).
- `docs/HOW_TO.md`: the 10-step pipeline with approval gates and tonight's real times (source: DECISIONS.md, git log
  times in BUILD_NOTES context, briefs, REPORTs).
- `docs/PIPELINE.md`: roles, work lines A-D/E, gates, how a brief is written (point to `briefs/`), the review page
  (`board/index.html`, how verdicts flow), how render jobs are split, QC and flicker checks, sound as a cue sheet.
- `docs/TIMELINE.md`: tonight from 3:27 pm to finish, one row per milestone, from git log + DECISIONS.md.
- `docs/LESSONS.md`: the stdin hang, grid misjudgement, generic music brief, motion blur off, reused intro not reading,
  one-request server + client giving up, approvals in one place.
- `docs/PROMPTS.md`: the H3 reference prompts we used (from reference/PROMPT_*.md and briefs), cleaned.
- `briefs/README.md`: what each brief did, in order.
Deliver BUILD_NOTES.md (what is in, what was left out and why, scan output, sizes) and stop.
