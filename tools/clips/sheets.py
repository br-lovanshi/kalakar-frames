import subprocess, sys, cv2, numpy as np
from pathlib import Path
O = Path("D:/contentCreation/Claude/output")
SRC = {"art": (O/"kalakar-frames/abhivyakti/Abhivyakti_Cinematic_Art_4K.mp4", 2),
       "stage": (O/"kalakar-frames/abhivyakti/Abhivyakti_Cinematic_Stage_4K.mp4", 2),
       "vibe": (O/"kalakar-frames/abhivyakti/Abhivyakti_Cinematic_Vibe_4K.mp4", 2),
       "marathon": (O/"kalakar-frames/reels/12_Cinematic_Marathon_Morning_NoText_4K.mp4", 2.5),
       "circus": (O/"kalakar-frames/The_Great_Golden_Circus_v5_16x9.mp4", 5),
       "sweet": (O/"sweetscoop/story/SweetScoop_OurStory_v10_16x9.mp4", 4)}
for k in sys.argv[1:] or SRC:
    f, step = SRC[k]
    dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(f)],capture_output=True,text=True).stdout)
    tiles=[]; t=0.5
    while t < dur - 0.5:
        r = subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.2f}","-i",str(f),"-frames:v","1","-vf","scale=-2:150","-f","image2pipe","-vcodec","mjpeg","-"],capture_output=True).stdout
        im = cv2.imdecode(np.frombuffer(r,np.uint8),1)
        if im is not None:
            im = cv2.resize(im,(int(im.shape[1]*150/im.shape[0]),150)); w=im.shape[1]
            tile=np.full((168,w,3),255,np.uint8); tile[:150]=im
            cv2.putText(tile,f"{t:.0f}",(3,165),cv2.FONT_HERSHEY_SIMPLEX,0.45,(0,0,200),1); tiles.append(tile)
        t+=step
    W=max(x.shape[1] for x in tiles); tiles=[cv2.copyMakeBorder(x,0,0,0,W-x.shape[1],cv2.BORDER_CONSTANT,value=(255,255,255)) for x in tiles]
    n=int(1400//W) or 1
    while len(tiles)%n: tiles.append(np.full_like(tiles[0],255))
    cv2.imwrite(f"sheet_{k}.jpg",np.vstack([np.hstack(tiles[i:i+n]) for i in range(0,len(tiles),n)]),[cv2.IMWRITE_JPEG_QUALITY,70])
    print(k, round(dur,1), len(tiles))
