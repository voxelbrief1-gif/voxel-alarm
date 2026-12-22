"""Dec 22: made-up A.I. host avatars for thumbnail tests. FLUX.1-schnell (Apache-2.0, outputs OK for commercial use)
on Modal. Same seed + same face description per avatar = same face again. Prompts/seeds in avatar/avatars.json.
  modal run avatar/avatar_flux.py  -> writes avatar_out/*.png"""
import os, json, io, modal
HERE = os.path.dirname(os.path.abspath(__file__))
app = modal.App("vb-avatar")
vol = modal.Volume.from_name("vb-store", create_if_missing=True)
img = (modal.Image.debian_slim(python_version="3.11")
       .pip_install("torch==2.5.1", "diffusers==0.31.0", "transformers==4.46.3", "accelerate", "sentencepiece",
                    "protobuf", "bitsandbytes==0.45.0", "huggingface_hub[hf_transfer]")
       .env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "HF_HOME": "/vb/hf"}))

@app.function(gpu=["A10G", "L4"], image=img, volumes={"/vb": vol}, timeout=3600, memory=32768)
def gen(jobs: list) -> dict:
    import torch
    from diffusers import FluxPipeline, FluxTransformer2DModel, BitsAndBytesConfig
    from huggingface_hub import snapshot_download
    p = snapshot_download("black-forest-labs/FLUX.1-schnell", ignore_patterns=["flux1-schnell.safetensors", "*.md"])
    vol.commit()
    q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16)
    tr = FluxTransformer2DModel.from_pretrained(p, subfolder="transformer", quantization_config=q, torch_dtype=torch.bfloat16)
    pipe = FluxPipeline.from_pretrained(p, transformer=tr, torch_dtype=torch.bfloat16)
    pipe.enable_model_cpu_offload()   # free-tier GPU (24 GB): 4-bit transformer, T5 moved in only to read the prompt
    out = {}
    for j in jobs:
        im = pipe(j["prompt"], width=j["w"], height=j["h"], num_inference_steps=4, guidance_scale=0.0,
                  max_sequence_length=256, generator=torch.Generator("cuda").manual_seed(j["seed"])).images[0]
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
