# R1 build notes

Local snapshot of **welcome-home-ai-cartoon**, December 19, 2026 at 8:54 pm Eastern. No Git commands, publication or Blender service calls were made. The two production directories were read only.

## Release checklist

Claude can attach the following files from the production workspace to the GitHub Release. The four-shot editions currently occupy the first two names. Check the frame counts after C2 replaces them.

| File | Status at packaging |
|---|---|
| `output/Welcome_Home.mp4` | Verified C1 file has 538 frames. Expect 730 with the new opening. |
| `output/Keep_Warm_Go_On_Welcome_Home_phone.mp4` | Verified C1 file has 1,167 frames. Expect 1,359 with the opening. |
| `output/Full_Length.mp4` | Attach when delivered. The titled edit and its optional `output/Full_Length_phone.mp4` were pending. |
| `renders/makingof/Making_of_Welcome_Home.mp4` | Attach the delivered edit. Only a work copy existed. The optional mobile filename ends in `_phone.mp4`. |

The last C2 receipt observed at 8:51 pm brought the total to 62 of 192 opening frames. The earlier report recorded 50. The [timeline](docs/TIMELINE.md) ends with the latest supported milestone. No final C2 approval, finish time or release URL was available. Replace `YOUTUBE_URL` when the making-of is posted. Randy’s license choice remains `LICENSE_TBD`.

## Contents and provenance

- The [source](src/) covers the seal, igloo, Go On shot 7, Welcome Home shots 8–11, opening shot 12, motion, contact checks, review and final lighting. The [audio](audio/) additions cover the goodbye and home cues, opening, effects generator, 74 entries, mix and listening notes.
- The [tools](tools/) include review, preview encoding, plots, batching, recovery, grading, verification and the M1/M2 editors. New local entry points build shots and encode the standalone film without a queue. The optional remote adapter uses environment configuration and a generic client label.
- All 13 Welcome Home briefs are included with private details removed. [Reference](reference/) contains the cleaned v1 record and chart. Other [prompts](docs/PROMPTS.md) are reconstructions from direction. Exact generation requests were unavailable. The [board](board/index.html) has a local example and no live data.
- Milestone times came from read-only project history, both decision logs, production briefs, A1/B1/B2/B1d/C1/C2 reports and render logs. Only the relevant times and decisions are published. The 4:31 draft approval preceded the 4:33 B2 record. The 7:24 C2 record and 7:25 decision refer to the same handoff.

## Boundaries and dependencies

Keep Warm files are excluded, including modified upstream modules, job clients, original score, color configuration and build scripts. Neither production copy identified an upstream commit. The initial local snapshot is a separate import. [Setup](setup.sh) therefore clones HEAD, records the revision and checks eight source digests before any line-based edits. A changed source layout stops setup before patching.

The [patches](patches/) contain additions only, with no copied context or deletions. They register shots, expose the seal controller, add the per-side face offsets and eye tint, and add grade settings and filters. [Local preparation](prepare_toolkit.py) uses the downloaded source for the socket geometry, first walk, ice layout and orchestra bus mix. It also connects the grade, frame ranges, QC and flicker checks. None of those upstream implementations are distributed as replacement files.

Excluded for size or privacy are original scenes, EXRs, full films, WAVs, VSCO samples, job data, service configuration, intermediate directories, raw logs, review records and private links. The comparison JPEGs are the production comparisons. The two selected H3 studies share one silent clip. Other studies and H3 audio are excluded. The pat comparison aligns frame 58 of shot 10 with frame 264 of the four-shot standalone.

The C1/C2 join scripts document the historical edit. They require the approved Go On masters, matching versioned stems, archived C1 encodes and checksums. The goodbye cue expects a separately supplied Keep Warm master. The macOS making-of and full-length scripts also expect production media, completion markers and system typography. Those inputs are outside the public build. Follow [the local guide](docs/HOW_TO.md) for the five-shot standalone version.

## Checks performed

- Shell syntax, 34 Python sources, Swift parsing and board JavaScript checked. Tested five local review cards, 14 media paths and updating a verdict with a note.
- Applied the insertion patches to numbered fixtures and evaluated the resulting edits against the recorded unmodified source in memory. All eight adapted modules compiled. Blender imports used stand-ins for the application API. Neither a fresh network clone nor a Blender render was run.
- Compared four new 16-bit grades with the production code on actual frames 8/49, 9/32, 10/58 and 11/179. Maximum channel difference was zero in each case.
- Regenerated the 31 sampler takes using the available sample library. All 74 cue paths resolved. The 1,460,000-sample stereo music stem matched the reference sample for sample. The standalone encode test used synthetic pictures and the regenerated mix. It passed 730 distinct frames, timing, AAC continuity and full decode at −16.7 LUFS and −2.4 dBTP.
- Both missing-configuration tests exited with the name of the required environment variable before any connection attempt. All 19 media files decoded successfully. The four MP4s contain only H.264 video at 24 fps.

## Sizes

The package occupies **13.86 MB** in decimal units. Media accounts for 13,431,222 bytes. There are ten A1 JPEGs, two comparison JPEGs and one pat triptych in addition to the files below.

| File | Frames | Bytes |
|---|---:|---:|
| blocking.mp4 | 538 | 754,398 |
| polish.mp4 | 538 | 2,393,720 |
| ref_v1+ref_door10.mp4 | 367 | 1,539,505 |
| opening.mp4 | 192 | 564,645 |
| pat.gif | 42 | 3,206,020 |
| wave.gif | 48 | 2,791,586 |

## Privacy and size scan

Case-insensitive grep covered text files, printable media strings and ffprobe metadata. Checks included private address ranges, service ports, hosts, home directories, credential paths, account and machine identifiers, email, private links, job IDs, key prefixes and authorization strings. The eight expected file digests were checked separately. The four reviewed authentication matches are three references to the required environment variable and one runtime header template. No credential value is present.

```text
Regular files scanned: 86
Private endpoints, paths, identifiers or email: 0
Credential prefixes: 0
Authentication references: 4 reviewed, 0 unexpected
Disallowed files, folders, symlinks or size violations: 0
Total bytes: 13863806
PASS
```
