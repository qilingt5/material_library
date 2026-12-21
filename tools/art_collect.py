"""Collect Met public-domain paintings/prints by named artists (keyless). usage: art_collect.py out.jsonl"""
import json, sys, re, os
import met
ARTISTS=["Vincent van Gogh","Claude Monet","Paul Cézanne","Georges Seurat","Paul Gauguin","Camille Pissarro","Pierre-Auguste Renoir","Edgar Degas","Édouard Manet","Alfred Sisley","Henri Rousseau","J. M. W. Turner","John Constable","Caspar David Friedrich","Johan Christian Dahl","James McNeill Whistler","Winslow Homer","Albert Bierstadt","Frederic Edwin Church","Thomas Cole","Claude Lorrain","Rembrandt","Johannes Vermeer","Katsushika Hokusai","Utagawa Hiroshige","Gustave Courbet","Jean-François Millet","Odilon Redon","Henri Matisse","Paul Signac","John Singer Sargent","Gustav Klimt","Edvard Munch","Ferdinand Hodler","Giovanni Segantini","Vilhelm Hammershøi","Eugène Delacroix","Jean-Baptiste-Camille Corot","Gustave Caillebotte","Berthe Morisot","Mary Cassatt","Henri de Toulouse-Lautrec","Albert Pinkham Ryder","George Inness","Frederic Remington","Jacques-Louis David","Francisco Goya","Pieter Bruegel","Canaletto","Georges de La Tour","Joseph Wright of Derby","Aert van der Neer","Jacob van Ruisdael","Thomas Gainsborough"]
out=sys.argv[1]; have={}
if os.path.exists(out):
    for l in open(out): r=json.loads(l); have[r["objectID"]]=r
f=open(out,"a")
for a in ARTISTS:
    r=met.get(met.BASE+"/search",{"q":a,"artistOrCulture":"true","hasImages":"true","isPublicDomain":"true"})
    ids=(r.json().get("objectIDs") or []) if r else []
    last=a.split()[-1].lower()
    n=0
    for i in ids[:250]:
        if i in have: continue
        o=met.obj(i)
        if not o or not o.get("primaryImage"): continue
        if last not in (o.get("artistDisplayName") or "").lower(): continue
        if not re.search(r"paint|print|drawing|ukiyo|woodcut|pastel|watercolor",(o.get("classification") or "")+" "+(o.get("objectName") or ""),re.I): continue
        o["_artist"]=a; have[i]=o; f.write(json.dumps(o,ensure_ascii=False)+"\n"); f.flush(); n+=1
    print(a,len(ids),"kept",n,flush=True)
