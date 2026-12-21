"""Re-file Greek assets so folders follow the annotated era (class_path), fix year fields from date_text,
move modern-reception items into 09_reception. usage: reorg.py [--dry]"""
import json, os, re, sys, shutil
R="/home/user/material_library/assets"; dry="--dry" in sys.argv
man=[json.loads(l) for l in open(R+"/manifest.jsonl")]
ann=[json.loads(l) for l in open(R+"/annotations.jsonl")]
A={a["file"]:a for a in ann}
ORD={"first":1,"second":2,"third":3,"fourth":4,"fifth":5,"sixth":6,"seventh":7,"eighth":8,"ninth":9,"tenth":10,
     "1st":1,"2nd":2,"3rd":3,"4th":4,"5th":5,"6th":6,"7th":7,"8th":8,"9th":9,"10th":10,"11th":11,"12th":12,"13th":13,"14th":14,"15th":15,"16th":16,"17th":17,"18th":18,"19th":19,"20th":20}
def parse(txt):
    """-> (begin,end) astronomical years (BCE negative) or None"""
    t=txt.lower().replace("–","-").replace("—","-").replace("ca.","").replace("circa","").strip()
    bce=bool(re.search(r"\b(bce|bc|b\.c\.)\b",t)); ce=bool(re.search(r"\b(ce|ad|a\.d\.)\b",t))
    sign=-1 if bce and not ce else 1
    m=re.findall(r"(\d{1,4})",t)
    t2=re.sub(r"(first|second|1st|2nd) half( of)?","",t)
    cent=re.findall(r"\b("+"|".join(ORD)+r")\b",t2) if re.search(r"millennium|century",t2) else []
    if "millennium" in t and cent:
        n=ORD.get(cent[0]); 
        if n: return (-n*1000, -(n-1)*1000) if bce else ((n-1)*1000,n*1000)
    if cent:
        ns=[ORD[c] for c in cent if c in ORD]
        if not ns:
            return None
        mixed = bce and ce
        def span(n,neg):
            return (-n*100,-(n-1)*100) if neg else ((n-1)*100,n*100)
        # forms: "3rd-2nd century BCE", "1st century BCE-1st century CE"
        neg=[True]*len(ns)
        if mixed and len(ns)>=2: neg=[True]+[False]*(len(ns)-1)
        elif not bce: neg=[False]*len(ns)
        sp=[span(n,g) for n,g in zip(ns,neg)]
        b=min(s[0] for s in sp); e=max(s[1] for s in sp)
        if "first half" in t: e=b+(e-b)//2
        elif "second half" in t or "2nd half" in t: b=b+(e-b)//2
        elif re.search(r"\blate\b",t) and len(ns)==1: b=e-(e-b)//3
        elif re.search(r"\bearly\b",t) and len(ns)==1: e=b+(e-b)//3
        return (b,e)
    # explicit years
    yrs=[int(x) for x in m]
    if not yrs: return None
    if len(yrs)>=2 and bce and ce:
        return (-yrs[0],yrs[1])
    ys=[sign*y for y in yrs[:2]]
    if len(ys)==2 and sign<0 and yrs[1]>yrs[0]: pass
    return (min(ys),max(ys))
moved=0; changed=0
for r in man:
    f=r["file"]
    if not f.startswith("greek/"): continue
    a=A[f]; parts=a["class"].split("/")
    if f.startswith("greek/socrates/"):
        parts=["greek","09_reception",parts[2]]; a["class"]="/".join(parts)
        r["period"]="09_reception"
    per=parts[1]; cls=parts[2]
    r_period=r.get("period")
    if not cls.startswith("portrait-") and per!=f.split("/")[1] and per!="09_reception": r["period"]=per
    if cls.startswith("portrait-") and per!=f.split("/")[1]:
        pass
    new="/".join(["greek",per,cls,os.path.basename(f)])
    # keep folder if already in same era (bucket folders are fine)
    if per==f.split("/")[1]: new=f
    if new!=f:
        moved+=1
        if not dry:
            os.makedirs(os.path.dirname(R+"/"+new),exist_ok=True); shutil.move(R+"/"+f,R+"/"+new)
        r["file"]=new; a["file"]=new
    if r.get("date_text"):
        p=parse(r["date_text"])
        if p: r["begin_year"],r["end_year"]=p; changed+=1
print("moved",moved,"dates parsed",changed)
if not dry:
    open(R+"/manifest.jsonl","w").writelines(json.dumps(r,ensure_ascii=False)+"\n" for r in man)
    open(R+"/annotations.jsonl","w").writelines(json.dumps(a,ensure_ascii=False)+"\n" for a in ann)
    for d,_,fs in os.walk(R+"/greek",topdown=False):
        if not fs and not os.listdir(d): os.rmdir(d)
