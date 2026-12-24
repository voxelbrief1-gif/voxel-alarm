"""Which step of our sound chain makes a good read sound machine-made? python chain_test.py <dir with gNNN.flac> <out dir> : writes one folder per variant"""
import sys,os,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
D,O=sys.argv[1],sys.argv[2]; I=[0,3,5,14,22,31,38,45,52,57,63,71,76,87,96,104,110,118,125,132]
EQ='highpass=f=70,equalizer=f=210:t=q:w=1:g=1.2,equalizer=f=4200:t=q:w=1.1:g=1.8'; CP='acompressor=threshold=-20dB:ratio=2.4:attack=8:release=120'
V={'raw':'anull','rubber107':'rubberband=tempo=1.07:pitchq=quality:formant=preserved','atempo107':'atempo=1.07','eq':EQ,'eq_comp':EQ+','+CP,'up48':'aresample=48000'}
def room(x,sr):
    r=np.zeros_like(x)
    for ms,g in((7.3,.050),(11.9,.042),(17.1,.034),(24.7,.026),(33.3,.018)): k=int(ms*sr/1000); r[k:]+=x[:-k]*g
    return x+sosfilt(butter(2,[180,5200],'band',fs=sr,output='sos'),r)
for v,f in V.items():
    os.makedirs(f'{O}/{v}',exist_ok=True)
    for i in I: subprocess.run(['ffmpeg','-v','error','-y','-i',f'{D}/g{i:03d}.flac','-af',f,f'{O}/{v}/g{i:03d}.wav'],check=True)
os.makedirs(f'{O}/room',exist_ok=True); os.makedirs(f'{O}/mp3',exist_ok=True)
for i in I:
    x,sr=sf.read(f'{D}/g{i:03d}.flac'); sf.write(f'{O}/room/g{i:03d}.wav',room(x,sr),sr)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{D}/g{i:03d}.flac','-ar','32000','-b:a','72k',f'{O}/m.mp3'],check=True); subprocess.run(['ffmpeg','-v','error','-y','-i',f'{O}/m.mp3',f'{O}/mp3/g{i:03d}.wav'],check=True)
