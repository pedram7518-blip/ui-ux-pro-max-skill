# Reddit story video (AITA: Thanksgiving)

Animated, narrated "Reddit story" for screen recording (OBS) and on-camera reactions.
Everything is drawn in SVG/CSS; narration is generated locally with the free
[Kokoro](https://github.com/hexgrad/kokoro) voice model (Apache-2.0, fine for monetized YouTube).

## Files
- `index.html`: the player (scenes, characters, captions, controls)
- `story.json`: narration script, one entry per scene (`caption` must match the caption text in `index.html`)
- `narrate.py`: generates `audio/sNN.mp3` + `narration.js` (word timings) from `story.json`
- `audio/`, `narration.js`: generated narration (voice `af_heart`)

## Play
Serve the folder (`python3 -m http.server`) and open it, or open `index.html` directly.
Click once, then:

| Key | Action |
|---|---|
| Space | play / pause (voice, captions and animation) |
| ← / → | previous / next scene |
| M | voice on / off (off = timed captions, narrate yourself) |
| S or 1/2/3 | speed slow / normal / fast (also changes voice speed) |
| H | hide controls and cursor for recording |
| F / R | fullscreen / restart |

## Re-generate the voice (free)
```bash
uv venv -p 3.12 .venv && source .venv/bin/activate
uv pip install --extra-index-url https://download.pytorch.org/whl/cpu torch kokoro soundfile
# also needs espeak-ng and ffmpeg (apt/brew install espeak-ng ffmpeg)
python narrate.py              # all scenes
python narrate.py s06 s10      # just some scenes
```
Other Kokoro voices: `af_bella`, `af_sarah`, `af_nicole`, `am_michael`, ... (set `"voice"` in `story.json`,
or per scene). Use `"replace"` to say a caption word differently (e.g. `(34M)` -> "thirty-four").

## New story
Edit the `SC` scene list in `index.html` (caption text + characters + effects) and the matching
entries in `story.json` (ids `s00`, `s01`, ... in the same order; `s00` = title, last = ending card),
then run `narrate.py`.

## Other stories built on this player
- [`../reddit-story-wedding-photos`](../reddit-story-wedding-photos): future MIL's 24-photo list (and a horse)
- [`../reddit-story-sister-christmas`](../reddit-story-sister-christmas): sister, fiancé and Christmas
- [`../reddit-story-rice-dish`](../reddit-story-rice-dish): MIL throws out grandma's rice dish
- [`../reddit-story-joke-gift`](../reddit-story-joke-gift): the "joke" weight-loss gift
- [`../reddit-story-stolen-announcement`](../reddit-story-stolen-announcement): sister-in-law steals the engagement moment
- [`../reddit-story-cabin-money`](../reddit-story-cabin-money): in-laws expect her to pay for the $4,800 cabin
- [`../reddit-story-grandmas-chair`](../reddit-story-grandmas-chair): grief and Grandma's armchair
- [`../reddit-story-he-chose-me`](../reddit-story-he-chose-me): UPDATE, the husband finally stands up

Stories with a `TALKING_POINT.md` also show that note inside the control panel (hidden with H).
Scene cues in these newer pages can name a word instead of counting: `at:'@trash'`, `at:'@you#2'` (2nd "you").

`narrate.py` takes a story folder as its first argument: `python narrate.py ../reddit-story-sister-christmas`.
