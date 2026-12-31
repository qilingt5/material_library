"""Corporate-culture application tags for every annotated asset -> assets/culture_tags.jsonl
Rules are keyword/class based (see RULES); HAZARD_OVERRIDES holds visually confirmed decisions.
Fields: culture_values, applications, history_phase, login_screen_fit, orientation, aspect_ratio,
        animation_fit, scenarios, terrain_hazard, culture_note"""
import json, re, os
from PIL import Image
A="/home/user/material_library/assets"
man={}; 
for l in open(A+"/manifest.jsonl"):
    r=json.loads(l); man[r["file"]]=r
ann={}
for l in open(A+"/annotations.jsonl"):
    a=json.loads(l); ann[a["file"]]=a

def has(t,pat): return re.search(pat,t,re.I) is not None

# value -> (label, applications)
VALUES={
 "wisdom-and-learning":["login-screen","learning-and-development-portal","onboarding-welcome","values-page"],
 "integrity-and-ethics":["code-of-conduct-page","ethics-training","values-page"],
 "dialogue-and-collaboration":["team-collaboration-page","town-hall-opener","workshop-slides"],
 "leadership-and-vision":["leadership-message","annual-report-cover","keynote-opener"],
 "craftsmanship-and-quality":["quality-and-product-page","brand-story","careers-page"],
 "heritage-and-tradition":["about-us-history-timeline","anniversary-materials","brand-story"],
 "trust-and-stability":["security-and-compliance-page","investor-relations-page","governance-slides"],
 "excellence-and-achievement":["awards-and-recognition","sales-kickoff","milestone-celebration"],
 "growth-and-renewal":["onboarding-welcome","new-year-message","sustainability-report","wellbeing-page"],
 "resilience-and-endurance":["business-continuity-comms","change-management-sequence","long-service-recognition"],
 "teamwork-and-community":["team-banner","internal-newsletter","volunteering-page"],
 "transformation-and-change":["change-management-sequence","transformation-programme-intro"],
 "creativity-and-arts":["innovation-lab-events","culture-and-events-page","employee-engagement-campaign"],
 "innovation-and-curiosity":["innovation-programme","research-and-development-page","learning-and-development-portal"],
 "trade-and-value":["finance-and-value-slides","market-overview-slides","procurement-and-partnership-page"],
 "freedom-and-ambition":["careers-page","vision-statement-sequence","keynote-opener"],
 "risk-awareness-and-resilience":["risk-management-dashboard","scenario-planning-slides","crisis-simulation-training","market-volatility-report"],
 "sustainability-and-nature":["sustainability-report","esg-page","wellbeing-page"],
}
PHASE={"01_neolithic_early_bronze":("origins-and-foundations","company-history: founding era"),
       "02_minoan":("origins-and-foundations","company-history: first organised enterprise"),
       "03_mycenaean":("origins-and-foundations","company-history: consolidation of power and standards"),
       "04_geometric_dark_age":("rebuilding-and-structure","company-history: rebuilding after disruption"),
       "05_archaic":("emergence-and-institutions","company-history: institutions, rules and early markets"),
       "06_classical":("peak-and-achievement","company-history: golden age and signature achievements"),
       "07_hellenistic":("expansion-and-reach","company-history: global expansion and cultural exchange"),
       "08_roman_greece":("legacy-and-continuity","company-history: legacy, adoption and continuity"),
       "09_reception":("legacy-and-continuity","company-history: later influence of the founding ideas")}
PEOPLE_PHASE={"antiquity":("origins-and-foundations","company-history: founders' ideas and first principles"),
 "medieval":("rebuilding-and-structure","company-history: preserving and rebuilding knowledge"),
 "renaissance-early-modern":("emergence-and-institutions","company-history: rebirth of learning, new institutions and methods"),
 "enlightenment-romantic":("peak-and-achievement","company-history: age of reason, invention and creative breakthrough"),
 "industrial-modern":("expansion-and-reach","company-history: industrial scale, science for everyone"),
 "twentieth-century":("legacy-and-continuity","company-history: modern era and living legacy")}
ART_PHASE={"old-masters":("emergence-and-institutions","company-history: craft traditions and early institutions"),
 "neoclassicism":("peak-and-achievement","company-history: order, civic ideals and classical revival"),
 "romanticism":("peak-and-achievement","company-history: vision, ambition and the sublime"),
 "realism":("expansion-and-reach","company-history: everyday work and honest observation"),
 "american-landscape-and-realism":("expansion-and-reach","company-history: frontier ambition and expansion"),
 "ukiyo-e":("expansion-and-reach","company-history: global exchange and craft in print"),
 "impressionism":("expansion-and-reach","company-history: modern life, light and new markets"),
 "post-impressionism":("legacy-and-continuity","company-history: individual vision that reshaped the field"),
 "symbolism":("legacy-and-continuity","company-history: imagination, myth and inner life"),
 "chinese-painting":("expansion-and-reach","company-history: long craft traditions and global exchange")}
TOPIC_PHASE={
 "ai":{"automata":("emergence-and-institutions","company-history: early mechanisation and invention"),
   "calculating-machines":("expansion-and-reach","company-history: automation and scale"),
   "computer-rooms":("legacy-and-continuity","company-history: digital transformation"),
   "robots-and-thinking-machines":("legacy-and-continuity","company-history: intelligent systems and the future")},
 "finance":{"early-and-commodity-money":("origins-and-foundations","company-history: first means of exchange"),
   "coins-and-bullion":("origins-and-foundations","company-history: founding value and trust"),
   "trade-and-industry":("expansion-and-reach","company-history: trade, production and new markets"),
   "paper-money":("emergence-and-institutions","company-history: credit and institutions"),
   "bank-note-art":("emergence-and-institutions","company-history: craft and symbols of trust"),
   "banking-and-saving":("emergence-and-institutions","company-history: institutions and stewardship"),
   "markets-and-exchanges":("expansion-and-reach","company-history: capital and growth"),
   "securities-and-public-finance":("expansion-and-reach","company-history: raising capital and public funding"),
   "insurance":("emergence-and-institutions","company-history: mutual protection"),
   "accounting-and-measurement":("expansion-and-reach","company-history: control and automation"),
   "treasury-secretaries":("emergence-and-institutions","company-history: public financial leadership"),
   "financiers-and-merchants":("expansion-and-reach","company-history: enterprise and investment")},
 "geometry":{"ancient-polyhedra":("origins-and-foundations","company-history: first principles"),
   "historic-prints":("emergence-and-institutions","company-history: method and design thinking"),
   "polyhedron-models":("expansion-and-reach","company-history: structure and modelling"),
   "surface-models":("expansion-and-reach","company-history: structure and modelling"),
   "descriptive-geometry":("expansion-and-reach","company-history: engineering method"),
   "geodesic-architecture":("legacy-and-continuity","company-history: modern structures")},
 "conflict":{"ancient-and-mythic-battles":("origins-and-foundations","company-history: founding epics and first contests"),
   "early-modern-warfare":("emergence-and-institutions","company-history: early rivalry, institutions and logistics"),
   "thirty-years-war":("emergence-and-institutions","company-history: long disruption and its human cost"),
   "american-revolution":("peak-and-achievement","company-history: founding struggle and independence"),
   "peninsular-war-and-napoleon":("peak-and-achievement","company-history: expansion, resistance and upheaval"),
   "american-civil-war":("expansion-and-reach","company-history: division, logistics and rebuilding"),
   "franco-prussian-war":("expansion-and-reach","company-history: industrial-era competition"),
   "world-war-i":("legacy-and-continuity","company-history: modern crisis and endurance"),
   "world-war-ii":("legacy-and-continuity","company-history: modern crisis and endurance")},
 "mathematics":{"geometry-allegory":("emergence-and-institutions","company-history: first principles and learning"),
   "astronomy-instruments":("emergence-and-institutions","company-history: craft instruments and early science"),
   "perspective-and-geometry":("emergence-and-institutions","company-history: method and design thinking"),
   "calculating-machines":("expansion-and-reach","company-history: automation and scale"),
   "geometric-models":("expansion-and-reach","company-history: teaching and modelling"),
   "measuring-and-drafting":("expansion-and-reach","company-history: precision engineering"),
   "history-of-mathematics":("legacy-and-continuity","company-history: accumulated knowledge")},
 "legal":{"law-givers-and-codes":("origins-and-foundations","company-history: founding principles and codes"),
   "allegory-of-justice":("emergence-and-institutions","company-history: institutions, rules and fairness"),
   "courts-and-judges":("peak-and-achievement","company-history: mature governance"),
   "founding-documents-and-constitutions":("peak-and-achievement","company-history: charters and founding documents"),
   "treaties-and-legal-architecture":("expansion-and-reach","company-history: agreements, partnerships and civic buildings"),
   "legal-architecture":("expansion-and-reach","company-history: agreements, partnerships and civic buildings")}}
PEOPLE_FIELD={"mathematicians":["innovation-and-curiosity","trust-and-stability"],
 "scientists":["innovation-and-curiosity","resilience-and-endurance"],
 "writers":["creativity-and-arts","dialogue-and-collaboration"],
 "musicians":["creativity-and-arts","teamwork-and-community","excellence-and-achievement"]}
# terrain hazards confirmed by viewing the images (file substring -> type); None = viewed, NOT hazardous terrain
HAZARD_OVERRIDES={
 "Reinheimer_Teich":None, "Apis_mellifera_on_Potentilla_palustris":None, "Senecio_paludosus":None,
 "Bruggetje_in_fietspad":None,
 "Dead_Vlei_Sossusvlei":"arid-desert", "Dead_Vlei_Tree_central":"arid-desert", "Acacia_in_Ein_Khadra":"arid-desert",
 "Bergtocht_van_Vens":"precipitous-cliff-in-fog",
}
HAZ_SCENE=re.compile(r"\b(swamp|mire|bog|quicksand|morass|bayou|mangrove|fen|marshland|marsh landscape|floodplain|sinkhole|glacier|avalanche|volcano|lava|crevasse|scree slope|storm|sandstorm)\b",re.I)
DANGER_WATER=re.compile(r"(crocodil|alligator|caiman)",re.I)

def culture(f):
    a=ann[f]; r=man[f]; cp=a["class"]; parts=cp.split("/")
    dom=parts[0]; cat=parts[1] if len(parts)>1 else ""; cls=parts[2] if len(parts)>2 else ""
    T=" ".join([a["subject"],a["features"]," ".join(a["tags"]),cp]).lower()
    vals=[]; note=[]
    def add(v):
        if v not in vals: vals.append(v)
    login="none"
    try:
        im=Image.open(A+"/"+f); w,h=im.size
    except Exception: w,h=r.get("width",0),r.get("height",0)
    ar=round(w/h,2) if h else 0
    orient="landscape" if ar>1.15 else ("portrait" if ar<0.87 else "square")
    if dom=="greek":
        add("heritage-and-tradition")
        ph=PHASE.get(cat)
        if has(cls,r"^portrait") or has(T,r"\b(head of (a |the )?(philosopher|man|woman|god|athena|zeus|apollo|herakles|hercules|dionysos|epik|socrates|a youth|an athlete|a woman)|bust|herm\b|portrait|philosopher|sokrates|socrates|plato|aristotle|epikouros|epicurus|diogenes|alexander the great|cameo)\b") and not has(T,r"head of (a |the )?(horse|lion|bull|satyr|elephant|antelope|gazelle)|animal|tetradrachm|stater|coin") and not has(cls,r"coin|jewel|gem|vase|pottery|lamp|stele"):
            login="primary" if a["score"]>=7 else "candidate"
            add("wisdom-and-learning")
        if has(T,r"socrates|sokrates|hemlock|diogenes|cynic|stoic"): add("integrity-and-ethics"); add("wisdom-and-learning")
        if has(T,r"symposium|school of athens|banquet|dialogue|companions|seated around"): add("dialogue-and-collaboration"); add("wisdom-and-learning")
        if has(T,r"school of athens|plato|aristotle|euclid|geometr|astronom|diagram|slate"): add("wisdom-and-learning"); add("innovation-and-curiosity")
        if has(T,r"papyrus|manuscript|inscription|greek-script|writing|letter|epigraph|linear b|tablet|book"): add("wisdom-and-learning")
        if has(T,r"alexander|pericles|king\b|ruler|emperor|helmet|warrior|general|athena|zeus|chariot|parthenon|acropolis|propylaea"): add("leadership-and-vision")
        if has(T,r"coin|stater|tetradrachm|oktadrachm|owl|trade|amphora handle|stamp|commerce"): add("trade-and-value")
        if has(cls,r"pottery|vase|jewel|gem|seal|bronze|metalwork|glass|terracotta|figurine|sculpture|architectur|ring|lamp|ornament|ivory|gold|silver") or has(T,r"craft|granulation|polychrom|red-figure|black-figure"): add("craftsmanship-and-quality")
        if has(T,r"column|temple|doric|ionic|corinthian|colonnade|architecture|entablature|propylaea|stoa|acropolis|parthenon|caryatid|lion gate|foundation|stele"): add("trust-and-stability")
        if has(T,r"athlete|nike|victory|olympi|race|boxer|discus|stephanos|wreath|crown|winner"): add("excellence-and-achievement")
        if has(T,r"dionys|satyr|maenad|music|harp|dance|theatre|theater|mask|komos|symposium|aulos|lyre"): add("creativity-and-arts")
        if has(T,r"group|seated around|procession|choral|assembly|family|two figures|pair of|companions|hoplites|crowd"): add("teamwork-and-community")
        if has(T,r"cycladic|abstract|geometric") and cat in("01_neolithic_early_bronze","04_geometric_dark_age"): add("innovation-and-curiosity")
        if has(T,r"daguerreotype|photograph"): add("heritage-and-tradition")
        if a["score"]>=9 and "excellence-and-achievement" not in vals: pass
        if cat=="09_reception" and login=="none" and has(T,r"painting|print|engraving|drawing|etching|manuscript") and has(T,r"socrates|plato|aristotle|diogenes|school of athens"): login="primary" if a["score"]>=7 else "candidate"
        if login=="none" and has(T,r"statue|statuette|kouros|kore|figure|youth|athlete|torso|goddess|maiden|boy|girl|woman|man\b|man seated|dancer|archer") and not has(cls,r"coin|vase|pottery|jewel|gem|lamp|stele|seal|architectural") and a["score"]>=7: login="secondary"
        if "relevance:low" in a["tags"] and login!="none": login="none"; note.append("Roman-period, not Greek: not used as login portrait")
        hist=ph
    elif dom=="people":
        field=r.get("person_field",cat); era_=r.get("era","")
        hist=PEOPLE_PHASE.get(era_,("legacy-and-continuity","company-history: later influence"))
        add("wisdom-and-learning")
        for v in PEOPLE_FIELD.get(field,[]): add(v)
        if has(T,r"franklin|edison|newton|galileo|faraday|darwin|pasteur|herschel|humboldt|vesalius|lavoisier|leeuwenhoek|leonardo|halley|invent|lightning|apparatus|telescope|microscop"): add("innovation-and-curiosity")
        if has(T,r"exile|stoic|seneca|dying|confucius|sage|ethic|moral|justice|conscience"): add("integrity-and-ethics")
        if has(T,r"family|performance|quartet|orchestra|choir|couple|pupils|school"): add("teamwork-and-community"); add("dialogue-and-collaboration")
        if has(T,r"lightning|invent|bulb|telescope|new\b|reform|revolution|transform"): add("transformation-and-change")
        if has(T,r"medal|plaque|award|honor|honour|laurel|crown|prize|monument|memorial"): add("excellence-and-achievement")
        if has(T,r"statesman|leader|emperor|dante|rousseau|voltaire|franklin|hugo"): add("leadership-and-vision")
        if has(T,r"rodin|houdon|bronze|marble|engraving|etching|mezzotint|stipple|woodcut|handmade|craft|bust|aquatint"): add("craftsmanship-and-quality")
        if era_=="antiquity" or has(T,r"ancient|classical|greek|laurel|herm"): add("heritage-and-tradition")
        core=has(" ".join(a["tags"]),r"relevance:core") and not has(" ".join(a["tags"]),r"relevance:(tangential|low)")
        if has(cls,r"^portrait") and core and not has(T,r"museum-label|faint|tiny|small subject|very small|near-duplicate"):
            login="primary" if a["score"]>=7.5 else ("candidate" if a["score"]>=6 else "none")
        elif has(cls,r"^(medal|figurine)") and core and a["score"]>=7: login="secondary"
        if has(" ".join(a["tags"]),r"idealized"): note.append("idealised or imagined likeness, not a documented portrait")
        if has(" ".join(a["tags"]),r"relevance:(tangential|low)"): login="none"; note.append("person appears only indirectly (allegory, scene or object): not suited as a portrait")
        note.append(f"{r.get('person','')} ({r.get('person_years','')}), {r.get('person_role','')}")
    elif dom=="art":
        mv=cat; tg=" ".join(a["tags"]); gen=cls
        hist=ART_PHASE.get(mv,("legacy-and-continuity","company-history: cultural heritage and inspiration"))
        add("creativity-and-arts")
        if mv in("old-masters","neoclassicism"): add("heritage-and-tradition")
        if has(gen,r"landscape|mountain|waterfall|pastoral|seascape|rain-scene|snow-scene|jungle|flower|still-life") or has(T,r"tree|forest|river|lake|garden|flower|meadow"): add("sustainability-and-nature")
        if has(T,r"harvest|wheat|spring|blossom|orchard|baby|child|first-steps|sunrise|dawn|morning|growth|bloom|sprout"): add("growth-and-renewal")
        if has(T,r"port|harbo|barge|ship|market|trade|commerce|industry|factory|steamboat|voyage|merchant|city|bridge|piazza|canal"): add("trade-and-value")
        if has(T,r"travellers|journey|voyage|ferry|road|sail|boat|horseman|riders"): add("freedom-and-ambition")
        if has(T,r"reading|reader|book|learning|contemplat|map|lute|music|library|philosoph|moon|stars|night"): add("wisdom-and-learning")
        if has(T,r"community|leisure|card-players|figures|family|workers|labour|teamwork|skating|crowd|picnic|group"): add("teamwork-and-community")
        if has(T,r"card-players|dialogue|conversation|table|seated around"): add("dialogue-and-collaboration")
        if has(T,r"king|queen|general|officer|leader|leadership|formal|portrait of a man|merchant|monarch"): add("leadership-and-vision")
        if has(T,r"iconic|masterpiece|finest|great-wave"): add("excellence-and-achievement")
        if has(T,r"greek-myth|greek-theme|apollo|icarus|theseus|troy|aeneid|classical|virgil|pandora|etruscan"): add("heritage-and-tradition"); add("wisdom-and-learning")
        if has(T,r"stained|moonlight|night|astronom|swirling|innovat|abstract|geometry|composition|cezanne|pointillism"): add("innovation-and-curiosity")
        if has(T,r"storm|wave|shipwreck|rain|wind|volcano|eruption|lightning|waterspout|risk|gulf-stream|survival"): add("resilience-and-endurance")
        core=has(tg,r"relevance:core") and not has(tg,r"relevance:(tangential|low)")
        if core and has(gen,r"^(landscape|mountain|nocturne|seascape|stormscape|waterfall|rain-scene|snow-scene|cityscape|mountain-landscape|pastoral|jungle|flower-painting|mythology)") and orient=="landscape" and a["score"]>=8.5 and not has(tg,r"scan-target|near-duplicate|museum-label|nudity"): login="secondary"
        if has(tg,r"nudity"): note.append("contains nudity: check suitability before corporate use")
        if has(tg,r"scan-target"): note.append("scan includes a colour or grey scale bar: crop before use")
        if has(tg,r"near-duplicate"): note.append("another impression of the same work is in the library")
        if has(gen,r"^(portrait)") and core and a["score"]>=8 and max(w,h)>=1200: login="candidate"
        note.append(f"{r.get('artist','')} ({r.get('artist_years','')}), {r.get('date_text','')}")
        if login=="secondary": note.append("works as a login-screen or sequence backdrop (full-bleed or slow pan); not a portrait")
    elif dom in("conflict","mathematics","legal"):
        tg=" ".join(a["tags"]); gen=cls
        hist=TOPIC_PHASE[dom].get(cat,("legacy-and-continuity","company-history: later influence"))
        core=has(tg,r"relevance:core") and not has(tg,r"relevance:(tangential|low)")
        if dom=="conflict":
            add("risk-awareness-and-resilience"); add("resilience-and-endurance")
            if has(T,r"general|officer|command|headquarters|washington|napoleon|lincoln|gates|sherman|review|parade"): add("leadership-and-vision")
            if has(T,r"camp|corps|company|group|regiment|army|soldiers|workers|crew|battalion|logistics|wagons|transports"): add("teamwork-and-community")
            if has(T,r"treaty|surrender|peace|armistice"): add("trust-and-stability")
            if has(T,r"medal|monument|victory|poster|liberty-bond"): add("excellence-and-achievement")
            if has(T,r"troy|iliad|amazons|lapiths|centaurs|myth|epic|ramayana"): add("heritage-and-tradition"); add("wisdom-and-learning")
            if has(T,r"engraving|etching|lithograph|woodcut|watercolor|charcoal|drawing"): add("craftsmanship-and-quality")
            if has(T,r"sensitive-content|casualties"): note.append("sensitive content (violence or casualties): review before any external or employee-facing use")
            note.append("conflict history: suited to resilience, crisis-preparedness and risk narratives; avoid celebratory framing")
        elif dom=="mathematics":
            add("wisdom-and-learning"); add("innovation-and-curiosity")
            if has(gen,r"^(object)") or has(T,r"brass|instrument|patent|model|machine|compass|astrolabe|sextant"): add("craftsmanship-and-quality")
            if has(T,r"measur|precision|calculat|counting|abacus|survey|scale|planimeter|slide-rule|quadrant"): add("trust-and-stability")
            if has(T,r"class|students|teacher|school|scholars"): add("dialogue-and-collaboration")
            if has(T,r"allegory|frontispiece|engraving|woodcut|liberal-arts"): add("heritage-and-tradition")
            if has(gen,r"^portrait") and core and not has(T,r"museum-label|faint|tiny|small subject|near-duplicate") and a["score"]>=6.5 and max(w,h)>=1200: login="candidate"
        else:
            add("integrity-and-ethics"); add("trust-and-stability")
            if has(T,r"court|judge|jury|counsel|lawyer|advocate|barrister|supreme|justices"): add("dialogue-and-collaboration")
            if has(T,r"declaration|constitution|charter|magna-carta|treaty|code|tablets|moses|roman-law"): add("heritage-and-tradition"); add("wisdom-and-learning")
            if has(T,r"suffrage|vote|liberty|independence|freedom|petition"): add("freedom-and-ambition")
            if has(T,r"cartoon|satire|caricature"): add("creativity-and-arts")
            if has(T,r"engraving|stained-glass|sculpture|statuette|woodcut|mosaic|carving|maiolica"): add("craftsmanship-and-quality")
            if has(T,r"chief-justice|john-marshall|portrait") and has(gen,r"^portrait") and core and a["score"]>=7.5 and max(w,h)>=1200: login="candidate"
        if has(tg,r"nudity"): note.append("contains nudity: check suitability before corporate use")
        if has(tg,r"scan-target|color-chart"): note.append("scan includes a colour or grey scale bar: crop before use")
        if has(tg,r"museum-label"): note.append("museum label, mount or frame is part of the image: crop before use")
        if has(tg,r"near-duplicate"): note.append("another impression or view of the same subject is in the library")
        if r.get("license","").startswith("No known"): note.append("rights statement: no known restrictions (not a CC0 dedication)")
        note.append(f"{r.get('artist','')} ({r.get('artist_years','')}), {r.get('date_text','')}".strip(" (),"))
    elif dom in("ai","geometry"):
        tg=" ".join(a["tags"]); hist=TOPIC_PHASE[dom].get(cat,("legacy-and-continuity","company-history: later influence"))
        add("innovation-and-curiosity")
        if dom=="ai":
            if cat in("automata","calculating-machines"): add("craftsmanship-and-quality"); add("heritage-and-tradition")
            elif cat=="computer-rooms": add("teamwork-and-community"); add("transformation-and-change")
            else: add("transformation-and-change"); add("leadership-and-vision")
            if has(T,r"calculat|console|control"): add("trust-and-stability")
        else:
            add("wisdom-and-learning")
            if cat in("polyhedron-models","surface-models","ancient-polyhedra"): add("craftsmanship-and-quality")
            if cat=="geodesic-architecture": add("growth-and-renewal"); add("trust-and-stability")
            if cat in("historic-prints","ancient-polyhedra"): add("heritage-and-tradition")
        if cat in("computer-rooms","geodesic-architecture") and a["score"]>=7.5 and w>=h: login="secondary"; note.append("works as a login-screen or sequence backdrop; not a portrait")
        if r.get("license","").startswith("No known"): note.append("rights statement: no known restrictions (not a CC0 dedication)")
    elif dom=="christmas":
        V={"nativity-art":["heritage-and-tradition","craftsmanship-and-quality","creativity-and-arts"],
           "santa-and-folklore":["heritage-and-tradition","teamwork-and-community"],
           "cards-and-posters":["creativity-and-arts","dialogue-and-collaboration","heritage-and-tradition"],
           "winter-scenes":["sustainability-and-nature","heritage-and-tradition"],
           "family-and-celebration":["teamwork-and-community","heritage-and-tradition"],
           "ornaments-and-objects":["craftsmanship-and-quality","heritage-and-tradition"],
           "botanicals":["sustainability-and-nature","growth-and-renewal"]}
        for v in V[cat]: add(v)
        hist=("legacy-and-continuity","company-history: traditions and year-end milestones")
        note.append("seasonal: year-end and holiday communications")
        if cat=="nativity-art" or has(T,r"saint-nicholas"): note.append("religious imagery: use where a faith-specific theme is appropriate")
        if cat=="winter-scenes" and a["score"]>=8.5 and w>=h and w>=1200: login="secondary"; note.append("works as a holiday login-screen backdrop; not a portrait")
        if has(T,r"civil-war"): note.append("shows an army camp; check before festive use")
        if has(T,r"suffrage"): note.append("carries a political campaign message")
        if r.get("license","").startswith("No known"): note.append("rights statement: no known restrictions (not a CC0 dedication)")
    elif dom=="sisyphus":
        tg=" ".join(a["tags"]); hist=("legacy-and-continuity","company-history: perseverance, setbacks and starting again")
        for v in ("resilience-and-endurance","heritage-and-tradition","creativity-and-arts"): add(v)
        if cat in("ancient-vases","manuscripts-and-early-books"): add("wisdom-and-learning")
        if has(T,r"engraving|woodcut|etching|lithograph|amphora"): add("craftsmanship-and-quality")
        note.append("a myth of endless punishment: pair it with a message about persistence or rest, not about everyday workload")
        if has(tg,r"nudity"): note.append("contains nudity: check suitability before corporate use")
        if has(tg,r"satire"): note.append("political satire of its time: check tone before use")
    elif dom=="china":
        tg=" ".join(a["tags"]); hist=("legacy-and-continuity","company-history: how people worked, built and traded before the factory age")
        for v in {"farming":["sustainability-and-nature","teamwork-and-community"],"weaving":["craftsmanship-and-quality","teamwork-and-community"],"market":["trade-and-value","resilience-and-endurance"],"dwellings":["trust-and-stability","craftsmanship-and-quality"],"household":["craftsmanship-and-quality","trust-and-stability"],"tea-and-table":["craftsmanship-and-quality","dialogue-and-collaboration"],
          "study":["wisdom-and-learning","craftsmanship-and-quality"],"dress":["craftsmanship-and-quality","creativity-and-arts"],"festivals-and-children":["teamwork-and-community","growth-and-renewal"],"rivers-and-roads":["resilience-and-endurance","sustainability-and-nature"],"people":["teamwork-and-community"]}[cat]+["heritage-and-tradition"]: add(v)
        if has(tg,r"tomb-model"): note.append("made to be buried with the dead: say so in a caption, and avoid it for celebrations")
        if has(tg,r"poverty"): note.append("shows people in real hardship: give the context, do not use it as decoration or as a joke")
        if has(tg,r"ancestor"): note.append("an ancestor portrait, made for family rites: treat it with respect")
        if has(tg,r"photograph"): note.append("an early photograph of real people, often posed for buyers abroad: name the photographer and date")
        if a["class"].endswith(("/painting","/print","/textile")) and w>=h*1.2 and a["score"]>=9 and not has(tg,r"poverty|zhong-kui|clothing"): login="secondary"; note.append("works as a wide backdrop; keep the text away from the figures")
    elif dom=="guoshi":
        tg=" ".join(a["tags"]); hist=("legacy-and-continuity","company-history: long institutions, public service and what learning is for")
        for v in {"antiquity":["trust-and-stability","craftsmanship-and-quality"],"spring-autumn-warring-states":["wisdom-and-learning","freedom-and-ambition"],"qin-han":["trust-and-stability","leadership-and-vision"],"six-dynasties":["resilience-and-endurance","transformation-and-change"],"sui-tang":["freedom-and-ambition","excellence-and-achievement"],"song":["wisdom-and-learning","integrity-and-ethics"],"yuan-ming":["dialogue-and-collaboration","integrity-and-ethics"],"qing":["leadership-and-vision","transformation-and-change"]}[cat]+["heritage-and-tradition"]: add(v)
        if a["class"].endswith(("/painting","/print","/map")) and w>=h*1.2 and a["score"]>=9: login="secondary"; note.append("works as a wide backdrop; keep the text away from the figures")
    elif dom=="photo": # modern photographs of real places; no history arc
        tg=" ".join(a["tags"]); hist=None
        for v in {"landscapes":["sustainability-and-nature","resilience-and-endurance"],"skies-and-weather":["freedom-and-ambition","transformation-and-change"],"cities":["teamwork-and-community","growth-and-renewal"],"architecture":["trust-and-stability","craftsmanship-and-quality"],"interiors":["craftsmanship-and-quality","wisdom-and-learning"],"food-and-drink":["growth-and-renewal","teamwork-and-community"],"objects":["craftsmanship-and-quality","heritage-and-tradition"],
          "materials":["craftsmanship-and-quality","creativity-and-arts"],"people-at-work":["craftsmanship-and-quality","teamwork-and-community"],"transport":["freedom-and-ambition","trade-and-value"],"industry-and-energy":["innovation-and-curiosity","sustainability-and-nature"],"science-and-technology":["innovation-and-curiosity","wisdom-and-learning"]}[cat]: add(v)
        note.append("rights statement: no known restrictions (the Library's finding, not a CC0 dedication); keep the credit line")
        if "people" in a["tags"]: note.append("people can be seen and no model release is known: fine for reports and stories, ask before using it in advertising")
        if has(tg,r"brand"): note.append("a brand name or sign can be read: check trademark use before advertising")
        if has(tg,r"text-space") and w>=h*1.2 and a["score"]>=9: login="secondary"; note.append("works as a wide backdrop: the tag text-space marks a calm area for words")
    elif dom=="myths":
        tg=" ".join(a["tags"]); hist=("legacy-and-continuity","company-history: old stories for choices that keep coming back")
        for v in {"tantalus":["risk-awareness-and-resilience"],"prometheus":["innovation-and-curiosity","leadership-and-vision"],"odysseus":["leadership-and-vision","resilience-and-endurance"],"icarus":["risk-awareness-and-resilience","innovation-and-curiosity"],"charon":["transformation-and-change"],"penelope":["resilience-and-endurance","craftsmanship-and-quality"],
          "orestes":["integrity-and-ethics","dialogue-and-collaboration"],"trojan-horse":["risk-awareness-and-resilience","leadership-and-vision"],"ship-of-theseus":["transformation-and-change","craftsmanship-and-quality"],"oedipus":["wisdom-and-learning","integrity-and-ethics"],"orpheus":["creativity-and-arts"]}[cat]+["heritage-and-tradition"]: add(v)
        if has(tg,r"nudity"): note.append("contains nudity in the classical manner: check suitability before corporate use")
        if has(tg,r"satire"): note.append("political satire of its time: check tone before use")
        if cat in("charon","orpheus"): note.append("a story about death and grief: not for celebrations")
        if a["class"].endswith("/painting") and w>=h and not has(tg,r"nudity") and a["score"]>=9: login="secondary"; note.append("works as a wide backdrop; keep the text away from the figures")
    elif dom=="perspectives":
        tg=" ".join(a["tags"]); hist=("origins-and-foundations","company-history: how ideas about work, money and the mind have changed")
        for v in {"work-before-the-factory":["craftsmanship-and-quality","heritage-and-tradition"],"factories-and-offices":["transformation-and-change","teamwork-and-community"],"safety-and-work-posters":["integrity-and-ethics","teamwork-and-community"],"minds-and-measurement":["innovation-and-curiosity","wisdom-and-learning"],
          "markets-and-money":["risk-awareness-and-resilience","integrity-and-ethics"],"thinkers-and-reformers":["wisdom-and-learning","leadership-and-vision"]}.get(cat,["heritage-and-tradition"]): add(v)
        if has(tg,r"pseudoscience"): note.append("phrenology and physiognomy are discredited, and were used to justify racism: show them as history, never as fact")
        if has(tg,r"child-labour"): note.append("shows a real child at work: use it for the history of labour law, not as decoration")
        if has(tg,r"depression|unemployment"): note.append("shows real people in hardship: give the context")
        if r.get("license","").startswith("No known"): note.append("rights statement: no known restrictions (the Library's finding, not a CC0 dedication)")
    elif dom=="detective":
        tg=" ".join(a["tags"]); hist=("origins-and-foundations","company-history: early investigations and finding things out")
        for v in {"detectives-and-rogues":["wisdom-and-learning","integrity-and-ethics"],"notices-and-records":["integrity-and-ethics","dialogue-and-collaboration"],"tools-and-objects":["craftsmanship-and-quality","innovation-and-curiosity"],"london-streets":["heritage-and-tradition","craftsmanship-and-quality"],
          "mystery-on-stage-and-screen":["creativity-and-arts","heritage-and-tradition"],"night-and-clues":["creativity-and-arts","innovation-and-curiosity"],"holmes-and-doyle":["creativity-and-arts","wisdom-and-learning"]}.get(cat,["heritage-and-tradition"]): add(v)
        if has(tg,r"mugshot|wanted-poster|bertillon|outlaw"): note.append("shows a real person as a suspect or prisoner: use as history, not as a joke about anyone")
        if has(tg,r"black-cinema"): note.append("the period advertising uses the wording of its time ('all-colored cast'): give the context when you show it")
        if r.get("license","").startswith("No known"): note.append("rights statement: no known restrictions (the Library's finding, not a CC0 dedication)")
        if has(tg,r"replica"): note.append("the museum describes this object as a novelty replica, not an original")
        if has(tg,r"noir") and a["score"]>=9 and w>=h: login="secondary"; note.append("works as a dark login-screen backdrop; not a portrait")
    elif dom=="finance":
        tg=" ".join(a["tags"]); hist=TOPIC_PHASE[dom].get(cat,("legacy-and-continuity","company-history: later influence"))
        sens=has(tg,r"sensitive-content")
        for v in {"coins-and-bullion":["trust-and-stability","heritage-and-tradition","craftsmanship-and-quality"],"early-and-commodity-money":["heritage-and-tradition","wisdom-and-learning"],
          "paper-money":["trust-and-stability","heritage-and-tradition"],"bank-note-art":["craftsmanship-and-quality","creativity-and-arts","trust-and-stability"],
          "banking-and-saving":["trust-and-stability","integrity-and-ethics"],"markets-and-exchanges":["growth-and-renewal","dialogue-and-collaboration"],
          "securities-and-public-finance":["trust-and-stability","teamwork-and-community"],"insurance":["risk-awareness-and-resilience","trust-and-stability"],
          "accounting-and-measurement":["integrity-and-ethics","craftsmanship-and-quality"],"trade-and-industry":["growth-and-renewal","teamwork-and-community"],
          "treasury-secretaries":["leadership-and-vision","trust-and-stability"],"financiers-and-merchants":["leadership-and-vision","freedom-and-ambition"]}[cat]: add(v)
        if cat in("coins-and-bullion","early-and-commodity-money","paper-money","banking-and-saving","markets-and-exchanges","securities-and-public-finance","trade-and-industry"): vals.insert(0,"trade-and-value")
        if has(T,r"ticker|cash-register|adding-machine|patent-model"): add("innovation-and-curiosity")
        if has(tg,r"mutual|unity"): add("teamwork-and-community")
        if has(tg,r"counterfeit|crisis|fire-damage|hard-times|great-depression|bank-war|speculator|monopoly|public-spending"): add("risk-awareness-and-resilience")
        if sens: vals=[v for v in vals if v in("heritage-and-tradition","wisdom-and-learning")]or["wisdom-and-learning"]; note.append("sensitive history (slave trade or voter suppression): use only with context, never as decoration or celebration")
        elif not has(tg,r"museum-label|scan-target|satire|nudity|crisis|near-duplicate"):
            if cls.startswith("portrait") and a["score"]>=8 and max(w,h)>=1200: login="candidate"
            elif re.match(r"(interior-print|print|painting)$",cls) and cat in("markets-and-exchanges","banking-and-saving","trade-and-industry") and a["score"]>=8 and w>=h: login="secondary"; note.append("works as a login-screen or sequence backdrop; not a portrait")
        if has(tg,r"nudity"): note.append("contains nudity: check suitability before corporate use")
        if has(tg,r"scan-target"): note.append("scan includes a colour or grey scale bar: crop before use")
        if has(tg,r"museum-label"): note.append("museum label is part of the image: crop before use")
        if has(tg,r"near-duplicate"): note.append("another impression or view of the same subject is in the library")
        if has(tg,r"satire"): note.append("satirical: check tone before use")
        if cat=="paper-money": note.append("reproduction of currency: check local rules before printing at or near actual size")
    elif dom=="scenes":
        tg=" ".join(a["tags"]); hist=("legacy-and-continuity","company-history: places of learning, research and performance")
        if cat=="library": add("wisdom-and-learning"); add("heritage-and-tradition")
        elif cat=="concert-hall": add("creativity-and-arts"); add("teamwork-and-community")
        else: add("innovation-and-curiosity"); add("wisdom-and-learning")
        if has(T,r"students|class|orchestra|audience|crowd|readers|working"): add("teamwork-and-community"); add("dialogue-and-collaboration")
        if has(T,r"precision|balance|research|experiment|apparatus"): add("trust-and-stability")
        if a["score"]>=7 and w>=h: login="secondary"; note.append("works as a login-screen or sequence backdrop (full-bleed or slow pan); not a portrait")
        if has(tg,r"museum-label"): note.append("card, caption or archival border is part of the image: crop before use")
        if r.get("license","").startswith("No known"): note.append("rights statement: no known restrictions (not a CC0 dedication)")
    elif dom=="hiphop":
        tg=" ".join(a["tags"]); hist=("legacy-and-continuity","company-history: grassroots creativity and later influence")
        add("creativity-and-arts")
        if cat in("street-art","street-life"): add("freedom-and-ambition"); add("dialogue-and-collaboration")
        elif cat=="sound-and-gear": add("innovation-and-curiosity"); add("craftsmanship-and-quality")
        elif cat=="flyers-and-posters": add("teamwork-and-community"); add("craftsmanship-and-quality")
        else: add("transformation-and-change"); add("heritage-and-tradition")
        if has(T,r"battle|contest|showdown"): add("excellence-and-achievement")
        if has(T,r"party|jam|community|dancers|family"): add("teamwork-and-community")
        if cat in("street-art","street-life") and "artifact" not in cls:
            if a["score"]>=8 and w>=h: login="secondary"; note.append("works as a login-screen or sequence backdrop (full-bleed or slow pan)")
            note.append("the painted artwork may be under its artist's copyright: the photograph's rights statement does not cover it, so clear it before commercial use")
        else: note.append("names or shows a real artist, designer or brand: check publicity and trademark rights before promotional use")
        if has(tg,r"sensitive-content"): note.append("includes a prop weapon: review before external or employee-facing use")
        if has(tg,r"people"): note.append("shows members of the public, including children: review before use")
        if r.get("license","").startswith("No known"): note.append("rights statement: no known restrictions (not a CC0 dedication)")
    else: hist=None
    # nature
    if dom in("plants","animals"):
        add("sustainability-and-nature")
        if dom=="plants" and cat in("flowers","flowers_quality","grasses","other_plants") or has(T,r"seedling|blossom|spring|bud|sprout|young|bloom"): add("growth-and-renewal")
        if has(T,r"oak|olive|old tree|ancient|dead-tree|winter|frost|mountain|rock|cliff|desert|tortoise|turtle|elephant|baobab|cedar|pine|resilien|survive"): add("resilience-and-endurance")
        if has(T,r"\bbee|bumblebee|ant\b|flock|herd|colony|pollinat|pair|group|troop|school|mother carrying|family"): add("teamwork-and-community")
        if has(T,r"butterfl|moth|metamorph|caterpillar|chrysalis|dragonfly"): add("transformation-and-change")
        if has(T,r"eagle|falcon|raptor|lion|leopard|big-cat|puma|tiger|wolf|hawk|owl|giraffe"): add("leadership-and-vision")
        if has(T,r"flight|flying|sky|soaring|sail|wing"): add("freedom-and-ambition")
        if has(T,r"rose|orchid|lily|lotus|peony|gold|award|prize"): add("excellence-and-achievement")
        if has(T,r"tree|forest|trunk|column|oak|cedar"): add("trust-and-stability")
        if has(T,r"fruit|apple|cherry|harvest|grain|wheat|cereal|seed"): add("growth-and-renewal")
        if has(T,r"colour|colorful|vivid|rainbow|bright|exotic|tropical"): add("creativity-and-arts")
    # hazard terrain
    haz=None; scen=["corporate-culture"]
    ov=[v for k,v in HAZARD_OVERRIDES.items() if k in f]
    if ov: haz=ov[0]
    elif any(t.startswith("hazard:") for t in a["tags"]): haz=[t.split(":",1)[1] for t in a["tags"] if t.startswith("hazard:")][0]
    elif DANGER_WATER.search(T) and has(T,r"water|pond|river|swamp|wetland|marsh|mud"): haz="wetland-wildlife"
    elif dom=="art" and has(cls,r"^(stormscape|rain-scene)") : haz="storm-conditions"
    elif dom=="art" and has(T,r"shipwreck|eruption|volcano|waterspout|gulf-stream|great-wave"): haz="storm-conditions"
    if haz and dom=="art":
        scen=["corporate-culture","risk-management","market-conditions"]
        vals=["risk-awareness-and-resilience"]+[v for v in vals if v!="risk-awareness-and-resilience"]
    elif haz:
        scen=["risk-management","market-conditions"]
        vals=["risk-awareness-and-resilience"]+[v for v in vals if v in("resilience-and-endurance","sustainability-and-nature")]
        login="none"
    apps=[]
    for v in vals:
        for x in VALUES.get(v,[]):
            if x not in apps and x!="login-screen": apps.append(x)
    if login=="primary" and max(w,h)<1200: login="candidate"
    if login in("primary","candidate"): apps.insert(0,"login-screen")
    if login=="secondary" and "login-screen" not in apps: apps.insert(0,"login-screen-secondary")
    long_edge=max(w,h)
    anim="good" if long_edge>=1500 and a["score"]>=7 else ("ok" if long_edge>=1000 and a["score"]>=5 else "static-only")
    if anim=="good": apps.append("animated-sequence")
    if haz: note.append(f"terrain hazard: {haz}")
    if login=="primary": note.append("humanistic portrait/figure suited to a login hero visual")
    return {"file":f,"culture_values":vals[:5],"applications":apps[:8],"history_phase":(hist[0] if hist else ""),
            "history_note":(hist[1] if hist else ""),"login_screen_fit":login,"orientation":orient,"aspect_ratio":ar,
            "animation_fit":anim,"scenarios":scen,"terrain_hazard":haz or "","culture_note":"; ".join(note)}
if __name__=="__main__":
    out=[culture(f) for f in man if f in ann]
    open(A+"/culture_tags.jsonl","w").writelines(json.dumps(o,ensure_ascii=False)+"\n" for o in out)
    import collections
    print(len(out)); print(collections.Counter(o["login_screen_fit"] for o in out)); print(collections.Counter(tuple(o["scenarios"]) for o in out))
    print(collections.Counter(v for o in out for v in o["culture_values"]).most_common())
