"""Transparent cutouts and die-cut stickers from the hip-hop object photos.
usage: hh_cutout.py isnet-general-use.onnx   (model: github.com/danielgatis/rembg releases v0.0.0)"""
import sys, json, os, numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter
ROOT="/home/user/material_library"; A=ROOT+"/assets"; K=A+"/hiphop_kit"
so=ort.SessionOptions(); so.intra_op_num_threads=4
S=ort.InferenceSession(sys.argv[1],so,providers=["CPUExecutionProvider"]); IN=S.get_inputs()[0].name
def matte(im):
    x=np.asarray(im.resize((1024,1024),Image.LANCZOS),np.float32)/255.0-0.5
    y=S.run(None,{IN:x.transpose(2,0,1)[None]})[0][0,0]
    y=(y-y.min())/(y.max()-y.min()+1e-6)
    y=np.clip((y-0.08)/0.84,0,1)
    return Image.fromarray((y*255).astype(np.uint8)).resize(im.size,Image.LANCZOS)
def sticker(cut):
    b=max(8,round(max(cut.size)*0.018)); pad=b*4
    base=Image.new("RGBA",(cut.width+pad*2,cut.height+pad*2),(0,0,0,0))
    a=Image.new("L",base.size,0); a.paste(cut.getchannel("A"),(pad,pad))
    hard=a.point(lambda v:255 if v>110 else 0)
    ring=hard.filter(ImageFilter.GaussianBlur(b*0.75)).point(lambda v:max(0,min(255,(v-14)*14)))
    sh=Image.new("L",base.size,0); sh.paste(ring,(int(b*0.8),int(b*1.2)))
    sh=sh.filter(ImageFilter.GaussianBlur(b*0.8)).point(lambda v:int(v*0.45))
    base.paste((0,0,0,255),(0,0),sh)
    white=Image.new("RGBA",base.size,(250,249,245,0)); white.putalpha(ring); base.alpha_composite(white)
    base.alpha_composite(cut,(pad,pad)); return base
# too little of the object survives segmentation, or it shows a replica weapon
SKIP=["si_98738600_1643398746524_0_dj_setup_turntable", "si_83611343_1664883616635_1_s1w_uniform_on_a_mannequin"]
ann=[json.loads(l) for l in open(A+"/annotations.jsonl")]
os.makedirs(K+"/cutouts",exist_ok=True); os.makedirs(K+"/stickers",exist_ok=True)
out=[]
for r in ann:
    form=r["class"].split("/")[-1]
    if not r["file"].startswith("hiphop/") or form not in("artifact-photograph","costume-photograph"): continue
    im=Image.open(A+"/"+r["file"]).convert("RGB")
    m=matte(im); box=m.point(lambda v:255 if v>24 else 0).getbbox()
    if not box: continue
    stem=os.path.splitext(os.path.basename(r["file"]))[0]
    if stem in SKIP: continue
    if stem.endswith("denim_bucket_hat"): box=(box[0],box[1],box[2],box[1]+int((box[3]-box[1])*0.76))
    cut=im.convert("RGBA"); cut.putalpha(m); cut=cut.crop(box); cut.thumbnail((1400,1400),Image.LANCZOS)
    stem=os.path.splitext(os.path.basename(r["file"]))[0]
    cut.save(f"{K}/cutouts/{stem}.webp",quality=90,method=4)
    sticker(cut).save(f"{K}/stickers/{stem}.webp",quality=90,method=4)
    out.append(dict(stem=stem,source=r["file"],subject=r["subject"],score=r["score"],category=r["class"].split("/")[1],
        coverage=round(float((np.asarray(cut.getchannel("A"))>128).mean()),3)))
json.dump(out,open(K+"/.cutouts.json","w"),indent=0); print("cutouts",len(out))
