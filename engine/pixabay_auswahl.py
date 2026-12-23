"""Auswahlbogen: pixabay_auswahl.py <ausgabe.jpg> "suche 1" "suche 2" ...  Zeigt je Suche 8 Clips mit ID (H = Hochformat).
Lädt bewusst langsam und merkt sich Bilder in thumbs/, weil Pixabay sonst mit 429 sperrt. Immer nur EINEN Aufruf gleichzeitig starten."""
import sys, os, json, io, time, urllib.request, urllib.parse, urllib.error
from PIL import Image, ImageDraw, ImageFont
key = os.environ["PIXABAY_KEY"]; F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "thumbs"); os.makedirs(C, exist_ok=True)
def get(u):
    for _ in range(3):
        time.sleep(0.4)
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "reel-builder/1.0"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            w = int(e.headers.get("retry-after") or 60) + 3; print("Pixabay bremst, warte", w, "s", flush=True); time.sleep(w)
    sys.exit("Pixabay sperrt weiter, später noch mal versuchen")
def thumb(h):
    p = os.path.join(C, f'{h["id"]}.jpg')
    if not os.path.exists(p): b = get(h["videos"]["small"]["thumbnail"]); open(p, "wb").write(b)
    return Image.open(p).convert("RGB")
def row(q):
    u = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": key, "q": q, "video_type": "film", "safesearch": "true", "per_page": 30})
    hs = [h for h in json.loads(get(u))["hits"] if h["duration"] >= 4]
    hs.sort(key=lambda h: h["videos"]["large"]["height"] <= h["videos"]["large"]["width"]); hs = hs[:8]
    im = Image.new("RGB", (8 * 240, 200), "white"); d = ImageDraw.Draw(im); d.text((4, 2), q, font=F, fill="black")
    for i, h in enumerate(hs):
        t = thumb(h); t.thumbnail((234, 145)); im.paste(t, (i * 240, 25))
        v = h["videos"]["large"]; d.text((i * 240, 174), f'{h["id"]} {h["duration"]}s{" H" if v["height"] > v["width"] else ""}', font=F, fill="black")
    return im
rows = [row(q) for q in sys.argv[2:]]
o = Image.new("RGB", (1920, 200 * len(rows)))
for i, r in enumerate(rows): o.paste(r, (0, i * 200))
o.save(sys.argv[1]); print("fertig", sys.argv[1], flush=True)
