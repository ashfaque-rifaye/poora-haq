"""Asks Patram about page images. Two ways to run it: a vLLM-style server (PATRAM_URL) or Transformers in this process."""
import base64, hashlib, json, os, time
from pathlib import Path

class Reader:
    def __init__(self, cache="results/raw", tag=None, replay=False):
        self.url, self.model_id = os.environ.get("PATRAM_URL"), os.environ.get("PATRAM_MODEL", "bharatgenai/Patram1.5-7B")
        self.quant = os.environ.get("PATRAM_QUANT", "bf16")
        self.tag = tag or f"patram15-{self.quant}"
        self.dir, self.replay, self._m = Path(cache) / self.tag, replay, None
        self.dir.mkdir(parents=True, exist_ok=True)
        self.log = []                                     # (seconds, new_tokens) per real model call

    def ask(self, images, prompt, max_tokens=1500):
        """Every raw answer is saved, so results can be recomputed without a GPU (replay=True never calls the model)."""
        blobs = [i if isinstance(i, bytes) else Path(i).read_bytes() for i in images]
        key = hashlib.sha256(b"|".join(blobs) + prompt.encode() + str(max_tokens).encode()).hexdigest()[:24]
        f = self.dir / f"{key}.json"
        if f.exists(): return json.loads(f.read_text(encoding="utf8"))["answer"]
        if self.replay: raise RuntimeError(f"No saved answer {key} in {self.dir}. Run once with the model.")
        t = time.time(); text, n = (self._http if self.url else self._local)(blobs, prompt, max_tokens); s = time.time() - t
        self.log.append((s, n)); tmp = f.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(dict(prompt=prompt, answer=text, seconds=round(s, 3), tokens=n), ensure_ascii=False), encoding="utf8"); tmp.replace(f)
        return text

    def _http(self, blobs, prompt, max_tokens):
        import requests
        c = [{"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(b).decode()}} for b in blobs]
        r = requests.post(self.url.rstrip("/") + "/v1/chat/completions", timeout=600, json=dict(
            model=os.environ.get("PATRAM_NAME", "patram"), temperature=0, max_tokens=max_tokens, messages=[{"role": "user", "content": c + [{"type": "text", "text": prompt}]}]))
        r.raise_for_status(); j = r.json()
        return j["choices"][0]["message"]["content"].strip(), j.get("usage", {}).get("completion_tokens", 0)

    def _load(self):
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor
        kw = dict(trust_remote_code=True, token=os.environ.get("HF_TOKEN"))
        extra = dict(device_map="cuda:0")
        if self.quant in ("int4", "int8"):
            from transformers import BitsAndBytesConfig
            keep = ["lm_head", "vision_tower", "adapter"]
            extra["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_quant_type="nf4", llm_int8_skip_modules=keep) \
                if self.quant == "int4" else BitsAndBytesConfig(load_in_8bit=True, llm_int8_skip_modules=keep)
        self._p = AutoProcessor.from_pretrained(self.model_id, **kw)
        self._m = AutoModelForImageTextToText.from_pretrained(self.model_id, torch_dtype=torch.bfloat16, **extra, **kw).eval()

    def _local(self, blobs, prompt, max_tokens):
        import io, torch
        from PIL import Image
        if self._m is None: self._load()
        ims = [Image.open(io.BytesIO(b)).convert("RGB") for b in blobs]
        msg = [{"role": "user", "content": [{"type": "image"} for _ in ims] + [{"type": "text", "text": prompt}]}]
        text = self._p.tokenizer.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
        x = self._p(text=text, images=ims, return_tensors="pt").to(self._m.device)
        with torch.inference_mode(): y = self._m.generate(**x, max_new_tokens=max_tokens, do_sample=False)
        y = y[:, x["input_ids"].shape[1]:]
        return self._p.tokenizer.batch_decode(y, skip_special_tokens=True)[0].strip(), int(y.shape[1])
