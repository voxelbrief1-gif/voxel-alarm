"""Dec 24: made-up A.I. hosts (VoxelBrief + Playnox), one image per call, GitHub runner CPU.
Model RealVisXL V5.0 Lightning (SDXL, CreativeML OpenRAIL++-M: outputs OK for commercial use), 6 steps, CFG 1.5.
Same host = same seed + same face text, only the expression words change.
  python avatar/gen_hosts.py <job>   job = <host>_<seed>_<expr> or bg_christmas  -> out/<job>.png"""
import sys, os, json, time, torch
from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
from huggingface_hub import snapshot_download
C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hosts_2026-12-24.json")))
job = sys.argv[1]
if job == C["bg"]["id"]:
    b = C["bg"]; prompt, neg, seed, w, h = b["prompt"], b["negative"], b["seed"], b["w"], b["h"]
else:
    hid, seed, ex = job.split("_"); host = [x for x in C["hosts"] if x["id"] == hid][0]; seed = int(seed)
    prompt = C["template"].format(face=host["face"], expr=C["expr"][ex]); neg = C["negative"]; w, h = C["w"], C["h"]
torch.set_num_threads(os.cpu_count())
p = snapshot_download("SG161222/RealVisXL_V5.0_Lightning", allow_patterns=["*.json", "*.txt", "*/*fp16*.safetensors", "tokenizer*/*", "scheduler/*"])
pipe = StableDiffusionXLPipeline.from_pretrained(p, torch_dtype=torch.float32, variant="fp16")
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, algorithm_type="sde-dpmsolver++", use_karras_sigmas=True)
pipe.enable_attention_slicing(); pipe.enable_vae_tiling()
print("tokens:", len(pipe.tokenizer(prompt).input_ids))
t = time.time()
im = pipe(prompt, negative_prompt=neg, width=w, height=h, num_inference_steps=6, guidance_scale=C.get("cfg", 1.5) if job != C["bg"]["id"] else 1.5,
          generator=torch.Generator("cpu").manual_seed(seed)).images[0]
if job != C["bg"]["id"]:
    from PIL import ImageFilter
    im = im.resize((C["final"]["w"], C["final"]["h"]), 1).filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
os.makedirs("out", exist_ok=True); im.save("out/%s.png" % job); print(job, "%.0f s" % (time.time() - t))
