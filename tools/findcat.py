import sys, wm
# usage: findcat.py "term" ...   -> top category matches with sizes
for t in sys.argv[1:]:
    d=wm.api(action="query",list="search",srsearch=t,srnamespace="14",srlimit="5")
    ts=[x["title"] for x in d["query"]["search"]] if d else []
    if not ts: print("##",t,"-> none"); continue
    i=wm.api(action="query",prop="categoryinfo",titles="|".join(ts))
    info={p["title"]:p.get("categoryinfo",{}) for p in i["query"]["pages"]}
    print("##",t,"->"," ; ".join(f'{x[9:]} [{info[x].get("files",0)}f/{info[x].get("subcats",0)}s]' for x in ts),flush=True)
