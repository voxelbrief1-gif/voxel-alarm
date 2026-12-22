"""Dec 22: made-up A.I. host avatars for thumbnail tests, on Modal's free T4 (free plan allows T4 only).
Model: RealVisXL V5.0 (SDXL, CreativeML OpenRAIL++-M: outputs OK for commercial use). Same seed + same face
description per avatar = same face again. Prompts/seeds in avatar/avatars.json.
  modal run avatar/avatar_flux.py  -> writes avatar_out/*.png"""
import os, json, io, modal
HERE = os.path.dirname(os.path.abspath(__file__))
app = modal.App("vb-avatar")
vol = modal.Volume.from_name("vb-store", create_if_missing=True)
img = (modal.Image.debian_slim(python_version="3.11")
       .pip_install("torch==2.5.1", "diffusers==0.31.0", "transformers==4.46.3", "accelerate", "safetensors",
                    "huggingface_hub[hf_transfer]")
       .env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "HF_HOME": "/vb/hf"}))
NEG = ("cartoon, anime, 3d render, painting, illustration, deformed, disfigured, extra fingers, bad hands, "
       "blurry, lowres, watermark, text, logo, oversaturated, plastic skin")

@app.function(gpu="T4", image=img, volumes={"/vb": vol}, timeout=3600)
def gen(jobs: list) -> dict:
    import torch
    from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
    from huggingface_hub import snapshot_download
    p = snapshot_download("SG161222/RealVisXL_V5.0", allow_patterns=["*.json", "*.txt", "*/*fp16*.safetensors",
                          "tokenizer*/*", "scheduler/*"])
    vol.commit()
    pipe = StableDiffusionXLPipeline.from_pretrained(p, torch_dtype=torch.float16, variant="fp16").to("cuda")
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
    out = {}
    for j in jobs:
        im = pipe(j["prompt"], negative_prompt=NEG, width=j["w"], height=j["h"], num_inference_steps=30,
                  guidance_scale=5.0, generator=torch.Generator("cuda").manual_seed(j["seed"])).images[0]
        b = io.BytesIO(); im.save(b, "PNG"); out[j["name"]] = b.getvalue()
    return out

@app.local_entrypoint()
def main():
    cfg = json.load(open(os.path.join(HERE, "avatars.json")))
    jobs = []
    for a in cfg["avatars"]:
        for pose in cfg["poses"]:
            jobs.append({"name": "%s_%s" % (a["id"], pose["id"]), "seed": a["seed"], "w": pose["w"], "h": pose["h"],
                         "prompt": pose["prompt"].replace("{face}", a["face"])})
    res = gen.remote(jobs)
    os.makedirs("avatar_out", exist_ok=True)
    for k, v in res.items(): open("avatar_out/%s.png" % k, "wb").write(v)
    print("made", len(res))
