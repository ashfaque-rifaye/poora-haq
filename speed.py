"""Speed and memory with one family at a time and nothing else on the GPU. Uses the DEV families and an empty cache, so every answer is really generated."""
import json, os, shutil, sys, time, statistics as st, torch
from poora_haq.reader import Reader
from evaluate import labels, pages, predict
q = os.environ.get("PATRAM_QUANT", "bf16"); shutil.rmtree(f"results/speed_raw/{q}", ignore_errors=True)
rd = Reader(cache="results/speed_raw", tag=q); ids = list(labels("dev")); rd.ask([pages("dev", ids[0])[0]], "What kind of document is this?", 20); rd.log.clear()
t = []; n = 0
for i in ids: s = time.time(); print(i, predict(rd, "dev", i, "full")[0], flush=True); t.append(time.time() - s); n += len(pages("dev", i))
tok = sum(x[1] for x in rd.log); r = dict(quant=q, gpu=torch.cuda.get_device_name(0), families=len(ids), pages=n, model_calls=len(rd.log), pages_per_minute=round(n / sum(t) * 60, 2), seconds_per_family_median=round(st.median(t), 1), seconds_per_family_max=round(max(t), 1),
    seconds_per_call_median=round(st.median(x[0] for x in rd.log), 2), tokens_per_second=round(tok / sum(x[0] for x in rd.log), 1), peak_memory_gb=round(torch.cuda.max_memory_allocated() / 1e9, 1), usd_per_1000_pages_at_2_59_an_hour=round(2.59 / (n / sum(t) * 3600) * 1000, 2))
json.dump(r, open(f"results/speed_{q}.json", "w"), indent=1); print(json.dumps(r, indent=1))
