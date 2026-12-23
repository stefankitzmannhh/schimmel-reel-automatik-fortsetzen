"""Reel-Generator: spec.json -> Stimme (ElevenLabs) -> Video 1080x1920 mit Untertiteln."""
import json, math, os, sys, base64, random, subprocess, urllib.request
from PIL import Image, ImageDraw, ImageFont

VOICE_ID = "KQxHMtXxkbWBFKEx91PS"   # Klon "Stefan Kitzmann", Einstellung = Probe 4
VOICE_SETTINGS = {"stability": 0.7, "similarity_boost": 1.0, "style": 0.0, "use_speaker_boost": True}
W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts/opentype/inter/"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
BG = (244, 241, 234); INK = (28, 32, 38); GREY = (120, 120, 120)
RED = (205, 60, 45); OK = (43, 140, 80); COLD = (52, 120, 200); WARM = (220, 90, 50)
SERIES = {
    "schimmel": {"accent": (43, 110, 68), "text": (43, 110, 68), "on_accent": (255, 255, 255), "tag": "SCHIMMEL-TIPP"},
    "sicherheit": {"accent": (242, 183, 5), "text": (196, 120, 0), "on_accent": (28, 32, 38), "tag": "SICHERHEITS-TIPP"},
}
NAMED = {"ink": INK, "red": RED, "ok": OK, "cold": COLD, "warm": WARM, "grey": GREY}

_fc = {}
def font(w, s):
    k = (w, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + {"b": "Inter-ExtraBold.otf", "s": "Inter-SemiBold.otf", "m": "Inter-Medium.otf", "bl": "Inter-Black.otf"}[w], s)
    return _fc[k]

_ec = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _ec:
        f = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (160 * max(1, len(ch)), 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox()) if im.getbbox() else im
        r = size / max(im.size)
        _ec[k] = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    return _ec[k]

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def pop(t):
    t = max(0, min(1, t)); s = 1.70158
    return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2

def wrap(d, txt, f, maxw):
    lines, cur = [], ""
    for w_ in txt.split():
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

# ---------- Stimme ----------
def tts(spec, outdir):
    texts = [s["say"] for s in spec["scenes"]]
    body = json.dumps({"text": " ".join(texts), "model_id": "eleven_multilingual_v2", "language_code": "de",
                       "voice_settings": VOICE_SETTINGS}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps?output_format=mp3_44100_128",
                                 data=body, headers={"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    r = json.load(urllib.request.urlopen(req, timeout=180))
    mp3 = os.path.join(outdir, "sprachspur.mp3")
    open(mp3, "wb").write(base64.b64decode(r["audio_base64"]))
    al = r["alignment"]; ch = al["characters"]; st = al["character_start_times_seconds"]; en = al["character_end_times_seconds"]
    text = "".join(ch); words = []; i = 0
    while i < len(ch):
        if ch[i].isspace(): i += 1; continue
        j = i
        while j < len(ch) and not ch[j].isspace(): j += 1
        words.append([text[i:j], st[i], en[j - 1]]); i = j
    scenes = []; k = 0
    for s in texts:
        n = len(s.split()); ws = words[k:k + n]; k += n
        scenes.append({"start": ws[0][1], "words": ws})
    assert k == len(words), (k, len(words))
    scenes[0]["start"] = 0.0
    end = words[-1][2] + 1.8
    for a, b in zip(scenes, scenes[1:] + [{"start": end}]): a["end"] = b["start"]
    tim = {"end": end, "scenes": scenes}
    json.dump(tim, open(os.path.join(outdir, "timing.json"), "w"), ensure_ascii=False)
    return mp3, tim

def cue_time(sc_t, cue, after=0.0):
    """Zeitpunkt (szenenlokal), an dem das Stichwort gesprochen wird."""
    for w, s, e in sc_t["words"]:
        if s - sc_t["start"] >= after - 0.01 and cue.lower() in w.lower():
            return max(0.0, s - sc_t["start"])
    return after

# ---------- Zeichnen ----------
class R:
    def __init__(self, spec, tim):
        self.spec, self.tim = spec, tim
        se = SERIES[spec["series"]]; self.A, self.AT, self.ON, self.TAG = se["accent"], se["text"], se["on_accent"], f'{se["tag"]} #{spec["number"]}'
        self.cues = []
        for sc, st in zip(spec["scenes"], tim["scenes"]):
            items = sc.get("items") or sc.get("chips") or []
            times, last = [], 0.3
            for it in items:
                c = it.get("cue") if isinstance(it, dict) else None
                t = cue_time(st, c, last) if c else last + 0.9
                times.append(t); last = t + 0.05
            self.cues.append(times)

    def col(self, c):
        if c == "accent": return self.AT
        return NAMED.get(c, INK) if isinstance(c, str) else tuple(c)

    def header(self, d, t):
        f = font("b", 34); w = d.textlength(self.TAG, font=f)
        d.rounded_rectangle(((W - w) / 2 - 26, 150, (W + w) / 2 + 26, 214), 32, fill=self.A)
        d.text(((W - w) / 2, 162), self.TAG, font=f, fill=self.ON)
        d.rectangle((0, 0, W, 10), fill=(220, 215, 205)); d.rectangle((0, 0, int(W * t / self.tim["end"]), 10), fill=self.A)

    def title(self, d, lines, lt, y=290, size=None):
        n = len(lines)
        size = size or (100 if n <= 2 else 86 if n == 3 else 74)
        f = font("bl", size)
        while max(d.textlength(tx, font=f) for tx, _ in [(l[0], 0) for l in lines]) > 980:
            size -= 4; f = font("bl", size)
        for i, (txt, c) in enumerate(lines):
            a = ease((lt - i * 0.15) / 0.35); dy = (1 - a) * 40
            w = d.textlength(txt, font=f)
            d.text(((W - w) / 2, y + i * (size + 14) + dy), txt, font=f, fill=self.col(c) + (int(255 * a),))
        return y + n * (size + 14)

    def paste_emoji(self, img, ch, cx, cy, size, a=1.0):
        if a <= 0.02: return
        e = emoji(ch, max(4, int(size * a)))
        img.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))

    def caption(self, img, k, t):
        st = self.tim["scenes"][k]; ws = st["words"]
        chunks = [ws[i:i + 4] for i in range(0, len(ws), 4)]
        for ci, c in enumerate(chunks):
            cs = c[0][1] if ci > 0 else st["start"]
            ce = chunks[ci + 1][0][1] if ci + 1 < len(chunks) else st["end"]
            if cs <= t < ce:
                d = ImageDraw.Draw(img, "RGBA"); f = font("b", 58)
                for i, l in enumerate(wrap(d, " ".join(w[0] for w in c), f, 860)):
                    w = d.textlength(l, font=f); x = (W - w) / 2; y = 1400 + i * 76
                    d.rounded_rectangle((x - 22, y - 10, x + w + 22, y + 70), 16, fill=(20, 22, 26, 235))
                    d.text((x, y), l, font=f, fill=(255, 255, 255, 255))
                return

    # --- Szenentypen ---
    def s_emoji(self, img, d, sc, lt, dur, k):
        y = self.title(d, sc["title"], lt)
        cy = (y + 1300) / 2
        self.paste_emoji(img, sc["emoji"], W / 2, cy + 6 * math.sin(lt * 2.2), sc.get("size", 380), pop((lt - 0.3) / 0.5))
        if sc.get("stamp"):  # rotes X über dem Symbol
            a = pop((lt - sc.get("stamp_at", 1.2)) / 0.4)
            if a > 0:
                r = 170 * a
                d.line((W / 2 - r, cy - r, W / 2 + r, cy + r), fill=RED + (230,), width=34)
                d.line((W / 2 + r, cy - r, W / 2 - r, cy + r), fill=RED + (230,), width=34)
        if sc.get("note"):
            a = ease((lt - sc.get("note_at", 2.5)) / 0.5); f = font("s", 36)
            for i, l in enumerate(wrap(d, sc["note"], f, 900)):
                d.text(((W - d.textlength(l, font=f)) / 2, 1250 + i * 46), l, font=f, fill=INK + (int(255 * a),))

    def s_compare(self, img, d, sc, lt, dur, k):
        y = self.title(d, sc["title"], lt)
        cy = max(y + 260, 850)
        for side, (box, good) in enumerate(((sc["bad"], False), (sc["good"], True))):
            t0 = box.get("at", 0.4 if not good else 1.8)
            if box.get("cue"): t0 = cue_time(self.tim["scenes"][k], box["cue"])
            a = pop((lt - t0) / 0.45)
            if a <= 0: continue
            cx = W / 2 + (-235 if side == 0 else 235); bw, bh = 420 * a, 520 * a
            c = RED if not good else OK
            d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), 40, fill=(255, 255, 255), outline=c, width=8)
            if a > 0.7:
                self.paste_emoji(img, box["emoji"], cx, cy - 60, 230)
                f = font("b", 46); lines = wrap(d, box["label"], f, 380)
                for i, l in enumerate(lines):
                    d.text((cx - d.textlength(l, font=f) / 2, cy + 90 + i * 54), l, font=f, fill=INK)
                # Badge
                d.ellipse((cx - 50, cy - bh / 2 - 50, cx + 50, cy - bh / 2 + 50), fill=c)
                f2 = font("bl", 60); s = "✓" if good else "✗"
                fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
                d.text((cx - d.textlength(s, font=fb) / 2, cy - bh / 2 - 40), s, font=fb, fill=(255, 255, 255))

    def s_checklist(self, img, d, sc, lt, dur, k):
        y = self.title(d, sc["title"], lt)
        f = font("b", 50); fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 56)
        items = sc["items"]; y0 = max(y + 70, 640); gap = min(190, (1340 - y0) / max(1, len(items)))
        for i, it in enumerate(items):
            t0 = self.cues[k][i]; a = pop((lt - t0) / 0.4)
            if a <= 0: continue
            yy = y0 + i * gap; x = 90 + (1 - min(a, 1)) * 60
            d.rounded_rectangle((x, yy, W - 90, yy + gap - 30), 30, fill=(255, 255, 255, int(255 * min(a, 1))))
            d.ellipse((x + 26, yy + (gap - 30) / 2 - 42, x + 110, yy + (gap - 30) / 2 + 42), fill=self.A if not it.get("bad") else RED)
            s = "✗" if it.get("bad") else "✓"
            d.text((x + 68 - d.textlength(s, font=fb) / 2, yy + (gap - 30) / 2 - 34), s, font=fb, fill=self.ON if not it.get("bad") else (255, 255, 255))
            lines = wrap(d, it["text"], f, W - 90 - x - 160)
            ty = yy + (gap - 30) / 2 - len(lines) * 30
            for j, l in enumerate(lines):
                d.text((x + 140, ty + j * 60), l, font=f, fill=INK)

    def s_chips(self, img, d, sc, lt, dur, k):
        y = self.title(d, sc["title"], lt)
        if sc.get("emoji"):
            self.paste_emoji(img, sc["emoji"], W / 2, y + 190, 300, pop((lt - 0.2) / 0.5)); y += 400
        fc = font("b", 46); chips = sc["chips"]
        widths = [d.textlength(c["text"], font=fc) + 64 for c in chips]
        rows, cur, cw = [], [], 0
        for i, w_ in enumerate(widths):
            if cur and cw + w_ + 30 > 960: rows.append(cur); cur, cw = [], 0
            cur.append(i); cw += w_ + 30
        rows.append(cur)
        for ri, row in enumerate(rows):
            tw = sum(widths[i] for i in row) + 30 * (len(row) - 1); x = (W - tw) / 2
            for i in row:
                a = pop((lt - self.cues[k][i]) / 0.45)
                if a > 0:
                    cy2 = max(y + 60, 760) + ri * 110; h = 90 * a
                    d.rounded_rectangle((x, cy2 + (90 - h) / 2, x + widths[i], cy2 + (90 + h) / 2), 45, fill=self.A)
                    if a > 0.7: d.text((x + 32, cy2 + 16), chips[i]["text"], font=fc, fill=self.ON)
                x += widths[i] + 30

    def s_number(self, img, d, sc, lt, dur, k):
        y = self.title(d, sc["title"], lt)
        p = ease((lt - 0.3) / 1.6); v = sc["from"] + (sc["value"] - sc["from"]) * p
        s = (f"{v:.{sc.get('dec', 0)}f}").replace(".", ",") + sc.get("unit", "")
        f = font("bl", 230); cy = max(y + 120, 720)
        d.text(((W - d.textlength(s, font=f)) / 2, cy), s, font=f, fill=self.col(sc.get("color", "accent")))
        if sc.get("note"):
            a = ease((lt - 1.6) / 0.5); fn = font("s", 40)
            for i, l in enumerate(wrap(d, sc["note"], fn, 900)):
                d.text(((W - d.textlength(l, font=fn)) / 2, cy + 300 + i * 52), l, font=fn, fill=INK + (int(255 * a),))

    def s_gauge(self, img, d, sc, lt, dur, k):
        self.title(d, sc["title"], lt)
        cx, cy, r = W / 2, 1010, 280; lo, hi = sc["good"]
        for p in range(100):
            c = OK if lo <= p < hi else ((230, 160, 60) if lo - 10 <= p < hi + 10 else WARM)
            d.arc((cx - r, cy - r, cx + r, cy + r), 180 + p * 1.8, 180 + (p + 1) * 1.8 + 0.5, fill=c, width=60)
        f = font("s", 30)
        for v in (0, lo, hi, 100):
            a = math.radians(180 + v * 1.8); s = str(v)
            d.text((cx + (r + 50) * math.cos(a) - d.textlength(s, font=f) / 2, cy + (r + 50) * math.sin(a) - 18), s, font=f, fill=INK)
        v = 10 + (sc["value"] - 10) * ease((lt - 0.5) / 2.2) + (2 * math.sin(lt * 3) if lt > 2.7 else 0)
        a = math.radians(180 + v * 1.8)
        d.line((cx, cy, cx + (r - 50) * math.cos(a), cy + (r - 50) * math.sin(a)), fill=INK, width=14)
        d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=INK)
        f = font("bl", 80); s = f"{v:.0f} {sc.get('unit', '%')}"; d.text((W / 2 - d.textlength(s, font=f) / 2, 1060), s, font=f, fill=INK)

    def s_cta(self, img, d, sc, lt, dur, k):
        self.title(d, sc["title"], lt, y=420, size=88)
        a = pop((lt - 0.6) / 0.5)
        if a > 0:
            f = font("bl", 80); s = sc.get("button", "FOLGEN"); w = d.textlength(s, font=f)
            bw, bh = (w + 120) * a, 140 * a
            d.rounded_rectangle((W / 2 - bw / 2, 760 - bh / 2, W / 2 + bw / 2, 760 + bh / 2), 70, fill=self.A)
            if a > 0.8: d.text((W / 2 - w / 2, 712), s, font=f, fill=self.ON)
        f = font("s", 40); s = sc.get("sub", "Malermeister & Schimmelberater")
        al = ease((lt - 1.2) / 0.5); d.text((W / 2 - d.textlength(s, font=f) / 2, 900), s, font=f, fill=GREY + (int(255 * al),))

    def frame(self, t):
        img = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(img, "RGBA")
        self.header(d, t)
        for k, (sc, st) in enumerate(zip(self.spec["scenes"], self.tim["scenes"])):
            if st["start"] <= t < st["end"] or k == len(self.spec["scenes"]) - 1:
                getattr(self, "s_" + sc["type"])(img, d, sc, t - st["start"], st["end"] - st["start"], k)
                self.caption(img, k, t)
                break
        return img.convert("RGB")

def render(spec, tim, mp3, out):
    r = R(spec, tim); dur = tim["end"]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", mp3, "-af", "apad", "-t", str(dur), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium",
                          "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)): p.stdin.write(r.frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); return r

def posting_md(spec, out):
    s = f"# {spec['title']}\n\nGeplant für: {spec.get('date','')}\n\n## Caption\n\n{spec['caption']}\n\n## Hashtags\n\n{' '.join(spec['hashtags'])}\n\n## Zum Kopieren (Caption + Hashtags)\n\n```\n{spec['caption']}\n\n{' '.join(spec['hashtags'])}\n```\n\n## Gesprochener Text\n\n" + "\n".join(x["say"] for x in spec["scenes"]) + "\n"
    if spec.get("facts"): s += "\n## Faktencheck\n\n" + "\n".join("- " + f for f in spec["facts"]) + "\n"
    s += "\n**Beim Posten:** Schalter „KI-generierte Inhalte“ einschalten (KI-Stimme).\n"
    open(out, "w").write(s)

if __name__ == "__main__":
    specf = sys.argv[1]; spec = json.load(open(specf)); outdir = os.path.dirname(os.path.abspath(specf))
    if len(sys.argv) > 2 and sys.argv[2] == "--stills":
        tim = json.load(open(os.path.join(outdir, "timing.json"))); r = R(spec, tim)
        ims = [r.frame(sum((s["start"], s["end"])) / 2 + 0.6).resize((360, 640)) for s in tim["scenes"]]
        sheet = Image.new("RGB", (370 * len(ims), 640), "white")
        for i, im in enumerate(ims): sheet.paste(im, (i * 370, 0))
        sheet.save(os.path.join(outdir, "_vorschau.png")); sys.exit()
    tp = os.path.join(outdir, "timing.json"); mp = os.path.join(outdir, "sprachspur.mp3")
    said = " ".join(x["say"] for x in spec["scenes"]).split()
    old = json.load(open(tp)) if os.path.exists(tp) else None
    if old and os.path.exists(mp) and [w[0] for sc in old["scenes"] for w in sc["words"]] == said:
        tim = old
    else:
        mp, tim = tts(spec, outdir)
    name = spec["slug"]
    render(spec, tim, mp, os.path.join(outdir, f"{name}.mp4"))
    posting_md(spec, os.path.join(outdir, f"{name}_posting.md"))
    print("fertig", name, round(tim["end"], 1), "s")
