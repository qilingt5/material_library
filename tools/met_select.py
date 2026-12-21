"""Pick a balanced, seeded selection per period from the collected Met pool.
usage: met_select.py cache.jsonl out.json"""
import json, sys, random, collections, re
TARGET={"01_neolithic_early_bronze":45,"02_minoan":55,"03_mycenaean":50,"04_geometric_dark_age":45,
        "05_archaic":70,"06_classical":80,"07_hellenistic":65,"08_roman_greece":50}
KEEP_CULT=re.compile(r"greek|minoan|cycladic|helladic|mycenaean|cretan|attic|corinthian|laconian|boeotian|ionian|roman|hellenistic|south italian|apulian|etruscan",re.I)
EXCL=re.compile(r"rim fragment|vessel fragment|sherd|body fragment|base fragment|handle fragment|wall fragment|^terracotta fragment|fragments? (of|from) a|lamp fragment|^fragments|^bead|beads|^thread|ring stone|fragmentary(?!.*(statue|head|relief|torso|figure|kouros|kore))|\bfragment\b(?!.*(statue|head|relief|torso|figure))",re.I)
def bucket(r):
    c=(r.get("classification") or "").lower(); t=(r.get("title") or "").lower()
    if "vase" in c and "stone" not in c: return "vases"
    if "terracotta" in c: return "terracotta"
    if "sculpture" in c or "stone" in c and any(w in t for w in("head","statue","figure","relief","bust","idol","kouros","kore","stele")): return "sculpture"
    if "bronze" in c: return "bronze"
    if "gold" in c or "silver" in c or "jewel" in c or "ivory" in c: return "gold_silver_ivory"
    if "gem" in c or "seal" in t: return "gems_seals"
    if "coin" in c: return "coins"
    if "glass" in c: return "glass"
    return "other"
CAP={"gems_seals":0.15,"vases":0.34,"other":0.10,"coins":0.08,"glass":0.08}
cache=sys.argv[1]; rng=random.Random(11)
rs=[json.loads(l) for l in open(cache)]
thinkers=[r for r in rs if r.get("_thinker")]
rs=[r for r in rs if not r.get("_thinker")]
by=collections.defaultdict(list)
rs=[r for r in rs if not EXCL.search(r['title'])]
for r in rs:
    cu=(r.get("culture") or "")
    if r.get("_period","").startswith("08") or KEEP_CULT.search(cu) or not cu:
        if r["_period"]!="08_roman_greece" and re.search(r"roman|etruscan|south italian|apulian",cu,re.I) and not re.search(r"greek",cu,re.I): continue
        if "cypriot" in cu.lower() and "greek" not in cu.lower(): continue
        by[r["_period"]].append(r)
RANGE={"01_neolithic_early_bronze":(-6000,-2000),"02_minoan":(-3000,-1100),"03_mycenaean":(-1650,-1050),"04_geometric_dark_age":(-1100,-700),
       "05_archaic":(-700,-480),"06_classical":(-480,-323),"07_hellenistic":(-323,-31),"08_roman_greece":(-31,400)}
GREEK_THEME=re.compile(r"greek|aphrodite|athena|apollo|hermes|zeus|dionys|herakles|hercules|eros|\bpan\b|muse|satyr|nymph|oresteia|narcissus|hylas|philosopher|homer|poet|achilles|odysseus|medusa|gorgon|centaur|artemis|demeter|persephone|poseidon|asklepios|asclepius|nike|victory|sphinx|maenad|silenus|herm\b|athlete|kouros|dionysos|orpheus|heracles|theatre|theater|comic|tragic|mask",re.I)
def ok_date(r,p):
    b,e=r.get("objectBeginDate"),r.get("objectEndDate")
    if b is None or e is None: return False
    lo,hi=RANGE[p]; m=(b+e)/2
    return lo-60<=m<=hi+60
for p in list(by):
    keep=[]
    for r in by[p]:
        if not ok_date(r,p): continue
        if p=="08_roman_greece" and not (re.search(r"greek",r.get("culture") or "",re.I) or GREEK_THEME.search(r["title"])): continue
        if p=="08_roman_greece" and re.search(r"lamp|bowl|jug|bottle|flask|beaker|mortarium|fragment of a bowl",r["title"],re.I) and "greek" not in (r.get("culture") or "").lower(): continue
        keep.append(r)
    by[p]=keep
sel={}
for p,n in TARGET.items():
    pool=by.get(p,[]); rng.shuffle(pool)
    bk=collections.defaultdict(list)
    for r in pool: bk[bucket(r)].append(r)
    picked=[]; cnt=collections.Counter()
    # round robin over buckets, honouring caps
    while len(picked)<n and any(bk.values()):
        for b in sorted(bk, key=lambda x:-len(bk[x])):
            if len(picked)>=n: break
            if not bk[b]: continue
            if b in CAP and cnt[b]>=max(2,int(CAP[b]*n)): bk[b]=[]; continue
            picked.append(bk[b].pop()); cnt[b]+=1
    sel[p]=[{"id":r["objectID"],"bucket":bucket(r)} for r in picked]
    print(p,len(pool),"->",len(picked),dict(cnt))
seen={i['id'] for v in sel.values() for i in v}
TH=re.compile(r"portrait|bust|head|philosopher|statue|herm|relief|poet|alexander|socrates|plato|aristotle|homer|epicurus|menander|pericles",re.I)
for r in thinkers:
    if r["objectID"] in seen or not TH.search(r["title"]): continue
    if r["_thinker"] not in ("philosopher",) and r["_thinker"].split()[0].lower() not in r["title"].lower() and not re.search(r"portrait|bust|head",r["title"],re.I): continue
    sel[r["_period"]].append({"id":r["objectID"],"bucket":"portraits_thinkers"}); seen.add(r["objectID"])
# always keep already-annotated objects
import os
A="/home/user/material_library/assets"
if os.path.exists(A+"/annotations.jsonl"):
    ann={json.loads(l)["file"] for l in open(A+"/annotations.jsonl")}
    cmap={r["objectID"]:r for r in rs+thinkers}
    for l in open(A+"/manifest.jsonl"):
        m=json.loads(l)
        if m.get("object_id") and m["file"] in ann and m["object_id"] not in seen:
            sel[m["period"]].append({"id":m["object_id"],"bucket":m["object_type"]}); seen.add(m["object_id"])
print("thinkers added:",sum(1 for v in sel.values() for i in v if i["bucket"]=="portraits_thinkers"))
json.dump(sel,open(sys.argv[2],"w"))
