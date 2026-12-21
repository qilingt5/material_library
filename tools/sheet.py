import json, sys, os
from PIL import Image, ImageDraw, ImageFont
A="/home/user/material_library/assets"
SC="/tmp/claude-0/s/924189800458/scratchpad"
N=int(sys.argv[1]) if len(sys.argv)>1 else 12
ann=set()
if os.path.exists(A+"/annotations.jsonl"):
    ann={json.loads(l)["file"] for l in open(A+"/annotations.jsonl")}
recs=[json.loads(l) for l in open(A+"/manifest.jsonl")]
recs=[r for r in recs if r["file"] not in ann]
recs.sort(key=lambda r:(r["group"],r["subject"],r["file"]))
batch=recs[:N]
if not batch: print("NONE LEFT"); sys.exit()
cols=5; cw,ch=320,240; rows=(len(batch)+cols-1)//cols
S=Image.new("RGB",(cols*cw,rows*ch),(30,30,30))
font=ImageFont.load_default(size=26)
for i,r in enumerate(batch):
    im=Image.open(A+"/"+r["file"]).convert("RGB"); im.thumbnail((cw-6,ch-6))
    x=(i%cols)*cw+3+(cw-6-im.width)//2; y=(i//cols)*ch+3+(ch-6-im.height)//2
    S.paste(im,(x,y)); d=ImageDraw.Draw(S)
    d.rectangle([x,y,x+40,y+32],fill=(0,0,0)); d.text((x+4,y+2),str(i+1),fill=(255,255,0),font=font)
S.save(SC+"/sheet.jpg",quality=85)
json.dump([r["file"] for r in batch],open(SC+"/batch.json","w"))
M=json.load(open(A+"/.metrics.json"))
print(f"remaining incl. this batch: {len(recs)}")
for i,r in enumerate(batch):
    mt=M.get(r["file"],{})
    print(f'{i+1}. {r["file"]} | {(r["title"][5:] if r["title"].startswith("File:") else r["title"])[:70]} | {r.get("date_text","")[:22]} {r.get("culture","")[:16]} {r.get("medium","")[:24]} | {r.get('description','')[:70] if r.get('gbif_key') else ''} | {r["orig_width"]}x{r["orig_height"]} sharp={mt.get("sharp_p90")} br={mt.get("brightness")} ')
