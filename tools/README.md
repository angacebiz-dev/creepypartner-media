# Creepy Partner build tools

Rebuild a working setup in a fresh session:

```bash
pip install --break-system-packages kokoro-onnx soundfile scipy numpy pillow
mkdir -p /home/claude/tts /home/claude/partner/fonts /home/claude/partner/video02 /home/claude/partner/wk
# Kokoro model files (GitHub releases, thewh1teagle/kokoro-onnx, tag model-files-v1.0)
curl -L -o /home/claude/tts/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -L -o /home/claude/tts/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
cp tools/fonts/*.ttf /home/claude/partner/fonts/
cp tools/assets/*.png /home/claude/partner/
cp tools/tts.py /home/claude/partner/video02/
cp tools/doc.py tools/car2.py tools/endcard.py tools/cover.py tools/fetch.py tools/search.py /home/claude/partner/
cp -r tools/specs/* /home/claude/partner/wk/
```

| Script | What it does |
|---|---|
| `doc.py spec.json` | Partner Files documentary short: Kokoro voice (bm_lewis, creepy pitch-down), puppet-jaw Partner for hook + end lines, real photos/clips with slow pans and small credits, ASS captions (Anton, active word yellow), synthesized creepy bed, 0.5 s cover flash, 3.2 s comment/follow end card. Outputs `CreepyPartner_<id>.mp4`, a ~2.78 MB 720p `light_<id>.mp4` (Drive route) and `sheet.png` (check frames). |
| `car2.py spec.json --video` | 10-slide story carousel (1080x1920 JPGs, last slide = comment ritual + follow) and, with `--video`, a swipe-style slideshow video with creepy music (all carousels go out as slideshow videos: Lodo wants creepy music, never silent, never TikTok auto-music). |
| `endcard.py "COMMENT ..." out.mp4` | 3.2 s end card: Partner face, yellow comment ritual, FOLLOW CREEPY PARTNER, TikTok / YouTube / @creepypartner (names as text, no logos). |
| `cover.py` | `make_cover(src, title, out, sub, focus_y)` designed cover frame. |
| `fetch.py` | Polite Wikimedia Commons downloader (`cats` / `files jobs.txt`), writes credits.json per folder. |
| `search.py` | Commons file search to JSON. |
| `ov.py` | Openverse search/download (Flickr, Commons, museums) with credits. |
| `blur.py in.jpg [out.jpg] [--boxes x,y,w,h;...]` | Blurs faces of private people (OpenCV YuNet; needs `pip install opencv-python-headless` + model in /home/claude/models/yunet.onnx from media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx). Writes `<name>_b.jpg`, copies the credit. Can hit doll/statue faces: only run it on photos with real people and check the result. |
| `sheet.py dir out.jpg` / `chk.sh video out.jpg` | Contact sheet of a photo folder / 14 frames of a finished video. |

Image paths in specs are relative to `/home/claude/partner/wk/`. `specs/jobs_week.txt` lists the Commons files chosen for this week; `specs/search_week.json` has more candidates per topic.

Big videos: commit to `videos/` here and give Metricool the raw URL
`https://raw.githubusercontent.com/angacebiz-dev/creepypartner-media/main/videos/<file>` (GitHub max ~100 MB per file).

## Daily YouTube story videos + quick posts (Dec 28, 2026)
Copy `story.py sthumb.py quick.py spoken.py wc.py` to /home/claude/partner. How-to, slots and story queue: project doc claude/Daily-Machine.md.
| Script | What it does |
|---|---|
| `story.py wk/st_<x>/spec.json [--voice-only] [--revoice] [--sheet] [--rerender]` | 8-20 min 1080p story: real film + photos, typewriter captions, chapters, drone bed. Specs: `specs/story/`. Output CP_STORY_<id>.mp4 under 95 MB. About 9 min render + 8-15 min encode: run it so the turn stays alive (foreground waits), a container restart kills it. If frames.mp4 is finished, run it again WITHOUT --rerender to redo only the encode. |
| `sthumb.py img "line one" "red line" out.jpg [bright fx fy zoom]` | 1280x720 thumbnail. Add the photo credit. |
| `wc.py voice.wav` | Whisper transcript of a voice track, to catch misheard words. |
| `quick.py batch.json` | 8-10 s TikTok question / fact posts. Specs: `specs/quick/`. |
Old film goes in wk/vid/ (names used in the specs): snowroad.mp4 = archive.org/details/rpsnowroad; gchm.mp4 = 0627_HM_Grand_Canyon_Boulder_Dam_Las_Vegas_Los_Angeles_18_16_08_00 (_3mb.mp4); west40.mp4 = amateur_west_1940_1 (_512kb.mp4); gc39.mp4 = HMGrandCanyonofAri97410; parks35.mp4 = 48-18-r1. Photo sets: rebuild with refetch.py from specs/story/credits_*.json.
| `clipchk.py st_<dir> out.jpg` | Dec 29: 5 frames of every film clip in a story spec. Run after `--voice-only`, before the render: the shot sheet shows only the middle frame, so it hides cuts, faces and crash scenes ("Signal 30" is full of them). |
Dec 29: story.py has tint "deep" (day film -> before dawn), mode "doc" (whole document page, slow push) and "scrim": true (dark band under captions on bright pages). `specs/story/st_portage_docs.py` = how to cut a case-file PDF into highlighted 16:9 shots. Film in wk/vid/ for st_portage: sig30 = Signal301959, tips = driving_tips, few = 0412_Few_Too_Many_12_13_29_00, yourpol = your_police, radar = gov.archives.arc.892095, ufoint = 342-usaf-42990; case file = 1966-04-7104469-Ravenna-Mantua-Ohio (all archive.org).
Dec 31: st_flannan (Flannan Isles lighthouse). Film in wk/vid/: rough = silent-rough-sea, code4 = 200347_Code_Of_The_Sea_R4, code5 = Code_of_the_Sea_R5, unch = TheUnchangingSea (all archive.org). `specs/story/st_flannan_docs.py` = highlighted page crops from old books and a 1901 newspaper; `st_flannan_mk.py` writes the spec (shorter than editing the JSON by hand).
Jan 1: st_socorro (Socorro UFO 1964, Lonnie Zamora). Files in wk/soc_src/: bb.pdf = 1964-04-8694587-Socorro-NewMexico (168 pages), bb2.pdf = 1964-04-6977589-Socorro-NewMexico-8766- (24 photo pages), both archive.org; fbi_bv.pdf = the FBI file (theblackvault.com); cia.pdf = cia.gov 'Investigation-of-UFOs.pdf'. `specs/story/st_socorro_docs.py` finds a phrase in a PDF's own text layer, highlights it and crops 16:9 around it: reuse `crop()` for any case file with a text layer. `st_socorro_script.py` = the words, `st_socorro_mk.py` = the shots. Film in wk/vid/: wstour = gov.dod.dimoc.23021 (White Sands from the air, 1963), wscount = gov.dod.dimoc.23014 (White Sands 1959: helicopter, radar, lab, radio man), wath = 0357_HM_Wathen_Collection (old New Mexico home movie), sig30, yourpol.
| `filmsheet.py film.mp4 step out.jpg [from to]` | Contact sheet of an old film, one frame every <step> seconds, to pick clip times. |
Jan 2: st_deering (Carroll A. Deering ghost ship, 1921). Words = `specs/story/st_deering_script.py`, shots = `st_deering_mk.py`, highlighted 1921 newspapers = `st_deering_docs.py` (finds a phrase in a Library of Congress page's ALTO xml, highlights it, crops 16:9: reuse `find()` / `crop()` for any Chronicling America page; page files come from tile.loc.gov/storage-services/<path>.jp2 + .xml), old photos = `st_deering_prep.py`. Film in wk/vid/: uscg = StoryOfTheUSCoastGuard (1935, public domain, 75 min: surf, storms, tugs, beach boats, a map of the Norfolk/NC coast at 3319 s; 2740-2870 s is the Morro Castle disaster with people in the water: DON'T use), dsea = silent-down-to-the-sea-in-ships (1922), danm = gov.archives.arc.39084 (sailing ship Danmark, 1945), code4 / code5 / rough as in st_flannan.
| `filmfine.py <name in wk/vid> out.jpg <step> 120-340 900-950 ...` | Close-up contact sheet of chosen parts of a film. |
