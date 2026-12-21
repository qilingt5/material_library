import json,sys
from PIL import Image, ImageDraw, ImageFont
SC="/tmp/claude-0/s/924189800458/scratchpad"; st=SC+"/"+(sys.argv[3] if len(sys.argv)>3 else "stage")
meta=json.load(open(st+"/meta.json")); a=int(sys.argv[1]); n=int(sys.argv[2]); b=meta[a:a+n]
cols=5; cw,ch=320,240; rows=(len(b)+cols-1)//cols
S=Image.new("RGB",(cols*cw,rows*ch),(30,30,30)); font=ImageFont.load_default(size=26); d=ImageDraw.Draw(S)
for i,m in enumerate(b):
    im=Image.open(f"{st}/{m['idx']:03d}.jpg"); im.thumbnail((cw-6,ch-6))
    x=(i%cols)*cw+3+(cw-6-im.width)//2; y=(i//cols)*ch+3+(ch-6-im.height)//2
    S.paste(im,(x,y)); d.rectangle([x,y,x+60,y+32],fill=(0,0,0)); d.text((x+4,y+2),str(m["idx"]),fill=(255,255,0),font=font)
S.save(SC+"/sheet.jpg",quality=85)
for m in b: print(m["idx"],m["unit"],m["person"],"|",m["title"][:60],"|",(m["date"] or [""])[0][:12],"|",(m["type"] or [""])[0][:14],"|",", ".join(m["artist"])[:30])
