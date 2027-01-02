"""Add the reviewed literature figures in sf_picks.txt to assets/science_figures/.  usage: sf_add.py stagedir hiresdir
Writes manifest and annotation records plus science_figures/reviews.json (citation, caption and design review per figure)."""
import json, sys, os, re, hashlib, datetime
from PIL import Image
T=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(os.path.dirname(T),"assets"); D,H=sys.argv[1:3]
I=json.load(open(D+"/index.json")); HR=json.load(open(H+"/hires.json")); DOM="science_figures"
LIC={"CC BY":("CC BY 4.0","https://creativecommons.org/licenses/by/4.0/"),"CC0":("CC0 1.0","https://creativecommons.org/publicdomain/zero/1.0/")}
URL={"CC BY":r"creativecommons\.org/licenses/by/4\.0","CC0":r"creativecommons\.org/publicdomain/zero/1\.0"}
def slug(s,n):
    """File-name text, cut at a whole word."""
    w=[x for x in re.split(r"[^A-Za-z0-9]+",s) if x]
    while len("_".join(w))>n: w.pop()
    return "_".join(w)
def tex(s): return re.sub(r"\s+"," ",re.sub(r"\\documentclass.*?\\end\{document\}","",s)).strip()   # drop embedded LaTeX copies of inline maths
def authors(a):
    a=[x.strip() for x in a if x.strip()]
    return ", ".join(a[:3])+(" et al." if len(a)>3 else "")
have={json.loads(l)["file"] for l in open(A+"/manifest.jsonl")}; R=[]; n=0
with open(A+"/manifest.jsonl","a") as M, open(A+"/annotations.jsonl","a") as N:
    for line in open(T+"/sf_picks.txt"):
        if line.startswith("#") or not line.strip(): continue
        k,score,cls,subj,appr,why,watch,tags=[x.strip() for x in line.split("|")]; x=I[k]; theme,form=cls.split("/")
        assert re.search(URL[x["license_code"]],x["license_text"]),("licence",k)
        lic,lurl=LIC[x["license_code"]]; rel=f"{DOM}/{theme}/{x['pmcid'].lower()}_{slug(subj,60)}.jpg"
        pdf=HR[k]["how"]=="pdf"; journal=x["citation"].split(". ")[0]; year=int(re.search(r"\b(20\d\d)\b",x["citation"]).group(1))
        doi=x["doi"] or ""; page=f"https://doi.org/{doi}" if doi else f"https://pmc.ncbi.nlm.nih.gov/articles/{x['pmcid']}/"
        label=x["label"].replace(" .",".").strip(" .:"); title=tex(x["title"]).rstrip("."); changes=("cropped from the article PDF" if pdf else "PMC web version")+", saved as JPEG"
        R.append({"file":rel,"theme":theme,"form":form,"subject":subj,"score":float(score),"approach":appr,"rationale":why,"watch_out":watch,"tags":tags.split(","),
            "article":title,"authors":authors(x["authors"]),"journal":journal,"year":year,"figure":label,"doi":doi,"pmcid":x["pmcid"],"license":lic,"license_url":lurl,"changes":changes,"caption":tex(x["caption"])[:600]})
        if rel in have: continue
        im=Image.open(f"{H}/{k}.png").convert("RGB"); ow,oh=im.size; im.thumbnail((1800,1800),Image.LANCZOS)
        os.makedirs(os.path.dirname(f"{A}/{rel}"),exist_ok=True); im.save(f"{A}/{rel}","JPEG",quality=90,subsampling=0,optimize=True)
        data=open(f"{A}/{rel}","rb").read()
        M.write(json.dumps({"file":rel,"group":DOM,"subject":theme,"title":f"{subj} ({label})","source_page":page,"source_file":x["url"].rsplit("/",1)[0]+f"/{x['pmcid']}.{x['version']}.pdf#page={HR[k]['page']}" if pdf else x["url"],
            "license":lic,"license_url":lurl,"author":authors(x["authors"]),"credit":f"{title}. {journal} {year}, {label}","description":appr,"changes":changes,
            "orig_width":ow,"orig_height":oh,"width":im.width,"height":im.height,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
            "category":"Published scientific literature","source":"PMC Article Datasets (NIH NLM NCBI)","date_text":str(year),"object_id":x["pmcid"]},ensure_ascii=False)+"\n")
        N.write(json.dumps({"file":rel,"score":float(score),"class":f"{DOM}/{theme}/{form}","subject":subj,"features":appr,"tags":tags.split(",")+["relevance:core"]},ensure_ascii=False)+"\n"); n+=1
json.dump({"source":"NIH NLM NCBI PubMed Central (PMC) Article Datasets, https://registry.opendata.aws/ncbi-pmc","accessed":datetime.date.today().isoformat(),"figures":R},open(f"{A}/{DOM}/reviews.json","w"),ensure_ascii=False,indent=1)
print("added",n,"reviewed",len(R))
