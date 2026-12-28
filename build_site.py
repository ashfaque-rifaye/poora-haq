"""Fills web/ with the sample pages and saved readings.  python build_site.py  uses Patram's saved answers; --key uses the answer key, and the app says so."""
import glob, json, os, shutil, sys
from datetime import date
from pathlib import Path
from PIL import Image
from poora_haq import extract as X
import copies
L = json.load(open("data/test/labels.json", encoding="utf8")); W = Path("web"); (W / "data").mkdir(exist_ok=True); key = "--key" in sys.argv
for i in L:
    d = W / "samples" / i; d.mkdir(parents=True, exist_ok=True); [shutil.copy(p, d) for p in glob.glob(f"data/test/{i}/*.jpg")]
    for p in glob.glob(f"data/test/{i}/*.jpg"):           # small copies for the practice wall
        im = Image.open(p); im.thumbnail((420, 420)); im.save(d / Path(p).name.replace("page_", "small_"), quality=72)
if key: from poora_haq.standin import StandIn; rd = copies.teach(StandIn())
else: from poora_haq.reader import Reader; rd = Reader(tag=os.environ.get("PATRAM_TAG", "patram15-bf16"), replay=True)
out = {i: X.read_bundle(rd, sorted(glob.glob(f"data/test/{i}/*.jpg"))) for i in L}
json.dump([dict(id=i, why=c["why"], asked=c["asked"], expect=c["expect"], amounts=c["amounts"], pages=len(c["docs"])) for i, c in L.items()], open(W / "data/families.json", "w", encoding="utf8"))
json.dump(dict(source=rd.tag, families=out), open(W / "data/readings.json", "w", encoding="utf8"), ensure_ascii=False, default=str, separators=(",", ":"))
(W / "samples/copies").mkdir(exist_ok=True); [shutil.copy(p, W / "samples/copies") for p in glob.glob("data/copies/*.jpg")]   # digital copies for families with a gap
json.dump(dict(source=rd.tag, copies=copies.read(rd)), open(W / "data/copies.json", "w", encoding="utf8"), ensure_ascii=False, default=str, separators=(",", ":"))
res = None if key else next(r for r in json.load(open("results/results_test.json")) if r["reader"] == rd.tag and r["variant"] == "full")
json.dump(res, open(W / "data/results.json", "w")); (W / "data/answers.json").unlink(missing_ok=True); print(len(out), "families from", rd.tag, "|", (W / "data/readings.json").stat().st_size // 1024, "KB")
