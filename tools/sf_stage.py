"""Download review copies of candidate figures and draw contact sheets.
usage: sf_stage.py all.json stagedir [per_type]   -> stagedir/NNN.jpg, index.json, sheet_XX.jpg"""
import sys, json, io, re, os, collections, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sf_scan import S, B
R=json.load(open(sys.argv[1])); D=sys.argv[2]; N=int(sys.argv[3]) if len(sys.argv)>3 else 14; os.makedirs(D,exist_ok=True)
OPEN=re.compile(r"creativecommons\.org/(licenses/by/|publicdomain/zero/)",re.I); CLOSED=re.compile(r"by-n[cd]|by-sa|noncommercial|non-commercial|no derivatives",re.I)
TOP=re.compile(r"^(eLife|Elife|Nature|Science|Nat |PLoS (Biol|Comput Biol|Genet|Med)|Genome|Sci Data|BMC Biol|Mol Syst|Lancet|Gigascience|Proc Biol|R Soc Open|J R Soc|Commun Biol)",re.I)
def panels(c): return len(set(re.findall(r"(?:^|[\s.;])\(?([A-Za-z])\)?[,.\s)]",c[:1500]))&set("abcdefghijklmnABCDEFGHIJKLMN"))
def rank(x): return (0 if TOP.search(x["citation"]) else 2)+min(panels(x["caption"]),12)*0.35+(0 if len(x["types"])<=2 else .5)
ok=[x for x in R if OPEN.search(x["license_text"]) and not CLOSED.search(x["license_text"]) and x["types"]]
by=collections.defaultdict(list)
for x in ok:
    for t in x["types"]: by[t].append(x)
pick=[]; used=set()
for t in sorted(by,key=lambda t:len(by[t])):   # rare chart types choose first
    k=0
    for x in sorted(by[t],key=rank):
        if k>=N: break
        if x["pmcid"] in used: continue
        used.add(x["pmcid"]); pick.append(x|{"stage_type":t}); k+=1
def dl(x):
    try:
        u=f"{B}/{x['pmcid']}.{x['version']}/{x['img']}"; r=S.get(u,timeout=40); r.raise_for_status(); im=Image.open(io.BytesIO(r.content)).convert("RGB")
        return (x|{"url":u,"w":im.width,"h":im.height},im) if max(im.size)>=650 and 0.4<im.width/im.height<3.6 else None
    except Exception: return None
I={}; cells=[]; n=0
with cf.ThreadPoolExecutor(24) as ex:
    for r in ex.map(dl,pick):
        if not r: continue
        x,im=r; im.save(f"{D}/{n:03d}.jpg",quality=92); I[n]=x; t=im.copy(); t.thumbnail((392,292)); cells.append((n,x["stage_type"],t)); n+=1
json.dump(I,open(D+"/index.json","w"),ensure_ascii=False,indent=1)
F=ImageFont.load_default(size=20)
for s in range(0,len(cells),20):
    C=Image.new("RGB",(2000,1280),(60,60,60)); d=ImageDraw.Draw(C)
    for i,(k,t,im) in enumerate(cells[s:s+20]):
        x,y=(i%5)*400,(i//5)*320; C.paste(im,(x+4+(392-im.width)//2,y+26)); d.text((x+6,y+1),f"{k} {t}",fill=(255,255,0),font=F)
    C.save(f"{D}/sheet_{s//20:02d}.jpg",quality=86)
print("eligible",len(ok),"staged",n)
