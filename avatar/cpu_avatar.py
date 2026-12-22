"""Dec 22: made-up A.I. host avatars on a GitHub runner CPU (free GPUs were not available). One avatar per job.
Model RealVisXL V5.0 Lightning (SDXL, CreativeML OpenRAIL++-M: outputs OK for commercial use), 6 steps.
  python avatar/cpu_avatar.py <avatar_id> -> avatar_out/<id>_<pose>.png"""
import sys, os, json, time, torch
from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
from huggingface_hub import snapshot_download
cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "avatars.json")))
a = [x for x in cfg["avatars"] if x["id"] == sys.argv[1]][0]
NEG = ("cartoon, anime, 3d render, painting, illustration, deformed, disfigured, extra fingers, bad hands, "
       "blurry, lowres, watermark, text, logo, oversaturated, plastic skin")
torch.set_num_threads(os.cpu_count())
p = snapshot_download("SG161222/RealVisXL_V5.0_Lightning", allow_patterns=["*.json", "*.txt", "*/*fp16*.safetensors",
                      "tokenizer*/*", "scheduler/*"])
pipe = StableDiffusionXLPipeline.from_pretrained(p, torch_dtype=torch.float32, variant="fp16")
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, algorithm_type="sde-dpmsolver++",
                                                         use_karras_sigmas=True)
pipe.enable_attention_slicing(); pipe.enable_vae_tiling()   # runner RAM is 16 GB
os.makedirs("avatar_out", exist_ok=True)
for pose in cfg["poses"]:
    t = time.time()
    im = pipe(pose["prompt"].replace("{face}", a["face"]), negative_prompt=NEG, width=pose["w"], height=pose["h"],
              num_inference_steps=6, guidance_scale=1.5, generator=torch.Generator("cpu").manual_seed(a["seed"])).images[0]
    im.save("avatar_out/%s_%s.png" % (a["id"], pose["id"])); print(pose["id"], "%.0f s" % (time.time() - t), flush=True)
