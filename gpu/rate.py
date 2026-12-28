"""How fast answers are arriving on the rented machine. python gpu/rate.py [version]"""
import glob, json, os, sys, time
F = sorted(glob.glob(f"results/raw/patram15-{(sys.argv + ['bf16'])[1]}/*.json"), key=os.path.getmtime); J = [(os.path.getmtime(f), json.load(open(f, encoding="utf8"))) for f in F]; now = time.time()
for w in (60, 180): r = [j for m, j in J if now - m < w]; print(f"last {w}s: {len(r)} answers, {sum(j['tokens'] for j in r) / w:.0f} tokens/s")
for m, j in J[-8:]: print(f"  {now - m:4.0f}s ago {j['tokens']:5d} tok {j['seconds']:6.1f}s {j['tokens'] / j['seconds']:5.1f} tok/s  {j['prompt'][:38]!r}")
S = [json.load(open(f, encoding="utf8")) for f in glob.glob("results/speed_raw/bf16/*.json")]; b = max(S, key=lambda j: j["tokens"]); print("alone, longest answer:", b["tokens"], "tok", b["seconds"], "s; all answers", sum(j["tokens"] for j in S), "tok", round(sum(j["seconds"] for j in S)), "s")
