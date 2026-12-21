"""Download the curated Met artwork selection into assets/art/<movement>/ (CC0) and append manifest records.
usage: art_download.py selection.json"""
import json, os, re, sys, hashlib, io
import met
from PIL import Image
ROOT="/home/user/material_library/assets"; MANI=ROOT+"/manifest.jsonl"
MOVE={
 "Vincent van Gogh":"post-impressionism","Paul Cézanne":"post-impressionism","Georges Seurat":"post-impressionism",
 "Paul Gauguin":"post-impressionism","Henri de Toulouse-Lautrec":"post-impressionism","Henri Rousseau":"post-impressionism",
 "Odilon Redon":"symbolism","Gustav Klimt":"symbolism","Ferdinand Hodler":"symbolism","Albert Pinkham Ryder":"symbolism",
 "Vilhelm Hammershøi":"symbolism",
 "Camille Pissarro":"impressionism","Pierre-Auguste Renoir":"impressionism","Edgar Degas":"impressionism","Édouard Manet":"impressionism",
 "Alfred Sisley":"impressionism","Gustave Caillebotte":"impressionism","Berthe Morisot":"impressionism","James McNeill Whistler":"impressionism",
 "John Singer Sargent":"impressionism","Winslow Homer":"american-landscape-and-realism","Albert Bierstadt":"american-landscape-and-realism",
 "Frederic Edwin Church":"american-landscape-and-realism","Thomas Cole":"american-landscape-and-realism","George Inness":"american-landscape-and-realism",
 "Frederic Remington":"american-landscape-and-realism",
 "John Constable":"romanticism","Caspar David Friedrich":"romanticism","Johan Christian Dahl":"romanticism","Eugène Delacroix":"romanticism",
 "Francisco Goya":"romanticism","Joseph Wright of Derby":"romanticism","Gustave Courbet":"realism","Jean-François Millet":"realism",
 "Katsushika Hokusai":"ukiyo-e","Utagawa Hiroshige":"ukiyo-e",
 "Claude Lorrain":"old-masters","Rembrandt":"old-masters","Johannes Vermeer":"old-masters","Pieter Bruegel":"old-masters","Canaletto":"old-masters",
 "Georges de La Tour":"old-masters","Aert van der Neer":"old-masters","Jacob van Ruisdael":"old-masters","Thomas Gainsborough":"old-masters",
 "Jacques-Louis David":"neoclassicism"}
sel=json.load(open(sys.argv[1]))
done={json.loads(l).get("object_id") for l in open(MANI)}
def slug(t): return re.sub(r"[^A-Za-z0-9]+","_",t).strip("_")[:70] or "object"
n=0
for o in sel:
    if o["objectID"] in done: continue
    url=o["primaryImage"] or o["primaryImageSmall"]
    r=met.get(url,stream=True,gap=0.3)
    if not r: print("skip",o["objectID"]); continue
    try:
        im=Image.open(io.BytesIO(r.content)).convert("RGB"); ow,oh=im.size
    except Exception: print("bad",o["objectID"]); continue
    if max(ow,oh)<900: print("small",o["objectID"],ow,oh); continue
    im.thumbnail((1800,1800)); w,h=im.size
    buf=io.BytesIO(); im.save(buf,"JPEG",quality=88,optimize=True); data=buf.getvalue()
    mv=MOVE.get(o["_artist"],"other")
    d=f"{ROOT}/art/{mv}"; os.makedirs(d,exist_ok=True)
    path=f"{d}/met_{o['objectID']}_{slug(o['title'])}.jpg"
    open(path,"wb").write(data)
    rec={"file":os.path.relpath(path,ROOT),"group":"art","subject":mv,"title":o["title"],
         "source_page":o["objectURL"],"source_file":url,"license":"CC0 1.0",
         "license_url":"https://creativecommons.org/publicdomain/zero/1.0/","author":o["artistDisplayName"],
         "credit":o.get("creditLine",""),"description":", ".join(x for x in [o["title"],o.get("objectDate"),o.get("medium")] if x)[:300],
         "orig_width":ow,"orig_height":oh,"width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
         "category":"The Met, "+o.get("department",""),"source":"The Metropolitan Museum of Art Open Access",
         "object_id":o["objectID"],"object_type":(o.get("classification") or o.get("objectName") or "").lower(),
         "culture":o.get("culture",""),"date_text":o.get("objectDate",""),"begin_year":o.get("objectBeginDate"),
         "end_year":o.get("objectEndDate"),"classification":o.get("classification",""),"medium":o.get("medium",""),
         "artist":o["artistDisplayName"],"artist_years":o.get("artistDisplayBio","")}
    with open(MANI,"a") as f: f.write(json.dumps(rec,ensure_ascii=False)+"\n")
    n+=1
    if n%25==0: print("downloaded",n,flush=True)
print("done",n)
