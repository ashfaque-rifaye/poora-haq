# The GPU run: one hour
One AMD MI300X, started only through GPU-Guard, after a yes for that run. Commands run from `project/`; `IP` is the machine's address.

| Minute | Step | Command |
|---|---|---|
| before | Credit, then a dry run | `gpu_guard.py balance`, then `start --hours 1 ...` without `--go` |
| 0 | Start | the same line with `--go` |
| 5 | Copy the code over (no `.env`, no website) | `bash gpu/pc.sh push IP` |
| 6 | Install, download Patram and the public receipts | `bash gpu/pc.sh ssh IP "bash gpu/remote.sh setup"` |
| 14 | Speed and a sanity check on the 6 practice families. **Change prompts only here** | `... "bash gpu/remote.sh smoke"` |
| 20 | All 40 families, then 100 public receipts | `... "bash gpu/remote.sh run bf16 6 22"` |
| 43 | Smaller 4-bit version: speed, then the first 12 families | `... "bash gpu/remote.sh smoke int4"`, `... "bash gpu/remote.sh run int4 4 7 12"` |
| every 10, and at 54 | Copy results back | `bash gpu/pc.sh pull IP` |
| 56 | Stop, then credit | `gpu_guard.py stop`, `gpu_guard.py balance` |

**What really happened (28 Dec 2026, 14:00 to 15:01 IST, $2.61):** the 40 families, the receipts and both speed tests finished. The worse-photo test and the 4-bit run on 12 families did not. Patram ran inside the machine's ready-made ROCm container (PyTorch 2.10, ROCm 7.2), started with `docker run -d --name haq --device /dev/kfd --device /dev/dri --ipc host --network host -v /root/haq:/root/haq -v /root/hf:/root/hf rocm sleep infinity`. It also needs `pip install einops`. `GPU-Guard` is a private helper that stops the machine on time; it is not in this repo.

The minutes above were the plan. If time runs short, drop the 4-bit step first, then the receipts. The 40 families come first.
