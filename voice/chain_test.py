"""Score the raw picked lines, and the same with our EQ chain at tempo 1.0 and 1.05: python chain_test.py <dir> <out dir> <variant>"""
import sys,os,glob,subprocess
D,O,v=sys.argv[1:4]; C='highpass=f=70,equalizer=f=210:t=q:w=1:g=1.2,equalizer=f=4200:t=q:w=1.1:g=1.8,acompressor=threshold=-18dB:ratio=2:attack=10:release=140'
F={'raw':'anull','t100':C,'t104':'atempo=1.04,'+C,'t108':'atempo=1.08,'+C}[v]; os.makedirs(O,exist_ok=True)
for f in sorted(glob.glob(D+'/g*.flac')): subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af',F,O+'/'+os.path.basename(f)[:-5]+'.wav'],check=True)
