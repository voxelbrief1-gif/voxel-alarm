"""Transcript of finished sound tracks (voice with music and effects): python gk_asr.py job.json out <shard>   job {"files":["x.mp3",..]}. Text goes to the private Drive, the log has counts only."""
import sys,os,json,subprocess,librosa
from faster_whisper import WhisperModel
J=os.environ["JOB"]; W=WhisperModel("small.en",device="cpu",compute_type="int8"); D=f"gdsafe:PX_build/{J}/"
for f in json.load(open(sys.argv[1]))["files"]:
    subprocess.run(["rclone","copyto",D+f,"x.mp3","-q"],check=True); w=[[a.word.strip(),round(a.start,2),round(a.end,2)] for s in W.transcribe(librosa.load("x.mp3",sr=16000)[0],word_timestamps=True,language="en")[0] for a in s.words]
    json.dump(w,open("t.json","w")); subprocess.run(["rclone","copyto","t.json",D+"pack/asr_"+f.split(".")[0]+".json","-q"]); print("ASR",f,len(w),"words",flush=True)
