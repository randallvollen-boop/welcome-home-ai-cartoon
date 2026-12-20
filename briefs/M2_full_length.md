# Brief M2: the full-length film with title screen, credit and closing team card

Randy: "When our final render completes and it's done there needs to be a full length with a title screen, give
credit to original repo and then the final page is the same final page we used in how we made."

Local work only (ffmpeg + Python in `.venv`); never contact the Blender server. Write only `renders/full/`,
`tools/full_length.py` and `output/Full_Length*`. Leave changes for the publisher.

## Wait
Start when C2 is done: `renders/c2/completion.md` non-empty AND `output/Keep_Warm_Go_On_Welcome_Home.mp4` is newer
than it (the version with the new opening shot). Build the cards while you wait; check every 2 minutes.

## Running order (1920x804 picture, same as the film; cards use the making-of's look)
1. **Title screen, 5 s:** "Keep Warm" large, under it "Go On · Welcome Home" smaller in amber (#ffb347), on the
   making-of's night-blue (#0b1a2c), same font and weights as `tools/makingof.py` (reuse its `ink()` / `write()`
   approach). Fade in from black, fade to the film. Sound: a quiet wind bed rising into the film's first sound.
2. **The film, untouched:** `output/Keep_Warm_Go_On_Welcome_Home.mp4` (picture and sound exactly as delivered).
3. **Credit card, 5 s:** "Based on Keep Warm by awesomeguy2323" / "github.com/awesomeguy2323/keep-warm" /
   smaller: "Original film and Blender toolkit. Go On and Welcome Home are new." Same look.
4. **Closing team card, 8 s:** exactly the same card as segment 10 of the making-of ("The team", the four credits,
   the Blender · keep-warm · VSCO line), drawn by the same `team()` code so it matches pixel for pixel, re-laid
   for 1920x804 only if it does not fit (check every line stays inside the frame). Fade to black.
   Sound under 3-4: let the film's final chord ring out naturally, then silence; no new music.

## Deliver
`output/Full_Length.mp4` (crf 13, AAC 320k) and `output/Full_Length_phone.mp4` (crf 20); loudness of the film part
unchanged (-16.7 LUFS integrated for the film segment); `renders/full/contact.jpg` with one full-size frame of each
card; `renders/full/REPORT.md`. Verify a full decode, frame count, no audio gap at any join.
