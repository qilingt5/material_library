"""Write assets/photo_kit/kit.json: every picture in the kit, what it is and how to use it. usage: python tools/photo_kit.py"""
import json, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import photo_scenes as SC, photo_overlays as OV
K=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"assets","photo_kit")
def size(f): return Image.open(os.path.join(K,f)).size
def entry(f,**k):
    if not os.path.exists(os.path.join(K,f)): print("missing",f); return None
    w,h=size(f); return {"file":f,**k,"width":w,"height":h}
def main():
    kit={"title":"Photography kit","license":"CC0-1.0","note":"Computer-made pictures: lighting, lens, stages and shadows are physically based 3D renders, overlays are drawn from numbers. None of them is a photograph.",
    "lighting":[entry(f"lighting/{k}.jpg",title=v[0],plan=f"plans/{k}.svg",use=v[5]) for k,v in SC.L.items()],
    "lens":[entry(k+".jpg",title=t) for k,(t,f) in SC.JOBS.items() if k.startswith("lens/")],
    "stages":[entry(f"stages/{k}.jpg",title=v[0]) for k,v in SC.STAGES.items()],
    "shadows":[entry(f"shadows/{k}.jpg",title=v[0],blend="multiply",strength=0.8) for k,v in SC.SHADOWS.items()],
    "overlays":[entry(f"overlays/{k}.jpg",title=t,blend=m,strength=s) for k,(t,m,s,f) in OV.JOBS.items()]}
    for k in ("lighting","lens","stages","shadows","overlays"): kit[k]=[e for e in kit[k] if e]
    b=os.path.join(K,"boards"); kit["boards"]=[entry(f"boards/{f}",title=f[:-4].replace("-"," ")) for f in sorted(os.listdir(b)) if f.endswith(".jpg")] if os.path.isdir(b) else []
    json.dump(kit,open(os.path.join(K,"kit.json"),"w"),indent=1,ensure_ascii=False); print({k:len(v) for k,v in kit.items() if isinstance(v,list)})
if __name__=="__main__": main()
