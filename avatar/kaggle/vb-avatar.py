# Dec 22: made-up A.I. host avatars on a free Kaggle T4 (Modal GPUs now need a payment method).
# Model RealVisXL V5.0 (SDXL, CreativeML OpenRAIL++-M: outputs OK for commercial use). Writes PNGs to /kaggle/working.
import subprocess, sys, json, os, time
subprocess.run([sys.executable, "-m", "pip", "-q", "install", "diffusers==0.31.0", "accelerate"], check=True)
import torch
from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
from huggingface_hub import snapshot_download
CFG = {"avatars": [{"id": "A_jake", "seed": 41027, "face": "a 28 year old white American man with short messy light-brown hair, light stubble, green eyes, slightly round friendly face, wearing a plain black hoodie with a black gaming headset around his neck"}, {"id": "B_marcus", "seed": 52814, "face": "a 30 year old Black American man with a short fade haircut, neatly trimmed short beard, warm brown eyes, wearing a dark olive bomber jacket over a white t-shirt"}, {"id": "C_maya", "seed": 63391, "face": "a 27 year old Latina American woman with dark brown wavy shoulder-length hair, brown eyes, small silver hoop earrings, wearing a plain black t-shirt with white over-ear headphones around her neck"}, {"id": "D_ryan", "seed": 74462, "face": "a 26 year old East Asian American man with black undercut hair, thin black rectangular glasses, clean shaven, wearing a heather grey hoodie"}], "poses": [{"id": "1_neutral", "w": 1024, "h": 1024, "prompt": "Realistic photo, head and shoulders portrait of {face}, friendly confident half smile, looking straight at the camera, soft studio light, plain dark charcoal background, sharp focus, natural skin texture, 85mm lens"}, {"id": "2_shocked", "w": 1344, "h": 768, "prompt": "Realistic YouTube thumbnail photo of {face}, extremely shocked expression, eyes wide open, mouth open, both hands on his or her head, face on the right side of the frame, dark gaming room behind with blurred purple and cyan neon lights, bright key light on the face, sharp focus, natural skin texture, empty space on the left"}, {"id": "3_curious", "w": 1344, "h": 768, "prompt": "Realistic YouTube thumbnail photo of {face}, curious suspicious expression with one eyebrow raised, pointing to the left side of the frame, face on the right side of the frame, dark gaming room behind with blurred red and orange lights, bright key light on the face, sharp focus, natural skin texture, empty space on the left"}]}
NEG = ("cartoon, anime, 3d render, painting, illustration, deformed, disfigured, extra fingers, bad hands, "
       "blurry, lowres, watermark, text, logo, oversaturated, plastic skin")
t0 = time.time()
p = snapshot_download("SG161222/RealVisXL_V5.0", allow_patterns=["*.json", "*.txt", "*/*fp16*.safetensors", "tokenizer*/*", "scheduler/*"])
pipe = StableDiffusionXLPipeline.from_pretrained(p, torch_dtype=torch.float16, variant="fp16").to("cuda")
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
n = 0
for a in CFG["avatars"]:
    for pose in CFG["poses"]:
        im = pipe(pose["prompt"].replace("{face}", a["face"]), negative_prompt=NEG, width=pose["w"], height=pose["h"],
                  num_inference_steps=30, guidance_scale=5.0, generator=torch.Generator("cuda").manual_seed(a["seed"])).images[0]
        im.save("/kaggle/working/%s_%s.png" % (a["id"], pose["id"])); n += 1
open("/kaggle/working/summary.txt", "w").write("made %d images in %.1f min\n" % (n, (time.time() - t0) / 60))
print("made", n)
