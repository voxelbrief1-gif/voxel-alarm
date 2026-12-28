# hearfinal.py FILE: transcript of the finished film's own sound (from the job folder)
import subprocess,sys,json,os
subprocess.run([sys.executable,'-m','pip','-q','install','faster-whisper'],check=True)
from faster_whisper import WhisperModel; import numpy as np
subprocess.run(['rclone','copyto','gdsafe:PX_build/%s/%s'%(os.environ['JOB'],sys.argv[1]),'v.mp4','-q'],check=True); W=WhisperModel('medium.en',device='cpu',compute_type='int8')
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','v.mp4','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,'f4').copy()
s=[[a.word.strip(),round(a.start,2),round(a.end,2),round(float(a.probability),2)] for q in W.transcribe(x,word_timestamps=True,language='en')[0] for a in q.words]
print('ID WORDS',' '.join(a[0] for a in s)); print('ID LOW',[a for a in s if a[3]<.4])
