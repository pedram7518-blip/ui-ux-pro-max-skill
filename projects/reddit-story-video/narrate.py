"""Generate per-scene narration with Kokoro (free, Apache-2.0, runs on CPU).

Reads story.json, writes audio/<id>.mp3 and narration.js (word start times
per caption word, so captions reveal in sync with the voice).

Setup (once):
    uv venv -p 3.12 .venv && source .venv/bin/activate
    uv pip install --extra-index-url https://download.pytorch.org/whl/cpu torch kokoro soundfile
    # plus espeak-ng (apt install espeak-ng / brew install espeak-ng) and ffmpeg
Run:
    python narrate.py                          # all scenes of this folder
    python narrate.py s06 s10                  # only some scenes (others kept from narration.js)
    python narrate.py ../reddit-story-sister-christmas   # another story folder (+ optional scene ids)
"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from kokoro import KPipeline

ARGS = sys.argv[1:]
HERE = os.path.abspath(ARGS.pop(0)) if ARGS and os.path.isdir(ARGS[0]) else os.path.dirname(os.path.abspath(__file__))
SR = 24000
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def word_times(words, spoken, chunks):
    """Start time (s) of each caption word, aligned on letters to Kokoro token timestamps."""
    letters, times = "", []
    for offset, toks in chunks:
        for t in toks:
            n = norm(t.text)
            if n and t.start_ts is not None:
                letters += n
                times += [offset + t.start_ts] * len(n)
    target = [norm(w) for w in spoken]
    if "".join(target) != letters:
        return None
    out, pos = [], 0
    for n in target:
        out.append(round(times[pos] if n and pos < len(times) else (out[-1] if out else 0), 3))
        pos += len(n)
    return out


def main():
    story = json.load(open(os.path.join(HERE, "story.json"), encoding="utf-8"))
    only = set(ARGS)
    out_js = os.path.join(HERE, "narration.js")
    data = {}
    if only and os.path.exists(out_js):
        data = json.loads(open(out_js, encoding="utf-8").read().split("=", 1)[1].rstrip(";\n "))
    pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    os.makedirs(os.path.join(HERE, "audio"), exist_ok=True)
    for sc in story["scenes"]:
        sid = sc["id"]
        if only and sid not in only:
            continue
        words = sc["caption"].split()
        rep = sc.get("replace", {})
        spoken = [rep.get(w, w) for w in words]
        text = sc.get("say") or " ".join(spoken)
        audio, chunks, off = [], [], 0.0
        for r in pipe(text, voice=sc.get("voice", story["voice"]), speed=sc.get("speed", story["speed"])):
            a = r.audio.numpy() if hasattr(r.audio, "numpy") else np.asarray(r.audio)
            chunks.append((off, r.tokens or []))
            audio.append(a)
            off += len(a) / SR
        audio = np.concatenate(audio)
        wav = os.path.join(HERE, "audio", sid + ".wav")
        sf.write(wav, audio, SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "96k",
                        os.path.join(HERE, "audio", sid + ".mp3")], check=True)
        os.remove(wav)
        t = word_times(words, spoken, chunks) if words else []
        if t is None:  # fall back to spreading words by length
            lens = np.cumsum([0] + [len(w) + 2 for w in words[:-1]])
            t = [round(float(x) / (lens[-1] + 1) * off * 0.95, 3) for x in lens]
            print(f"{sid}: timestamp alignment failed, using proportional timing")
        data[sid] = {"src": f"audio/{sid}.mp3", "dur": round(off, 3), "t": t}
        print(f"{sid}: {off:.1f}s, {len(t)} words")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write("window.NARRATION=" + json.dumps(data, ensure_ascii=False) + ";\n")


if __name__ == "__main__":
    main()
