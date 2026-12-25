"""Correct maker names and object links of assets/finance from the labelled Smithsonian metadata (makers only, not sitters)."""
import json, re, collections, requests, concurrent.futures as cf
A="/home/user/material_library/assets/manifest.jsonl"; R=[json.loads(l) for l in open(A)]
W={r["object_id"]:r for r in R if r["group"]=="finance"}
units={"npg","saam","chndm","nmaahc","npm","nmaa","nmah"}; S=requests.Session(); found={}
def go(u):
    for _ in range(4):
        try:
            x=S.get(u,timeout=100)
            if x.status_code==200: break
        except requests.RequestException: pass
    else: return print("failed",u)
    for l in x.content.split(b"\n"):
        if b'"CC0"' not in l: continue
        d=json.loads(l)
        if d["id"] in W:
            c=d["content"]; found[d["id"]]=([(n.get("label",""),n["content"]) for n in c.get("freetext",{}).get("name",[])],c["descriptiveNonRepeating"].get("guid"),c["descriptiveNonRepeating"].get("record_link"))
H="0123456789abcdef"
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(go,[f"https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/{u}/{a}{b}.txt" for u in units for a in H for b in H]))
MAKER=re.compile(r"artist|maker|manufactur|engrav|print|publish|design|author|photograph|mint|architect|minter|sculpt|creat|caster|issu|lithograph|etch|made|signed|inventor|patentee|draughts",re.I)
NOT=re.compile(r"sitter|depict|referenced|subject|former owner|owned|donor|used by|after|associated|recipient|collector",re.I)
clean=lambda n: re.sub(r",? *\(?(born|active|founded|ca?\.)? *(\d{1,2} \w{3} )?\d{4}.*$","",re.sub(r"<[^>]+>","",n)).strip(" ,(")
print(len(found),"of",len(W),collections.Counter(l for v in found.values() for l,_ in v[0]))
for i,(names,guid,link) in found.items():
    m=[clean(n) for l,n in names if MAKER.search(l) and not NOT.search(l)]; m=[x for x in m if x and x.lower() not in("unknown","unidentified","unidentified artist")]
    W[i]["author"]=m[0] if m else "Unidentified maker"
    link=link if (link or "").startswith("http") else guid
    W[i]["source_page"]=(link or "https://www.si.edu/openaccess").replace("http://n2t","https://n2t")
open(A,"w").writelines(json.dumps(r,ensure_ascii=False)+"\n" for r in R)
print(collections.Counter(r["author"] for r in W.values()).most_common(120)); print(collections.Counter(r["source_page"][:26] for r in W.values()))
