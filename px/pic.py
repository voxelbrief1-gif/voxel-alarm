"""Photo-real backgrounds for our own thumbnails on Modal's free T4. Two open models, both fine for commercial use:
Z-Image-Turbo (Apache-2.0) and RealVisXL V5.0 (OpenRAIL++-M). Words are added later by script. Jobs: jobs/types/pics.json"""
import os, json, io, modal
app = modal.App("vb-pics"); vol = modal.Volume.from_name("vb-store", create_if_missing=True); HERE = os.path.dirname(os.path.abspath(__file__))
base = modal.Image.debian_slim(python_version="3.11").env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "HF_HOME": "/vb/hf"})
zi = base.pip_install("torch==2.7.1", "diffusers>=0.36.0", "transformers>=4.57", "accelerate", "safetensors", "sentencepiece", "huggingface_hub[hf_transfer]<1.0")
xl = base.pip_install("torch==2.5.1", "diffusers==0.31.0", "transformers==4.46.3", "accelerate", "safetensors", "huggingface_hub[hf_transfer]<1.0")
def png(im):
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()
@app.function(gpu="T4", image=zi, volumes={"/vb": vol}, timeout=2400, memory=40000)
def z(jobs):
    import torch; from diffusers import ZImagePipeline
    p = ZImagePipeline.from_pretrained("Tongyi-MAI/Z-Image-Turbo", torch_dtype=torch.bfloat16); vol.commit(); p.enable_model_cpu_offload(); p.vae.enable_tiling(); out = {}
    for j in jobs:
        for s in j["seeds"]:
            out[f"z_{j['name']}_{s}"] = png(p(prompt=j["prompt"], width=j["w"], height=j["h"], num_inference_steps=9, guidance_scale=0.0, generator=torch.Generator("cpu").manual_seed(s)).images[0]); print(j["name"], s, flush=True)
    return out
@app.function(gpu="T4", image=xl, volumes={"/vb": vol}, timeout=1800)
def x(jobs):
    import torch; from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler; from huggingface_hub import snapshot_download
    p = StableDiffusionXLPipeline.from_pretrained(snapshot_download("SG161222/RealVisXL_V5.0", allow_patterns=["*.json", "*.txt", "*/*fp16*.safetensors", "tokenizer*/*", "scheduler/*"]), torch_dtype=torch.float16, variant="fp16").to("cuda"); vol.commit()
    p.scheduler = DPMSolverMultistepScheduler.from_config(p.scheduler.config, use_karras_sigmas=True); out = {}
    for j in jobs:
        w, h = (1344, 768) if j["w"] > j["h"] else (768, 1344)
        for s in j["seeds"][:1]: out[f"x_{j['name']}_{s}"] = png(p(j["prompt"][:380], negative_prompt="cartoon, 3d render, painting, deformed, extra fingers, bad hands, blurry, lowres, watermark, text, logo, plastic skin", width=w, height=h, num_inference_steps=28, guidance_scale=5.0, generator=torch.Generator("cuda").manual_seed(s)).images[0])
    return out
@app.local_entrypoint()
def main():
    jobs = json.load(open(os.path.join(HERE, "../jobs/types/pics.json"))); os.makedirs("/tmp/fr", exist_ok=True); a, b = z.spawn(jobs), x.spawn(jobs)
    for n, f in (("x", b), ("z", a)):
        try:
            for k, v in f.get().items(): open(f"/tmp/fr/{k}.png", "wb").write(v); print("made", k, len(v))
        except Exception as e: print("FAILED", n, str(e)[:600])
