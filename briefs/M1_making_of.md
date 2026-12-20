# Brief M1: "How we made Welcome Home", a making-of video (about 100 s)

Local work only (ffmpeg + Python in `.venv`); **never use the Blender server** (C2 is rendering on it).
Write only in `renders/makingof/` and `tools/makingof.py`. Leave changes for the publisher.

## Format
1920x1080, 24 fps, H.264 crf 18 + a phone copy crf 23, AAC. Pictures from the films (2.39:1) sit letterboxed on a
deep night-blue background (#0b1a2c) with captions in the bands. Captions: a clean rounded system font
(e.g. /System/Library/Fonts/SFNSRounded.ttf if present, else SF/Helvetica), white, amber (#ffb347) for step labels,
large enough to read on a phone (title 72 px, step label 44 px, caption 34 px). Soft 8-frame fades between segments.
No voice. Music: `audio/home_cue.wav` as the bed, looped/edited at phrase points as needed, plus a short bit of
`board/media/sfx_sampler.mp3` under the sound step; faded end, about -16 LUFS.

## Segments (all real project media; do not invent any image, UI or number)
1. Title (5 s) over the last seconds of the finished film: "Welcome Home" / "How we made it in one evening".
2. The idea (5 s) over `board/media/chick.jpg`: quote Randy: "How about we have the penguin go home to an igloo
   and he has a seal that greets him and he pets it." caption "3:27 pm · the idea".
3. Step 1 · Acting reference (12 s): `reference/ref_v1.mp4` then `reference/ref_door10.mp4` (4-6 s each). Caption:
   "AI acting reference (MiniMax H3). Randy judges the acting. These clips never appear in the film." Then over
   `reference/ref_door5.mp4`: Randy's note "Seal needs to TURN and go inside, not get vacuumed in."
4. Step 2 · Build the seal and igloo in code (10 s): `renders/a1/` stills (turnaround front, 3/4, side, back, faces,
   together, igloo_wide), ~1 s each. Caption: "Codex Astra builds them in Python: sculpt, fur, rig, face shapes. 25 minutes."
5. Step 3 · Blocking (8 s): an excerpt of `renders/b1/draft_full.mp4`. Caption: "Key poses on a timing chart. Randy: 'Looks great.'"
6. Step 4 · Blocking → polish → final (12 s): the SAME moment (the pat in shot 10) three ways, side by side or in
   sequence with labels: `renders/b1/s10_blocking.mp4`, `renders/b2/s10_polish_cycles.mp4`, and the final film.
7. Step 5 · Music and sound (8 s): over a final-film excerpt, caption "Keep Warm's theme and orchestra, written in code
   from free orchestral samples (VSCO 2 CE). Effects as a swappable cue list."
8. Step 6 · Reusing Keep Warm (8 s): `renders/b1d/s12_compare.jpg` and `board/media/reuse_compare.jpg`. Caption:
   "The opening reuses Keep Warm's walk and camera, without the blizzard."
9. Step 7 · Final render (8 s): a final-film excerpt with motion blur (the hop and wave). Caption: "730 frames at full
   quality on one GPU, motion blur, graded to match Keep Warm." (Use the real frame count from `renders/c1/REPORT.md`
   + `renders/c2/REPORT.md` if they differ.)
10. The team (10 s), one card: "Randy · director" / "Claude Opus 5.5 · briefs, checks, review page" /
    "Codex Astra (gpt-6.3-astra) · modelling, animation, music, render, mix" / "MiniMax H3 · acting reference" /
    "Blender 5.3.1 · keep-warm toolkit (github awesomeguy2323/keep-warm) · VSCO 2 CE samples".
11. End (8 s): the film's last shot, the door closing to a thin line of light; "Welcome Home" fades in.

## The final film
Use `output/Welcome_Home.mp4`. C2 is rebuilding it with the new opening: if `renders/c2/completion.md` is empty,
build everything else now, then wait (check every 2 minutes, up to 90 minutes) for it to be non-empty and re-cut
segments 1, 6, 7, 9 and 11 from the new file. If C2 is not done in 90 minutes, finish with the current file and say so.

## Deliver
`renders/makingof/Making_of_Welcome_Home.mp4`, `..._phone.mp4`, a `contact.jpg` of one full-size frame per segment,
and `renders/makingof/REPORT.md` (segment list with sources and times). Check every caption fits inside the frame.
