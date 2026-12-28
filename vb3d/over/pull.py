# pull.py FOLDER...: copies small results to the Drive the connector can open, prints ID size name
import subprocess,sys,os,json
J='PX_build/%s/'%os.environ['JOB']
for d in sys.argv[1:]:
    subprocess.run(['rclone','copy','gdsafe:'+J+d,'vb2drive:BUILDS/_gd/'+J+d,'-q','--max-size','9500k'],check=True)
    for f in json.loads(subprocess.run(['rclone','lsjson','vb2drive:BUILDS/_gd/'+J+d],capture_output=True,text=True,check=True).stdout): print('ID',f['ID'],f['Size'],f['Name'])
