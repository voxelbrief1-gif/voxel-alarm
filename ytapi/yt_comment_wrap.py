import os, sys, subprocess
sys.exit(subprocess.call([sys.executable, "yt_upload.py", "--comment", os.environ["VID"], os.environ["TXT"]]))
