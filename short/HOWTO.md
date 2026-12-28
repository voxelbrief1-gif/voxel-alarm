# One Short from one day file (made Dec 28 2026)
You write the day file and the 3D scenes. The free runners do the rest: Cole's voice, best takes, timeline, captions, cards, sound, joining, cover, file sizes, checks.

1. **Day file:** copy `example.day.json`, change script, shots, cards, sounds, cover, youtube. Save it on the Playnox Drive as `PX_build/<job>/<name>.day.json` (Drive connector). No seconds anywhere: times are words, like `"B2:clicks-.42"`, `"E1:start+.15"`, `"T-.42"`. In the script, shot `-` is spoken but cut (the lead-in to line 1, for the loop).
2. **Voice:** `gh api -X POST repos/voxelbrief1-gif/voxel-alarm/actions/workflows/short.yml/dispatches -f ref=main -f 'inputs[job]=vb_pro_1228' -f 'inputs[name]=short_x' -f 'inputs[steps]=voice'`. Result in `<job>/<name>/`: `tl_use.json` (every shot and word with its time), `voice.mp3`.
3. **3D scenes, by hand:** they read `tl_use.json`. Look at a few stills. Pack them as a tgz in the job folder and name it in the day file: `"render": {"kit": "kitx.tgz", "command": "heat.py farm 864 1536 12"}`. The script must write `out/seg_START_COUNT.mp4` (heat.py and look3/drift.py style farms do) and use SHARD / NSHARDS.
4. **The rest:** same command with `steps=render+finish` (a fixed script: `voice+render+finish` at once). Already rendered: `steps=finish`, with `raw/seg_*.mp4` in the folder or `raw_url` = signed address of one film.
5. **Look at three files** (the log ends with `ID <file id> <size> <name>` lines: open them with the Drive connector by id, no searching): `REPORT.md`, `SHEET.jpg`, `COVER.jpg`. `FINAL.part00..` joined with `cat` = `FINAL.mp4` (check with FINAL.md5). `upload.json` holds the YouTube fields for the upload (how: channel_setup/UPLOAD_CHECKLIST.md, point 10).

- Checks: file, black/frozen/silent, loudness, one-frame flashes, loop picture + sound, transcript of the finished sound, voice check (0.40), outside viewer (6 of 10). One FAIL = don't schedule. By hand stay: facts, rights, 3D details, listening.
- Another take: `"voice": {"take": {"B": "B_12"}}`, then `steps=pick` (new timeline, so render after it). Reads of an older run: `"voice": {"reads_from": "<job>/<folder>"}` + `steps=pick`. Word heard at a wrong time: `"voice": {"times": {"G1:when": -0.41}}`.
- An effect that hides a word is turned down by itself (up to 3 rounds), the list is in `hear.json`.
- Sounds: our own (glow beep whoosh whooshlow slide click clack thud pop down goo ratch ...; beds fan vac air) or any id of the CC0 kit (`channel_setup/tools/sfx/sfx_mix.py find ...`).
- Cards: `quote` (a source's exact sentence), `comment` (a viewer's exact words, handle, no photo), `steps` (the picture to save).
- Never put scripts, texts or videos in this public repo; only the example of a Short that is already public belongs here.
- Playnox Drive full: results go by themselves to the VoxelBrief Drive, `BUILDS/_gd/PX_build/<job>/<name>/` (a search by name does not find them). The connector can then still save small day files, but no kit or music: the film at `raw_url` may carry the music as its sound track.
- Cover: it takes the frame named in the day file. Text in that frame shows behind the words: then name a frame without it, or give your own picture (`"cover": {"file": ...}`), and always look at COVER.jpg.
- RIFE is not in here: use it by hand in step 3, for calm shots only (TOOLS_2026-12-28.md). The render step was tried on 6 small frames, not yet on a whole Short: watch its first real run.
