"""Pixabay-Clips je Szene holen und Film bauen.
Aufruf: pixabay_film.py <spec.json>
Jede Szene braucht "clips": [{"id": 37187, "x": 0.9, "ss": 0, "cue": "Wort"}, ...]
  id  = Pixabay-Video (aussuchen mit pixabay_auswahl.py)
  x   = Bildausschnitt bei Querformat, 0 links ... 1 rechts (Standard 0.5)
  ss  = Startsekunde im Clip (Standard 0)
  cue = Clip beginnt, wenn dieses Wort gesprochen wird; ohne cue gleichmäßig verteilt
Schlüssel aus Umgebungsvariable PIXABAY_KEY."""
import time, urllib.error, sys, os, json, subprocess, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
key = os.environ.get("PIXABAY_KEY") or sys.exit("PIXABAY_KEY fehlt")
specf = sys.argv[1]; spec = json.load(open(specf)); od = os.path.dirname(os.path.abspath(specf))
tim = json.load(open(os.path.join(od, "timing.json"))); fd = os.path.join(od, "film"); os.makedirs(fd, exist_ok=True)
cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "clips"); os.makedirs(cache, exist_ok=True)

def get(u):
    for _ in range(4):   # Pixabay sperrt bei zu vielen Abrufen mit 429 und sagt, wie lange
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "reel-builder/1.0"}), timeout=180).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            w = int(e.headers.get("retry-after") or 60) + 3; print("Pixabay bremst, warte", w, "s", flush=True); time.sleep(w)
    sys.exit("Pixabay sperrt weiter")

def fetch(i):
    f, m = os.path.join(cache, f"{i}.mp4"), os.path.join(cache, f"{i}.json")
    if not (os.path.exists(f) and os.path.exists(m)):
        h = json.loads(get("https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": key, "id": i})))["hits"][0]
        if not os.path.exists(f):
            v = h["videos"]["large"] if h["videos"]["large"]["url"] else h["videos"]["medium"]
            tmp = f"{f}.{os.getpid()}.tmp"; open(tmp, "wb").write(get(v["url"])); os.rename(tmp, f)
        json.dump({"user": h.get("user", "?"), "url": h.get("pageURL", "")}, open(m, "w"))
    h = json.load(open(m)); return f, f'Pixabay-Video {i} von {h["user"]} – {h["url"]}'

jobs, F = [], 30
for k, (sc, st) in enumerate(zip(spec["scenes"], tim["scenes"])):
    end = st["end"] + (0.5 if k == len(spec["scenes"]) - 1 else 0); cl = sc["clips"]; starts = []
    for j, c in enumerate(cl):
        t = st["start"] + (end - st["start"]) * j / len(cl)
        if c.get("cue"):
            m = [w[1] for w in st["words"] if c["cue"].lower() in w[0].lower()]
            if not m: sys.exit(f"Stichwort {c['cue']} fehlt in Szene {k}")
            t = m[0]
        starts.append(t)
    for c, a, b in zip(cl, starts, starts[1:] + [end]):
        jobs.append((k, c, round(b * F) - round(a * F)))   # ganze Bilder, damit nichts wegdriftet
ids = list(dict.fromkeys(j[1]["id"] for j in jobs))   # jeden Clip nur einmal laden
with ThreadPoolExecutor(2) as ex: src = dict(zip(ids, ex.map(fetch, ids)))
clips, credits = [], []
for n, (k, c, fr) in enumerate(jobs):
    raw, cr = src[c["id"]]; out = os.path.join(fd, f"s{n}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-ss", str(c.get("ss", 0)), "-i", raw, "-an",
                    "-vf", f"fps={F},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-1080)*{c.get('x', 0.5)}:(ih-1920)/2,setsar=1",
                    "-frames:v", str(fr), "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", out], check=True)
    clips.append(out); credits.append(f"Szene {k + 1}: {cr}")
open(os.path.join(od, spec["slug"] + "_quellen.txt"), "w").write("\n".join(credits) + "\n")
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_film.py"), specf] + clips, check=True)
print("\n".join(credits))
