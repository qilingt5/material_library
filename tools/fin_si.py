"""Stream Smithsonian Open Access shards (keyless) for economics and finance records with CC0 images.
usage: fin_si.py out.jsonl unit [unit ...]"""
import sys, json, re, requests, concurrent.futures as cf
out=sys.argv[1]
T={"coins":r"\b(coins?|medieval coin|ducats?|drachms?|tetradrachms?|denarius|solidus|dinar|dirham|eagle, united states|numismatics?)\b",
 "paper-money":r"\b(banknotes?|bank ?notes?|paper money|currency|treasury note|greenbacks?|legal tender|silver certificate|gold certificate|scrip|tokens?|commodity money|exchange media|wampum|cowr(y|ie)s?|manilla|sycee|ingots?|bullion|primitive money)\b",
 "markets-and-exchanges":r"\b(stock exchange|stock market|wall street|stock ticker|ticker tape|market ?place|market (scene|day|stalls?)|bourse|exchange building|brokers?|auctions?|commodit(y|ies))\b",
 "banking":r"\b(banks?|banking|bankers?|savings bank|piggy banks?|coin banks?|money ?box(es)?|safes?|strongbox|vault|cheques?|bank checks?|credit cards?|charge cards?|atm|teller|money ?lender|pawnbrokers?|money ?changers?|treasury|mint)\b",
 "securities":r"\b(stock certificates?|bond certificates?|bonds?|shares? certificate|securities|liberty loan|war bonds?|savings stamps?|insurance|lottery)\b",
 "accounting":r"\b(ledgers?|account books?|adding machines?|cash registers?|bookkeep\w*|accounting|accountants?|check ?writers?|check protectors?|coin scales?|money scales?|coin changers?|counting house|tax(es|ation)?|abacus|tariffs?)\b",
 "trade-and-labour":r"\b(merchants?|commerce|trade|stevedores?|shipping|docks|factory|industry|great depression|breadline|unemploy\w*|inflation|economics|economists?|economy|financiers?|capitalis[tm]|silver standard|free silver|gold standard|panic of|money)\b"}
T={k:re.compile(v,re.I) for k,v in T.items()}
def rec(d):
    c=d.get("content",{}); dn=c.get("descriptiveNonRepeating",{})
    media=[m for m in dn.get("online_media",{}).get("media",[]) if m.get("type")=="Images" and (m.get("usage") or {}).get("access")=="CC0"]
    if not media: return None
    ft=c.get("freetext",{}); title=d.get("title","")
    hay=title+" | "+" ".join(x["content"] for k in ("topic","objectType","setName") for x in ft.get(k,[]))
    hit=[k for k,r in T.items() if r.search(hay)]
    if not hit: return None
    return {"topic":hit,"id":d["id"],"unit":d.get("unitCode"),"title":title,"url":dn.get("record_link") or d.get("url"),"media":[m["content"] for m in media[:3]],
        "names":[x["content"] for x in ft.get("name",[])][:4],"date":[x["content"] for x in ft.get("date",[])][:1],"place":[x["content"] for x in ft.get("place",[])][:2],
        "type":[x["content"] for x in ft.get("objectType",[])][:3],"topics":[x["content"] for x in ft.get("topic",[])][:6],"sets":[x["content"] for x in ft.get("setName",[])][:6],"notes":[x["content"][:300] for x in ft.get("notes",[])][:1]}
S=requests.Session(); S.headers["User-Agent"]="MaterialLibraryBot/1.0 (open-access asset collection)"
def shard(u):
    for _ in range(4):
        try:
            r=S.get(u,timeout=120)
            if r.status_code==200: break
        except requests.RequestException: pass
    else: return None
    res=[]
    for l in r.content.split(b"\n"):
        if b'"CC0"' not in l: continue
        try: x=rec(json.loads(l))
        except Exception: continue
        if x: res.append(x)
    return res
with open(out,"w") as f, cf.ThreadPoolExecutor(8) as ex:
    for unit in sys.argv[2:]:
        urls=[f"https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/{unit}/{a}{b}.txt" for a in "0123456789abcdef" for b in "0123456789abcdef"]
        n=failed=0
        for res in ex.map(shard,urls):
            if res is None: failed+=1; continue
            for x in res: f.write(json.dumps(x,ensure_ascii=False)+"\n"); n+=1
            f.flush()
        print(unit,n,"failed shards",failed,flush=True)
print("done")
