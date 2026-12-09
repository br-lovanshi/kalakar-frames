import subprocess,cv2,numpy as np,glob,os
rows=[]
for f in sorted(glob.glob("public/media/clips/*.mp4")):
    fr=[]
    d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
    for t in (0.1,d/2,d-0.3):
        r=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",f,"-frames:v","1","-vf","scale=-2:110","-f","image2pipe","-vcodec","mjpeg","-"],capture_output=True).stdout
        im=cv2.imdecode(np.frombuffer(r,np.uint8),1)
        if im is None: im=np.zeros((110,62,3),np.uint8)
        fr.append(cv2.resize(im,(196,110)))
    row=np.hstack(fr); cv2.putText(row,os.path.basename(f)[:-4],(4,14),cv2.FONT_HERSHEY_SIMPLEX,0.45,(0,255,255),1); rows.append(row)
half=(len(rows)+1)//2; rows+=[np.zeros_like(rows[0])]*(2*half-len(rows))
cv2.imwrite("tools/clips/check.jpg",np.hstack([np.vstack(rows[:half]),np.vstack(rows[half:])]))
