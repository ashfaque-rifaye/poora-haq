"""Prints every result in the write-up from Patram's saved answers. No GPU, no internet.   python results.py"""
import json, subprocess, sys
def run(title, *a): print(f"\n\n##### {title}", flush=True); subprocess.run([sys.executable, *a], check=True)
run("1. Forty test families, 120 decisions: ours, without the checks, and Patram deciding alone", "evaluate.py")
run("2. Full size against 4-bit, on the 6 practice families", "evaluate.py", "--split", "dev", "--variants", "full", "--cache", "results/speed_raw")
run("3. Public benchmark: CORD v2 receipts", "benchmark.py")
print("\n\n##### 4. Speed, memory and cost, one family at a time")
for q in ("bf16", "int4"): print(json.dumps(json.load(open(f"results/speed_{q}.json")), indent=1))
