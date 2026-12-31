"""Add chosen Highsmith photographs to the library: files, manifest and annotations.
usage: photo_import.py KEEP.txt NOTES.txt LOC.json BIGDIR      KEEP: "category no no ..."; NOTES: "no|subject|features|tags|score". Safe to run again."""
import hashlib, io, json, os, re, sys
import numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A=os.path.join(ROOT,"assets")
CREDIT="Photographs in the Carol M. Highsmith Archive, Library of Congress, Prints and Photographs Division"
def edges(im):
    """width of a black film border on each side (left, top, right, bottom); 0 where the picture runs to the edge"""
    g=np.asarray(im.convert("L"),np.float32); h,w=g.shape; out=[]
    for a in (g.T,g,g.T[::-1],g[::-1]):
        n=0
        for row in a[:int(len(a)*0.05)]:
            if row.mean()<9 and np.percentile(row,97)<22: n+=1
            else: break
        cap=int(len(a)*0.05); jump=1<n<cap-6 and a[n+2:n+6].mean()-a[max(0,n-3):n].mean()>10 # a film edge ends suddenly; a dark subject does not
        out.append(n+3 if jump else 0)
    return out
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower().replace("'","")).strip("-")[:60].rstrip("-")
def main(keep,notes,loc,big):
    M=json.load(open(loc))["files"]; cat={x:l.split()[0] for l in open(keep) for x in l.split()[1:]}; N=[l.rstrip("\n").split("|") for l in open(notes) if l.strip()]
    man=[r for r in map(json.loads,open(A+"/manifest.jsonl")) if r["group"]!="photo"]; ann=[r for r in map(json.loads,open(A+"/annotations.jsonl")) if not r["file"].startswith("photo/")]; made=set(); trimmed=[]
    for no,subject,features,tags,score in N:
        src=f"{big}/{no}.jpg"
        if not os.path.exists(src[:-4]+".json"): print("no file yet",no,subject); continue
        m=M[no]; c=cat[no]; f=f"photo/{c}/{slug(subject)}_{no}.jpg"; p=f"{A}/{f}"; os.makedirs(os.path.dirname(p),exist_ok=True); data=open(src,"rb").read(); im=Image.open(io.BytesIO(data)); im.load(); im=im.convert("RGB"); l,t,r,b=edges(im); crop=max(l,t,r,b)>0
        if crop: im=im.crop((l,t,im.width-r,im.height-b)); q=io.BytesIO(); im.save(q,"JPEG",quality=92,subsampling=0,optimize=True); data=q.getvalue(); trimmed.append(no)
        if not os.path.exists(p) or open(p,"rb").read()!=data: open(p,"wb").write(data)
        ow,oh=json.load(open(f"{big}/{no}.json")); made.add(p); date=re.sub(r"[\[\]]","",m["date"]).strip(" .")
        man.append({"file":f,"group":"photo","subject":c,"title":m["title"].strip("[]") if m["title"].count("[")==1 and m["title"].startswith("[") else m["title"],"source_page":m["page"],"source_file":f"https://tile.loc.gov/image-services/iiif/service:pnp:highsm:{int(no)//100*100:05d}:{no}/full/!2048,2048/0/default.jpg","license":"No known restrictions","license_url":"https://hdl.loc.gov/loc.pnp/res.482.high",
            "author":"Carol M. Highsmith","credit":CREDIT,"description":m["title"]+(" (black film edge trimmed)" if crop else ""),"orig_width":ow,"orig_height":oh,"width":im.width,"height":im.height,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"category":"Library of Congress, Carol M. Highsmith Archive","source":"Library of Congress Prints & Photographs","artist":"Carol M. Highsmith","date_text":date,"digital_id":"highsm "+no})
        ann.append({"file":f,"score":float(score),"class":f"photo/{c}/photograph","subject":subject,"features":features,"tags":list(dict.fromkeys([c,"photograph","modern","realistic"]+[x for x in tags.split(",") if x]+["relevance:core"]))})
    for d,_,fs in os.walk(A+"/photo"):
        for x in fs:
            if os.path.join(d,x) not in made: print("left over, not in the notes:",os.path.join(d,x))
    for n,rows in (("manifest",man),("annotations",ann)): open(f"{A}/{n}.jsonl","w").writelines(json.dumps(r,ensure_ascii=False)+"\n" for r in rows)
    print(len(made),"photographs,",round(sum(os.path.getsize(p) for p in made)/1e6,1),"MB; film edge trimmed:",trimmed)
if __name__=="__main__": main(*sys.argv[1:5])
