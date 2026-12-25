"""TOPICS_GALLERY.md: historical conflict, mathematics and legal image sets, by sub-theme."""
import json, collections, os, re
ROOT="/home/user/material_library"; A=ROOT+"/assets"
rows=json.load(open(A+"/catalog.json"))
DOM=[("finance","Economics and finance",[("early-and-commodity-money","Early and commodity money"),("coins-and-bullion","Coins and bullion"),("paper-money","Paper money"),("bank-note-art","Bank-note design and engraving"),
  ("banking-and-saving","Banking and saving"),("markets-and-exchanges","Markets and exchanges"),("securities-and-public-finance","Securities, tax and public finance"),("insurance","Insurance"),
  ("accounting-and-measurement","Accounting and measurement"),("trade-and-industry","Trade and industry"),("treasury-secretaries","Treasury secretaries"),("financiers-and-merchants","Financiers and merchants")]),
 ("ai","Artificial intelligence: history",[("automata","Automata and mechanical figures"),("calculating-machines","Calculating machines"),("computer-rooms","Computer rooms"),("robots-and-thinking-machines","Robots and thinking machines")]),
 ("geometry","Geometric mathematics",[("ancient-polyhedra","Ancient polyhedra"),("historic-prints","Historic geometry prints"),("polyhedron-models","Polyhedron models"),("surface-models","Curved-surface models"),("descriptive-geometry","Descriptive geometry"),("geodesic-architecture","Geodesic architecture")]),
 ("conflict","Historical conflict",
 [("ancient-and-mythic-battles","Ancient and mythic battles"),("early-modern-warfare","Early modern warfare"),("thirty-years-war","Thirty Years' War (Callot)"),
  ("american-revolution","American Revolution"),("peninsular-war-and-napoleon","Peninsular War and Napoleonic era"),("american-civil-war","American Civil War"),
  ("franco-prussian-war","Franco-Prussian War"),("world-war-i","World War I"),("world-war-ii","World War II")]),
 ("mathematics","Mathematics",[("geometry-allegory","Geometry in allegory"),("astronomy-instruments","Astrolabes and astronomical instruments"),("perspective-and-geometry","Perspective and geometry"),
  ("calculating-machines","Calculating machines"),("geometric-models","Geometric models"),("measuring-and-drafting","Measuring and drafting"),("history-of-mathematics","History of mathematics")]),
 ("hiphop","Hip-hop culture",[("street-art","Graffiti and murals"),("street-life","Skate, basketball and night streets"),("sound-and-gear","DJ, production and sound gear"),("flyers-and-posters","Event flyers and posters"),("fashion","Fashion")]),
 ("legal","Legal topics",[("law-givers-and-codes","Law-givers and codes"),("allegory-of-justice","Allegories of Justice"),("courts-and-judges","Courts and judges"),
  ("founding-documents-and-constitutions","Founding documents and constitutions"),("treaties-and-legal-architecture","Treaties"),("legal-architecture","Courthouses and legal architecture")])]
def L(r): return f"[`{os.path.basename(r['file'])[:40]}`](assets/{r['file']})"
def yr(r):
    m=re.search(r"\d{4}",r.get("date_text","") or ""); return int(m.group()) if m else 9999
n=sum(1 for r in rows if r["domain"] in dict((d[0],1) for d in DOM))
out=[f"# Finance, AI, geometry, conflict, mathematics, hip-hop and legal image sets\n\n**{n} images**, all from keyless open sources: The Met, Cleveland Museum of Art and Smithsonian Open Access (CC0), Wellcome Collection (public domain) and the Library of Congress Prints & Photographs Division (rights statement *no known restrictions on publication*, which is not a CC0 dedication). Each image has a 1–10 visual score, feature description, class path (`<domain>/<theme>/<form>`, for example `legal/allegory-of-justice/print`) and the usual culture-use fields (`culture_values`, `applications`, `history_phase`).\n",
"Use notes:\n- **Conflict** images map to risk-awareness and resilience (crisis-simulation training, scenario planning, change-management sequences), not to celebration. Graphic casualty subjects are tagged `sensitive-content`; review them before any employee-facing use.\n- **Finance** images suit investor-relations, governance and risk pages. Items on the slave trade or poll taxes are tagged `sensitive-content`: use them only with context.\n- **Mathematics** images suit learning, innovation and precision themes; **legal** images suit ethics, governance, trust and compliance pages.\n- Items with a museum frame, mount, label, stereograph pair or colour bar say so in `culture_note`; crop before use. Near-duplicate impressions are tagged `near-duplicate`.\n"]
for dom,lab,subs in DOM:
    rs=[r for r in rows if r["domain"]==dom]
    if not rs: continue
    tier=collections.Counter(r["quality_tier"] for r in rs)
    out.append(f"\n## {lab} ({len(rs)})\n\nTiers A/B/C = {tier['A']}/{tier['B']}/{tier['C']}; mean score {sum(r['quality_score'] for r in rs)/len(rs):.1f}.\n")
    out.append("| Theme | Images | Mean score | Best image |\n|---|---|---|---|")
    for k,sl in subs:
        g=[r for r in rs if r["category"]==k]
        if g:
            b=max(g,key=lambda r:r["quality_score"]); out.append(f"| {sl} | {len(g)} | {sum(r['quality_score'] for r in g)/len(g):.1f} | {L(b)} ({b['quality_score']:g}) |")
    for k,sl in subs:
        g=sorted([r for r in rs if r["category"]==k],key=lambda r:(yr(r),-r["quality_score"],r["file"]))
        if not g: continue
        out.append(f"\n### {sl}\n\n| File | Subject | Date | Score | Form |\n|---|---|---|---|---|")
        for r in g: out.append(f"| {L(r)} | {r['subject'].replace('|','/')} | {r['date_text']} | {r['quality_score']:g} | {r['class'].split('/')[-1]} |")
sens=[r for r in rows if r["domain"]=="conflict" and "sensitive-content" in (" ".join(r["tags"]) if not isinstance(r["tags"],str) else r["tags"])]
out.append(f"\n## Review before use\n\n{len(sens)} conflict images are tagged `sensitive-content` (violence, executions or casualties), mostly Goya's *Disasters of War* and Callot's *Miseries of War*. They are historically significant prints; keep them out of login screens and celebratory sequences.\n")
open(ROOT+"/TOPICS_GALLERY.md","w").write("\n".join(out)+"\n")
print("ok",n,len(sens))
