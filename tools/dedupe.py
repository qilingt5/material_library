"""Remove exact and near-duplicate images (dHash) from manifest/annotations/disk. usage: dedupe.py [--dry]"""
import json, os, sys
from PIL import Image
R="/home/user/material_library/assets"; dry="--dry" in sys.argv
rs=[json.loads(l) for l in open(R+"/manifest.jsonl")]
def dh(p):
    im=Image.open(R+"/"+p).convert("L").resize((9,8),Image.LANCZOS); px=list(im.getdata())
    return sum(1<<(i*8+j) for i in range(8) for j in range(8) if px[i*9+j]>px[i*9+j+1])
H=[]; drop=set()
for r in rs:
    h=dh(r["file"])
    for h2,r2 in H:
        if bin(h^h2).count("1")<=4 and r["group"]==r2["group"]:
            drop.add(r["file"]); print("dup",r["file"].split("/")[-1][:50],"~",r2["file"].split("/")[-1][:50]); break
    else: H.append((h,r))
print(len(drop),"duplicates")
if not dry and drop:
    open(R+"/manifest.jsonl","w").writelines(json.dumps(r,ensure_ascii=False)+"\n" for r in rs if r["file"] not in drop)
    if os.path.exists(R+"/annotations.jsonl"):
        a=[json.loads(l) for l in open(R+"/annotations.jsonl")]
        open(R+"/annotations.jsonl","w").writelines(json.dumps(x,ensure_ascii=False)+"\n" for x in a if x["file"] not in drop)
    for f in drop: os.remove(R+"/"+f)
