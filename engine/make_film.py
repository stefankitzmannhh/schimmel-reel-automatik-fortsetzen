"""Film-Modus: echte Videoclips als Hintergrund + eigene Stimme + Titel + Untertitel.
Aufruf: make_film.py <spec.json> <clip1.mp4> [clip2.mp4 ...]
Clips werden aneinandergehängt, auf 1080x1920 zugeschnitten, letztes Bild wird gehalten."""
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from make_reel import R, W, H, FPS, font, ease, wrap, posting_md

def bg_frames(clips, n):
    filt = "".join(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[v{i}];" for i in range(len(clips)))
    filt += "".join(f"[v{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=0,tpad=stop_mode=clone:stop_duration=30[o]"
    cmd = ["ffmpeg", "-loglevel", "error"] + sum([["-i", c] for c in clips], []) + ["-filter_complex", filt, "-map", "[o]", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    for _ in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield Image.frombytes("RGB", (W, H), b)
    p.stdout.close(); p.wait()

class F(R):
    def __init__(self, spec, tim):
        import make_reel
        make_reel.SERIES.setdefault("gruss", {"accent": (240, 195, 105), "text": (240, 195, 105), "on_accent": (28, 32, 38), "tag": "FROHE WEIHNACHTEN"})
        super().__init__({"number": "", **spec}, tim); self.TAG = self.TAG.rstrip(" #")
        g = np.zeros((H, W, 4), np.uint8)
        top = np.clip(1 - np.arange(620) / 620, 0, 1) ** 0.9 * 225
        g[:620, :, 3] = top[:, None].astype(np.uint8)
        self.grad = Image.fromarray(g, "RGBA")

    def ftitle(self, d, lines, lt):
        size = 84 if len(lines) <= 2 else 72; f = font("bl", size)
        while max(d.textlength(l[0], font=f) for l in lines) > 960: size -= 4; f = font("bl", size)
        for i, (txt, c) in enumerate(lines):
            a = ease((lt - i * 0.15) / 0.35); dy = (1 - a) * 30
            la = self.A if self.spec['series'] == 'gruss' else tuple(int(v + (255 - v) * 0.62) for v in self.A)
            col = (255, 255, 255) if c == "ink" else (la if c == "accent" else self.col(c))
            w = d.textlength(txt, font=f); x = (W - w) / 2; y = 260 + i * (size + 12) + dy
            d.text((x + 3, y + 4), txt, font=f, fill=(0, 0, 0, int(160 * a)))
            d.text((x, y), txt, font=f, fill=col + (int(255 * a),))

    def chunks(self, ws):
        # Untertitel: höchstens 4 Wörter, am Satzende trennen, kein einzelnes Wort übrig lassen
        out, sent = [], []
        for w in ws:
            sent.append(w)
            if w[0][-1] in ".?!:…" or w is ws[-1]:
                n = -(-len(sent) // 4); i = 0
                for j in range(n):
                    k = -(-(len(sent) - i) // (n - j)); out.append(sent[i:i + k]); i += k
                sent = []
        return out

    def caption(self, img, k, t):
        st = self.tim["scenes"][k]; cs = self.chunks(st["words"])
        for ci, c in enumerate(cs):
            a = c[0][1] if ci else st["start"]; b = cs[ci + 1][0][1] if ci + 1 < len(cs) else self.tim["end"] + 1
            if a <= t < b:
                d = ImageDraw.Draw(img, "RGBA"); f = font("b", 58); txt = " ".join(w[0] for w in c)
                ls = wrap(d, txt, f, 900)
                if len(ls) > 1: ls = wrap(d, txt, f, max(d.textlength(txt, font=f) * 0.72, max(d.textlength(w[0], font=f) for w in c)))
                for i, l in enumerate(ls):
                    w = d.textlength(l, font=f); x = (W - w) / 2; y = 1400 + i * 76
                    d.rounded_rectangle((x - 22, y - 10, x + w + 22, y + 70), 16, fill=(20, 22, 26, 235))
                    d.text((x, y), l, font=f, fill=(255, 255, 255, 255))
                return

    def fframe(self, bg, t):
        img = bg.convert("RGBA"); img.alpha_composite(self.grad); d = ImageDraw.Draw(img, "RGBA")
        self.header(d, t)
        for k, (sc, st) in enumerate(zip(self.spec["scenes"], self.tim["scenes"])):
            if st["start"] <= t < st["end"] or k == len(self.spec["scenes"]) - 1:
                self.ftitle(d, sc["title"], t - st["start"]); self.caption(img, k, t); break
        return img.convert("RGB")

if __name__ == "__main__":
    specf, clips = sys.argv[1], sys.argv[2:]
    spec = json.load(open(specf)); od = os.path.dirname(os.path.abspath(specf))
    tim = json.load(open(os.path.join(od, "timing.json"))); mp3 = os.path.join(od, "sprachspur.mp3")
    r = F(spec, tim); n = int(tim["end"] * FPS); out = os.path.join(od, spec["slug"] + "_film.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", mp3, "-af", "apad", "-t", str(tim["end"]), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-maxrate", "8M", "-bufsize", "16M", "-preset", "medium",
                          "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    stills = []
    mids = [ (s["start"] + s["end"]) / 2 for s in tim["scenes"]]
    for i, bg in enumerate(bg_frames(clips, n)):
        t = i / FPS; fr = r.fframe(bg, t); p.stdin.write(fr.tobytes())
        if any(abs(t - m) < 0.5 / FPS for m in mids): stills.append(fr.resize((360, 640)))
    p.stdin.close(); p.wait()
    sh = Image.new("RGB", (370 * len(stills), 640), "white")
    for i, im in enumerate(stills): sh.paste(im, (i * 370, 0))
    sh.save(os.path.join(od, "_vorschau_film.png")); posting_md(spec, os.path.join(od, spec["slug"] + "_posting.md"))
    print("fertig", out)
