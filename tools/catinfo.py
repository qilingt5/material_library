import sys, wm
cats=[l.strip() for l in open(sys.argv[1]) if l.strip()]
for i in range(0,len(cats),25):
    d=wm.api(action="query",prop="categoryinfo",titles="|".join("Category:"+c for c in cats[i:i+25]))
    for p in d["query"]["pages"]:
        ci=p.get("categoryinfo")
        print(p["title"][9:], "MISSING" if p.get("missing") else (f'files={ci["files"]} subcats={ci["subcats"]}' if ci else "empty"))
