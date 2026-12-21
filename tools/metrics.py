import json, sys, os
import numpy as np
from PIL import Image, ImageFilter
A="/home/user/material_library/assets"
out=A+"/.metrics.json"
m=json.load(open(out)) if os.path.exists(out) else {}
for l in open(A+"/manifest.jsonl"):
    r=json.loads(l); f=r["file"]
    if f in m: continue
    try:
        im=Image.open(A+"/"+f).convert("L"); im.thumbnail((900,900))
        a=np.asarray(im,dtype=np.float32)
        lap=np.asarray(im.filter(ImageFilter.Kernel((3,3),[0,1,0,1,-4,1,0,1,0],1,128)),dtype=np.float32)-128
        # sharpness: use the upper-quartile of local laplacian energy (subject is often small vs blurred bokeh)
        h,w=lap.shape; bs=32
        blocks=[(lap[y:y+bs,x:x+bs]**2).mean() for y in range(0,h-bs,bs) for x in range(0,w-bs,bs)]
        m[f]={"sharp_p90":round(float(np.percentile(blocks,90)),1),"sharp_med":round(float(np.median(blocks)),1),
              "brightness":round(float(a.mean()),1),"contrast":round(float(a.std()),1),
              "clip_dark":round(float((a<8).mean()),3),"clip_bright":round(float((a>247).mean()),3)}
    except Exception as e: m[f]={"error":str(e)}
json.dump(m,open(out,"w"))
print(len(m))
