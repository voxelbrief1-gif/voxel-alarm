"""rclone copyto pairs from the job file: {"copy":[[src,dst],..]}"""
import sys, json, subprocess
for a, b in json.load(open(sys.argv[1]))["copy"]: subprocess.run(["rclone", "copyto", a, b, "-q"], check=True); print("COPIED", subprocess.run(["rclone", "lsf", "--format", "sp", b], capture_output=True, text=True).stdout.strip())
