"""Download review copies of the finance candidates from the Smithsonian open-access bucket and draw contact sheets.
usage: fin_stage.py cand.json stagedir"""
import sys, json, io, re, os, collections, requests, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
A="/home/user/material_library/assets"; C=json.load(open(sys.argv[1])); D=sys.argv[2]; os.makedirs(D,exist_ok=True)
have=open(A+"/manifest.jsonl").read()
DROP=re.compile(r"Nathaniel P|\(Mary\) Banks|Mary Theodosia|river ?bank|grassy bank|banks of|bank of a stream|stream bank|wooded bank|rocky bank|snow bank|cloud.?bank|canadian bank|american bank, n|great bank|east bank|opposite bank|bank near|seated on a bank|money cove|barrel vault|vault decor|overdoor|gothic vault|nave vault|decoration for a vault|foyer vault|coin de|coin coup|deux coins|plusieurs coins|le coin|mon \.\.\. coin|le plan est ceint|match safe|sterling silver|silver (tea|sugar|label|cream|tongs)|drapery study|for \"tribute|trade beads|turn and bank|indicator|inclinometer|aircraft|bond marine|leyden|muybridge|bracket|quoins|world trade center|camouflage|september 1|enslaved|slave|hired?|rouz|negro mart|heur et malheur|anthony wayne|cowpens|stony point|paulus hook|before boston|saratoga|eutaw|serapis|peace medal|libertas americana|diplomatic medal|factory (stamp|mark)|soap factory|laura bullion|preston bond|jeffrey banks|willi smith|patricia banks|tulsa|fraktur|arsenic|fireworks|raymond as|florence|baptista|nail, united|sioux|sha-k|burnside|grand review|patent model for sidesticks|travis|saloon|earhart|gargling|hunt's|on album page|stanton|perry treasury|scott treasury|clay treasury|webster treasury|franklin treasury|lincoln treasury|jackson treasury|jefferson treasury|washington treasury|toy mailbox$|letterpress|crown of hawaii|mary-lone|rincon hill|tooth powder|chandler and silver",re.I)
UD={"NPG":"npg","SAAM":"saam","CHNDM":"chsdm","NMAAHC":"nmaahc","NPM":"npm","NMAA":"fs","NMAH":"nmah","NASM":"nasm","HMSG":"hmsg"}
cap=collections.Counter(); pick=[]
def rank(r): return (r["unit"],r["title"],not r["date"])
for r in sorted(C,key=rank):
    if DROP.search(r["title"]) or r["unit"] in("NASM","HMSG"): continue
    if "Muybridge" in " ".join(r["sets"]): continue
    k=re.sub(r"[^a-z0-9]","",r["title"].lower())[:40]
    lim=5 if re.search("bank ?note|manilla|kissi|motif",r["title"],re.I) else (3 if r["unit"]=="NPG" else 2)
    if re.search("fire mark",r["title"],re.I): lim=1
    if r["media"][0].split("id=")[1] in have: continue
    cap[k]+=1
    if cap[k]<=lim: pick.append(r)
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
def key(r,i=0): return f"https://smithsonian-open-access.s3-us-west-2.amazonaws.com/media/{UD[r['unit']]}/{requests.utils.quote(r['media'][i].split('id=')[1])}.jpg"
def dl(n):
    r=pick[n]
    for i in range(len(r["media"])):
        try:
            x=S.get(key(r,i),timeout=90)
            if x.status_code!=200: continue
            im=Image.open(io.BytesIO(x.content)); w,h=im.size; im.draft("RGB",(1600,1600)); im=im.convert("RGB")
            im.thumbnail((1600,1600),Image.LANCZOS); im.save(f"{D}/{n:03d}.jpg",quality=87)
            r.update(orig_width=w,orig_height=h,img=key(r,i)); return n
        except Exception as e: err=e
    return None
if __name__=="__main__":
    with cf.ThreadPoolExecutor(8) as ex: ok=[n for n in ex.map(dl,range(len(pick))) if n is not None]
    json.dump({str(n):pick[n] for n in ok},open(D+"/index.json","w"),indent=1)
    print("staged",len(ok),"of",len(pick)); print("missing:",collections.Counter(pick[n]["unit"] for n in range(len(pick)) if n not in set(ok)))
    f=ImageFont.load_default(size=22); cols,rows,cw,ch=8,6,240,200
    for s in range(0,len(ok),cols*rows):
        T=Image.new("RGB",(cols*cw,rows*ch),(30,30,30)); d=ImageDraw.Draw(T)
        for i,n in enumerate(ok[s:s+cols*rows]):
            im=Image.open(f"{D}/{n:03d}.jpg"); im.thumbnail((cw-6,ch-6)); x,y=(i%cols)*cw+3,(i//cols)*ch+3
            T.paste(im,(x,y)); d.rectangle([x,y,x+42,y+26],fill=(0,0,0)); d.text((x+3,y),str(n),fill=(255,255,0),font=f)
        T.save(f"{D}/sheet_{s//(cols*rows):02d}.jpg",quality=85)
