"""Daily runner GPU lane (Dec 21): one Modal T4 job = voice + Short 1 + Short 2 + long, from the kit tar on the Modal
volume vb-store. Everything made earlier (clips, masks, voice lines, word timings, shot segments) stays on the volume under
runs/<day>/ and is never made again; a re-run resumes. Secret vb-kaggle (KAGGLE_API_TOKEN) pulls the private clip datasets.
  modal volume put vb-store kit.tar kits/<run>.tar
  modal run modal_build.py --run <run> --day <YYYY-MM-DD> [--clips owner/ds,owner/ds] [--only s1,long]
  modal volume get vb-store runs/<day>/shorts_out.zip . ; modal volume get vb-store runs/<day>/kaggle_summary.txt ."""
import os, subprocess, time, tarfile, shutil, modal
HERE = os.path.dirname(os.path.abspath(__file__))
app = modal.App("voxelbrief-daily")
vol = modal.Volume.from_name("vb-store", create_if_missing=True)
img = (modal.Image.debian_slim(python_version="3.11").apt_install("ffmpeg", "tesseract-ocr", "fonts-dejavu-core")
       .pip_install("kaggle", "imageio-ffmpeg", "opencv-python-headless", "faster-whisper", "rapidocr", "onnxruntime",
                    "scenedetect", "numpy<2", "pillow<13", "ipython")
       .add_local_file(os.path.join(HERE, "kaggle_shorts_runner.py"), "/root/runner.py"))

@app.function(gpu="T4", image=img, volumes={"/vb": vol}, timeout=3 * 3600, secrets=[modal.Secret.from_name("vb-kaggle")])
def build(run: str, day: str, clips: str = "", only: str = "") -> str:
    IN = "/vb/input/" + day; shutil.rmtree(IN, ignore_errors=True); os.makedirs(IN + "/kit")
    with tarfile.open("/vb/kits/%s.tar" % run) as tf: tf.extractall(IN + "/kit")
    for d in [c.strip() for c in clips.split(",") if c.strip()]:
        C = "/vb/clips/" + d.split("/")[-1]
        if not os.path.isdir(C):                              # downloaded once, kept on the volume
            subprocess.run(["kaggle", "datasets", "download", "-d", d, "-p", C, "--unzip", "-q"], check=True)
        os.symlink(C, IN + "/" + d.split("/")[-1])
    R = "/vb/runs/" + day; os.makedirs("/vb/runs", exist_ok=True)
    env = dict(os.environ, VB_KG_ROOT=R, VB_KG_INPUT=IN, VB_KG_KEEP="1", VB_KG_ONLY=only, VB_PAR="4")
    t0 = time.time()
    with open(R + ".log", "w") as lg:
        subprocess.run(["python", "-u", "/root/runner.py"], env=env, stdout=lg, stderr=subprocess.STDOUT)
    vol.commit()
    s = open(R + "/kaggle_summary.txt").read() if os.path.exists(R + "/kaggle_summary.txt") else "no summary\n"
    return s + "  TIME | modal job | %.1f min\n" % ((time.time() - t0) / 60)

@app.local_entrypoint()
def main(run: str, day: str, clips: str = "", only: str = ""):
    s = build.remote(run, day, clips, only); open("kaggle_summary.txt", "w").write(s); print(s.splitlines()[0] if s else "no summary")
