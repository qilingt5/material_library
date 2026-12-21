import json, csv, os, collections, statistics
R="/home/user/material_library"; A=R+"/assets"
man={}
for l in open(A+"/manifest.jsonl"):
    r=json.loads(l); man[r["file"]]=r
ann={}
for l in open(A+"/annotations.jsonl"):
    r=json.loads(l); ann[r["file"]]=r
M=json.load(open(A+"/.metrics.json"))
def auto_score(r,m):
    """objective 0-10 heuristic: resolution, sharpness, exposure"""
    if "error" in m or not m: return None
    mp=r["orig_width"]*r["orig_height"]/1e6
    s_res=min(mp/12,1)*10
    s_sharp=min(m["sharp_p90"]/2500,1)*10
    s_exp=10-min(abs(m["brightness"]-115)/60,1)*6-min((m["clip_bright"]+m["clip_dark"])*20,4)
    return round(0.25*s_res+0.45*s_sharp+0.30*s_exp,1)
rows=[]
for f,r in man.items():
    a=ann.get(f)
    if not a: continue
    parts=a["class"].split("/")
    m=M.get(f,{})
    tags=a["tags"]
    mis=[t.split(":",1)[1] for t in tags if t.startswith("misfiled:")]
    rel=[t.split(":",1)[1] for t in tags if t.startswith("relevance:")]
    s=a["score"]
    rows.append({
      "file":f,"domain":parts[0],"category":parts[1] if len(parts)>1 else "","class":parts[2] if len(parts)>2 else "",
      "class_path":a["class"],"subject":a["subject"],"quality_score":s,
      "quality_tier":"A" if s>=8 else ("B" if s>=6 else "C"),
      "auto_score":auto_score(r,m),"features":a["features"],"tags":";".join(tags),
      "relevance":rel[0] if rel else "core","suggested_folder":mis[0] if mis else "",
      "folder_group":r["group"],"folder_subject":r["subject"],
      "orig_width":r["orig_width"],"orig_height":r["orig_height"],"megapixels":round(r["orig_width"]*r["orig_height"]/1e6,1),
      "sharpness":m.get("sharp_p90"),"brightness":m.get("brightness"),"contrast":m.get("contrast"),
      "license":r["license"],"author":r["author"],"source_page":r["source_page"],"commons_title":r["title"]})
rows.sort(key=lambda x:(x["domain"],x["category"],x["class"],-x["quality_score"],x["file"]))
json.dump(rows,open(A+"/catalog.json","w"),ensure_ascii=False,indent=1)
with open(A+"/catalog.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
# markdown
tier=collections.Counter(r["quality_tier"] for r in rows)
sc=[r["quality_score"] for r in rows]
with open(R+"/CATALOG.md","w",encoding="utf-8") as f:
    f.write("# Asset catalog\n\nVisual quality score (1–10) assigned by reviewing each image: sharpness, exposure, composition, subject clarity, resolution and usefulness as a reference/asset. **A** ≥ 8 (excellent), **B** 6–7.5 (good), **C** < 6 (usable with caveats, or off-topic). `auto` is an independent objective score (resolution + sharpness + exposure). Full machine-readable data: `assets/catalog.csv` / `assets/catalog.json`.\n\n")
    f.write(f"**{len(rows)} annotated images** · mean score {statistics.mean(sc):.2f} · tiers A/B/C = {tier['A']}/{tier['B']}/{tier['C']}\n\n## Classification summary\n\n| Domain | Category | Class | Images | Mean score |\n|---|---|---|---|---|\n")
    g=collections.defaultdict(list)
    for r in rows: g[(r["domain"],r["category"],r["class"])].append(r)
    for k,v in sorted(g.items()): f.write(f"| {k[0]} | {k[1]} | {k[2] or '—'} | {len(v)} | {statistics.mean(x['quality_score'] for x in v):.1f} |\n")
    cur=None
    for r in rows:
        k=(r["domain"],r["category"])
        if k!=cur:
            cur=k; f.write(f"\n## {r['domain']} / {r['category']}\n\n")
            cc=None
        if r["class"]!=cc:
            cc=r["class"]; f.write(f"\n### {r['domain']}/{r['category']}/{cc}\n\n| Score | Auto | Subject | Features | File |\n|---|---|---|---|---|\n")
        fe=r["features"].replace("|","/")
        f.write(f"| {r['quality_score']:g} ({r['quality_tier']}) | {r['auto_score']} | {r['subject'].replace('|','/')} | {fe} | `{r['file']}` |\n")
print(len(rows),dict(tier))
