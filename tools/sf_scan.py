"""Find openly licensed journal articles with chart figures in the PMC Article Datasets on AWS (no key needed).
Step 1 samples article metadata, step 2 reads the JATS XML of the kept articles and matches figure captions to chart types.
usage: sf_scan.py meta out/meta.jsonl [n_windows] [seed]      sf_scan.py figs out/meta.jsonl out/figs.jsonl [max_articles]
Only CC BY and CC0 articles are kept: NC, ND, author manuscripts and retracted papers are dropped here."""
import sys, json, re, random, requests, concurrent.futures as cf
import xml.etree.ElementTree as ET
B="https://pmc-oa-opendata.s3.amazonaws.com"
JOURNALS=re.compile(r"^(eLife|Elife|PLoS (Biol|Comput Biol|Genet|Med|One)|Nat (Commun|Methods|Genet|Ecol Evol|Hum Behav|Clim Chang|Med|Biotechnol|Neurosci|Plants|Microbiol|Aging|Food)|Nature|Science|Genome (Biol|Med)|Sci Data|BMC (Biol|Bioinformatics|Med)|Gigascience|Commun Biol|Proc Biol Sci|R Soc Open Sci|J R Soc Interface|Philos Trans|PeerJ|Cell|Lancet|Curr Biol|Mol Syst Biol|Cell (Syst|Rep|Genom)|Wellcome Open Res|Earth Syst Sci Data|Environ Res Lett|Ecol Lett|Glob Chang Biol|Ecography|Methods Ecol Evol|Mol Biol Evol|Syst Biol|Genome Res|Nat Energy|Nat Sustain|Npj|NPJ|Popul Health Metr|Int J Epidemiol)\b",re.I)
TYPES=[("volcano-plot",r"volcano plot"),("ridgeline",r"ridge ?line|ridge plot|joy ?plot"),("raincloud",r"raincloud"),("violin",r"violin"),
 ("beeswarm",r"bee ?swarm|sina plot|strip plot"),("sankey-alluvial",r"sankey|alluvial"),("chord-circos",r"circos|chord diagram"),("upset",r"upset plot|upsetr"),
 ("forest-plot",r"forest plot"),("funnel-plot",r"funnel plot"),("survival-curve",r"kaplan[-\u2013 ]meier"),("manhattan-plot",r"manhattan plot"),("embedding-map",r"\bumap\b|t-?sne"),
 ("phylogeny",r"phylogenetic tree|phylogeny|dendrogram"),("choropleth",r"choropleth"),("world-map",r"world map|global map|map of (the )?(global|world)|global distribution"),
 ("treemap",r"treemap"),("sunburst",r"sunburst"),("streamgraph",r"stream ?graph|muller plot"),("dumbbell-slope",r"dumbbell|slope ?graph|lollipop"),("calendar-heatmap",r"calendar heat"),
 ("clustered-heatmap",r"heat ?map.{0,80}(cluster|dendrogram)|hierarchical(ly)? cluster"),("heatmap",r"heat ?map"),("correlation-matrix",r"correlation matrix|correlogram|pairwise correlation"),
 ("bubble-dot-matrix",r"bubble (plot|chart)|dot ?plot"),("network",r"network (graph|diagram|visuali[sz]ation|plot)|nodes? (represent|are|indicate)"),("roc-pr",r"\bROC\b|receiver operating"),
 ("radar",r"radar (plot|chart)|spider plot"),("biplot-ordination",r"biplot|\bNMDS\b|\bPCoA\b|principal component"),("uncertainty-band",r"(shaded|shading|ribbons?).{0,60}(interval|confidence|credible|s\.e\.m|standard)"),
 ("raster-psth",r"raster plot|spike raster|peristimulus"),("contour-density",r"contour|hexbin|density plot|2d density"),("waterfall",r"waterfall plot|swimmer"),("polar-rose",r"rose (plot|diagram)|polar (plot|histogram)"),
 ("phase-portrait",r"phase (portrait|plane|diagram)"),("surface-3d",r"energy landscape|3d surface|surface plot|fitness landscape"),("small-multiples",r"each panel (shows|represents)|small multiples"),
 ("spectrogram",r"spectrogram|time[-\u2013]frequency"),("schematic",r"schematic|workflow|study design|overview of")]
THIRD=re.compile(r"reproduced|reprinted|adapted (from|with)|permission|courtesy|copyright|©|image credit|photo(graph)? (by|credit)|getty|biorender|google|modified from|licen[cs]ed? (from|under)|source:",re.I)
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
S.mount("https://",requests.adapters.HTTPAdapter(pool_maxsize=48,max_retries=3))
def get(u):
    try:
        r=S.get(u,timeout=40); return r.content if r.status_code==200 else None
    except Exception: return None
def window(start):
    x=get(f"{B}/?list-type=2&prefix=metadata/&start-after=metadata/PMC{start}&max-keys=400")
    return re.findall(r"<Key>([^<]+\.json)</Key>",x.decode()) if x else []
def meta(k):
    x=get(f"{B}/{k}")
    try: d=json.loads(x)
    except Exception: return None
    if d.get("license_code") not in("CC BY","CC0","CC-BY") or d.get("is_retracted") or d.get("is_manuscript") or d.get("is_historical_ocr"): return None
    if not JOURNALS.search(d.get("citation") or ""): return None
    return {k:d.get(k) for k in("pmcid","version","doi","title","citation","license_code")}|{"media":[u.split("?")[0].rsplit("/",1)[-1] for u in d.get("media_urls") or []]}
def text(e): return re.sub(r"\s+"," "," ".join(e.itertext())).strip() if e is not None else ""
def who(c):
    """A contributor as 'Given Surname', or the collaboration's own name."""
    if c.find("name") is not None: return (text(c.find("name/given-names"))+" "+text(c.find("name/surname"))).strip()
    g=c.find("collab")
    return " ".join(((g.text or "") or text(g.find("institution"))).split()) if g is not None else ""
def figs(m):
    i=f"{m['pmcid']}.{m['version']}"; x=get(f"{B}/{i}/{i}.xml")
    try: root=ET.fromstring(x)
    except Exception: return []
    for e in root.iter():
        if "}" in str(e.tag): e.tag=e.tag.split("}",1)[1]
    lic=" ".join(text(e) for e in root.iter("license"))+" "+" ".join(str(v) for e in root.iter("license") for v in e.attrib.values())
    lic+=" "+" ".join(str(v)+" "+(e.text or "") for l in root.iter("license") for e in l.iter() for v in list(e.attrib.values())+[""])
    au=[who(c) for c in root.findall(".//article-meta/contrib-group/contrib") if c.get("contrib-type","author")=="author"]; au=[a for a in au if a]
    out=[]
    for f in root.iter("fig"):
        g=f.find(".//graphic"); cap=text(f.find("caption")); 
        if g is None or not cap: continue
        href=next((v for k,v in g.attrib.items() if k.endswith("href")),""); base=href.rsplit("/",1)[-1]
        file=next((n for n in m["media"] if n==base or n.rsplit(".",1)[0]==base.rsplit(".",1)[0] and n.lower().endswith((".jpg",".png"))),None)
        if not file or THIRD.search(cap): continue
        t=[k for k,p in TYPES if re.search(p,cap,re.I)]
        out.append(m|{"media":None,"label":text(f.find("label")),"caption":cap[:1500],"img":file,"types":t,"authors":au[:60],"license_text":lic[:600]})
    return out
if __name__=="__main__":
    if sys.argv[1]=="meta":
        out=sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 60; random.seed(int(sys.argv[4]) if len(sys.argv)>4 else 1)
        starts=[random.randint(5_000_000,12_800_000) for _ in range(n)]; kept=seen=0
        with cf.ThreadPoolExecutor(40) as ex, open(out,"a") as f:
            for w in ex.map(window,starts):
                for m in ex.map(meta,w):
                    seen+=1
                    if m: f.write(json.dumps(m,ensure_ascii=False)+"\n"); kept+=1
        print("seen",seen,"kept",kept)
    else:
        ms=list({json.loads(l)["pmcid"]:json.loads(l) for l in open(sys.argv[2])}.values()); random.seed(5); random.shuffle(ms); ms=ms[:int(sys.argv[4]) if len(sys.argv)>4 else 9999]; n=0
        with cf.ThreadPoolExecutor(24) as ex, open(sys.argv[3],"w") as f:
            for r in ex.map(figs,ms):
                for x in r: f.write(json.dumps(x,ensure_ascii=False)+"\n"); n+=1
        print("articles",len(ms),"figures",n)
