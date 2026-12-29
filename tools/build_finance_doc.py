"""FINANCE_KIT.md: guide to the economics and finance assets. Run after build_catalog.py and finance_kit.py."""
import json, os
ROOT="/home/user/material_library"; A=ROOT+"/assets"
rows=[r for r in json.load(open(A+"/catalog.json")) if r["domain"]=="finance"]; K=json.load(open(A+"/finance_kit/kit.json"))
TH=[("early-and-commodity-money","Early and commodity money","knife money, cowries, manillas, tokens, emergency scrip"),("coins-and-bullion","Coins and bullion","Byzantine, German, Chinese, Japanese and US coins, ingots"),
 ("paper-money","Paper money","from a Swedish note of 1666 to a 1915 Federal Reserve Bank note"),("bank-note-art","Bank-note design","engraved proofs and allegorical drawings"),
 ("banking-and-saving","Banking and saving","Bank of England, mints, money boxes, safes, checks, savings posters"),("markets-and-exchanges","Markets and exchanges","ticker, trading post, Wall Street, auctions, street markets"),
 ("securities-and-public-finance","Securities, tax and public finance","shares, bonds, Liberty Loan posters, tax papers"),("insurance","Insurance","fire marks, policies, fire patrol"),
 ("accounting-and-measurement","Accounting and measurement","ledgers, cash registers, scales, adding machines"),("trade-and-industry","Trade and industry","wharves, factories, trade cards, allegories of commerce"),
 ("treasury-secretaries","Treasury secretaries","portraits from Hamilton to Woodin"),("financiers-and-merchants","Financiers and merchants","bankers, investors, railroad and retail figures")]
assert {t[0] for t in TH}=={r["category"] for r in rows}
def img(p,w=280): return f'<img src="assets/{p}" width="{w}">'
top=lambda n:[r["file"] for r in sorted(rows,key=lambda r:-r["quality_score"]) if r["orientation"]=="landscape"][:n]
sens=[r for r in rows if "sensitive-content" in r["tags"]]
L=["# Economics and finance","",f"**{len(rows)} historical images** in `assets/finance/` and **{len(K)} original SVG files** in `assets/finance_kit/`, drawn by `tools/finance_kit.py`.","",
 "## Preview",""," ".join(img(p) for p in top(3)),""," ".join(img(p) for p in ("finance_kit/desktop/bank-temple--blueprint.svg","finance_kit/desktop/candlestick-chart--ink.svg","finance_kit/desktop/piggy-bank--paper.svg")),"",
 "## Historical images","","| Folder | Theme | Includes | Images |","|---|---|---|---|"]
L+=[f"| `{k}/` | {n} | {d} | {sum(r['category']==k for r in rows)} |" for k,n,d in TH]
L+=["","All are CC0 images from Smithsonian Open Access. Each is listed with date, score and form in `TOPICS_GALLERY.md`, and with maker and source link in `assets/ATTRIBUTION.md`.","",
 "## Artwork folders","","| Folder | What it holds |","|---|---|","| `elements/` | Transparent 1000x1000 layers for dark (`--ink`) and light (`--paper`) backgrounds |","| `desktop/` | 1920x1080 login backgrounds: art on the right, left side free for a form |",
 "| `mobile/` | 1080x1920 backgrounds: art on top, form at the bottom |","| `loops/` | Animated 1920x1080 SVG that plays in a browser with no script |","","Colour themes are `ink`, `paper`, `lime` and `blueprint`. `kit.json` and `kit.csv` list every file with its culture values and suggested use.","",
 "## Before you use them","","- **Charts are illustrative.** Prices, paths and symbols are invented or simulated. They are not market data or advice.",
 "- **Up and down colours follow the theme**, not a red/green market convention, which differs between countries.",
 f"- **Sensitive history:** {len(sens)} images relate to the slave trade or poll taxes and are tagged `sensitive-content`. Use them only with context. Sale and hire records of enslaved people were left out.",
 "- **Currency images:** some countries restrict reproducing banknotes, including historical ones. Check local rules before printing near actual size.",
 "- **Names and brands:** old company names and portraits show history, not endorsement.",
 "- **Gaps:** the set is mostly American and pre-1950. It has no modern trading floors, central-bank buildings or portrait of Keynes. Adam Smith, Ricardo, Mill and Marx are in the [Perspectives set](PERSPECTIVES_KIT.md).","",
 "## Artwork motifs","","| Name | Topic | Description | Culture values |","|---|---|---|---|"]
seen=set()
for r in K:
    if r["type"] in("elements","loops") and r["name"] not in seen:
        seen.add(r["name"]); L.append(f"| `{r['name']}`{' (animated)' if r['type']=='loops' else ''} | {r['topic'] if r['type']=='elements' else 'loop'} | {r['description']} | {', '.join(r['culture_values'])} |")
open(ROOT+"/FINANCE_KIT.md","w").write("\n".join(L)+"\n"); print("ok",len(rows),len(K),len(sens))
