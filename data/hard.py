"""Makes worse photos of the first 12 test families: tilt, slant, shadow, dim light, soft focus, noise, heavy compression. Same truth, harder reading. Seeded, so it is the same every time.
  python data/hard.py        writes data/hard/ and copies the labels"""
import json, os, random
import numpy as np
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter
os.chdir(Path(__file__).parent); N = 12; L = dict(list(json.load(open("test/labels.json", encoding="utf8")).items())[:N])
def worse(im, r):
    w, h = im.size; im = im.rotate(r.uniform(-7, 7), Image.BICUBIC, expand=True, fillcolor=(70, 52, 40)); W, H = im.size; j = lambda: r.uniform(0, .06)
    q = [(0 - j() * W, 0 - j() * H), (0 - j() * W, H + j() * H), (W + j() * W, H + j() * H), (W + j() * W, 0 - j() * H)]; im = im.transform((W, H), Image.QUAD, sum(q, ()), Image.BICUBIC, fillcolor=(70, 52, 40))
    s = r.uniform(.62, .75); im = im.resize((int(W * s), int(H * s)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r.uniform(.6, 1.0)))
    a = np.asarray(im).astype(float); y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]; t = r.uniform(0, 6.28); g = (np.cos(t) * x / a.shape[1] + np.sin(t) * y / a.shape[0]); g = (g - g.min()) / (g.max() - g.min())
    a *= (r.uniform(.42, .58) + .5 * g)[..., None]; a += np.random.default_rng(r.randrange(10**6)).normal(0, r.uniform(7, 11), a.shape); return Image.fromarray(a.clip(0, 255).astype("uint8"))
for i in L:
    Path(f"hard/{i}").mkdir(parents=True, exist_ok=True)
    for f in sorted(Path(f"test/{i}").glob("page_*.jpg")): r = random.Random(f"{i}{f.name}"); worse(Image.open(f).convert("RGB"), r).save(f"hard/{i}/{f.name}", quality=r.randint(28, 42))
json.dump(L, open("hard/labels.json", "w", encoding="utf8"), ensure_ascii=False, indent=1); print(len(L), "families", len(list(Path("hard").glob("*/page_*.jpg"))), "pages")
