"""Narrow fin_si.py output to finance titles, object types and bankers/Treasury secretaries. Run in the folder holding si1.jsonl and si2.jsonl; writes cand.json."""
import json,re,collections
R={}
for f in("si1.jsonl","si2.jsonl"):
    for l in open(f):
        r=json.loads(l); R.setdefault(r["id"],r)
K=re.compile(r"\b(coins?|ducats?|\w*drachms?|denari(us|i)|solidus|stater|shekel|obol|florin|thaler|dinar|dollars?|cents?|guineas?|bank ?notes?|currency|money|scrip|certificates?|wampum|cowr\w+|manilla|sycee|ingots?|bullion|stock (exchange|market)|wall street|tickers?|market|marketplace|bourse|exchange|brokers?|auctions?|banks?|bankers?|safes?|vaults?|cheques?|checks?|credit|lender|pawn\w*|changers?|treasury|mint|bonds?|securities|liberty loan|loans?|savings|insurance|lottery|ledgers?|account|adding machines?|cash|registers?|bookkeep\w*|accountants?|scales?|balance|tax(es|ation)?|abacus|tariffs?|merchants?|commerce|trade|stevedores?|cotton exchange|depression|breadline|unemploy\w*|inflation|econom\w+|financiers?|capital\w*|silver|gold standard|panic|debt|usur\w+|rich|poor|labor|strike|WPA|factory|wharf|harbor|gold weight|goldweight|tokens?|penny|wealth|fortune|receipts?|fire mark)\b",re.I)
P=re.compile(r"Business and Finance\\(Financier|Banker|Business\w*\\(Banker|Financier|Investor|Broker)|[^\\]*(bank|broker|financ|invest|industrialist|merchant))|economist|Secretary of (the )?Treasury",re.I)
out=[]
for r in R.values():
    ty=" ".join(r["type"]); num="Numismatic" in " ".join(r["sets"])
    port=any(P.search(t) for t in r["topics"])
    if num or K.search(r["title"]) or re.search(r"\b(coin|note|check|currency|token|scrip|medal|fire mark|adding machine|cash register|bank)\b",ty,re.I) or port:
        r["port"]=port; r["num"]=num; out.append(r)
json.dump(out,open("cand.json","w"))
if __name__=="__main__":
    print(len(out),collections.Counter(r["unit"] for r in out))
    for r in sorted(out,key=lambda r:(r["unit"],r["type"][:1],r["title"])):
        if r["unit"]=="NPG" and r["port"] and not K.search(r["title"]): continue
        print(r["unit"],"|",r["title"][:75],"|",",".join(r["type"][:1])[:18],"|",(r["date"] or [""])[0][:12])
