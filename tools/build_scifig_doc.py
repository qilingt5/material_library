"""Write SCIENCE_FIGURES.md from assets/science_figures/reviews.json."""
import json, os, re, collections
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=json.load(open(ROOT+"/assets/science_figures/reviews.json")); F=D["figures"]; BY={x["subject"]:x for x in F}
SIZE={r["file"]:(r["width"],r["height"]) for r in map(json.loads,open(ROOT+"/assets/manifest.jsonl")) if r["group"]=="science_figures"}
THEMES=[("distributions","Distributions","How are values spread, and do groups differ?"),("relationships","Relationships","How does one measure change with another?"),
 ("time-series","Time series","What changed, and when?"),("intervals-and-evidence","Intervals and evidence","How large is the effect, and how sure are we?"),
 ("matrices-and-heatmaps","Matrices and heatmaps","Which pairs stand out in a large grid?"),("sets-flows-and-parts","Sets, flows and parts","What overlaps, where does it go, what is it made of?"),
 ("networks-and-trees","Networks and trees","What is connected or descended from what?"),("circular","Circular charts","Is the data itself circular, or are there many cross-links?"),
 ("maps","Maps and sections","Where does it happen?"),("genome-scale","Genome-scale plots","Which few of a million tests matter?"),
 ("embeddings","Embeddings","Which items are alike?"),("fields-and-phases","Fields and phases","Which state holds under which conditions?"),("schematics","Schematics","How does it work, and what was done?")]
def anchor(x): return x["pmcid"].lower()
def L(*subs):
    """Links to reviews by the start of their subject; fails loudly on a typo."""
    o=[]
    for s in subs:
        m=[x for x in F if x["subject"].startswith(s)]; assert len(m)==1,(s,len(m))
        o.append(f"[{m[0]['subject']}](#{anchor(m[0])})")
    return "; ".join(o)
def lic(x): return f"[{x['license']}]({x['license_url']})"
assert len({anchor(x) for x in F})==len(F)
assert {x["theme"] for x in F}=={t for t,_,_ in THEMES}
n=len(F); nl=collections.Counter(x["license"] for x in F); web=[x for x in F if x["changes"].startswith("PMC")]
# Which chart in filters/charts draws each form. Forms that are not listed need images, 3D or hand drawing.
def draw(x):
    c=DRAW.get(x['form']); return f"\n- **Draw this form:** `{c}` in the [chart toolkit](filters/CHARTS.md)" if c else ''
DRAW={"ridgeline":"ridgeline","raincloud":"raincloud","violin-and-ecdf":"ecdf","half-violin-strip":"raincloud","jitter-with-median":"raincloud","violin":"raincloud","scatter-with-smooth":"scatter","scatter-with-regression":"scatter","scatter-with-marginals":"scatter","small-multiple-regression":"scatter","ordination":"scatter","ordination-spider":"scatter","small-multiples":"smallMultiples","highlighted-line":"line","direct-labelled-curves":"line","line-with-ribbon":"line","stacked-panels":"line","stacked-area":"stackedArea","model-effects":"line","raster-with-rate":"eventRaster","lollipop-composite":"lollipop","lollipop":"lollipop","lollipop-two-sided":"lollipop","waterfall":"waterfall","swimmer":"swimmer","forest-plot":"forest","funnel-plot":"funnel","cumulative-incidence":"survival","kaplan-meier":"survival","correlation-triangle":"heatmap","clustered-heatmap":"heatmap","discrete-matrix":"heatmap","annotated-grid":"heatmap","rank-heatmap":"heatmap","dot-matrix":"dotMatrix","upset":"upset","composite-bars":"bars","sankey":"sankey","alluvial":"sankey","sunburst":"sunburst","network-series":"network","circular-tree":"tree","circular-dendrogram":"tree","tree-with-icon-table":"tree","circos-links":"chord","chord-with-boxplot":"chord","wind-rose":"rose","rose-small-multiples":"rose","polar-histogram":"rose","radar":"radar","radar-grid":"radar","choropleth-with-points":"map","field-with-contour":"field","section-small-multiples":"field","manhattan":"manhattan","mirrored-manhattan":"manhattan","manhattan-broken-axis":"manhattan","volcano":"volcano","bubble-volcano":"volcano","method-comparison":"scatter","phase-diagram":"phase","region-map":"phase","energy-and-phase":"phase","spectrogram":"field","spectrogram-composite":"field","swimlane-workflow":"flowchart","inclusion-flowchart":"flowchart"}
o=[f"""# Scientific figures: plotting and design review

**{n} published figures** in `assets/science_figures/`, from {len({x['pmcid'] for x in F})} articles in {len({x['journal'] for x in F})} journals ({min(x['year'] for x in F)}–{max(x['year'] for x in F)}). Each one is reviewed for how it is plotted, why the design works and what to avoid when copying it.

The reviews are one reader's judgement of the design. They say nothing about the quality of the research. To judge a result, read the article.

## Preview
"""]
pv=["Ridgeline of mismatch","Pressure response to 25","Genome scan for Raynaud","Agreement between AI","Monthly ocean","Receptor level"]
o.append(" ".join(f'<img src="assets/{BY_["file"]}" width="270">' for BY_ in [[x for x in F if x["subject"].startswith(s)][0] for s in pv])+"\n")
o.append("## What is here\n\n| Theme | Question it answers | Figures | Forms |\n|---|---|---|---|")
for t,name,q in THEMES:
    X=[x for x in F if x["theme"]==t]; o.append(f"| [{name}](#{re.sub('[^a-z0-9 -]','',name.lower()).replace(' ','-')}) | {q} | {len(X)} | {', '.join(dict.fromkeys(x['form'].replace('-',' ') for x in X))} |")
o.append(f"""
## Main findings

### Choosing a form

| If the question is | Use | Example |
|---|---|---|
| Do a few groups differ, with few samples? | Raw points plus a median, or a raincloud | {L("Raincloud of entropy")} |
| How does a distribution shift across ordered groups? | Ridgeline | {L("Ridgeline of mismatch")} |
| Does one pattern repeat in many cases? | Small multiples on one scale | {L("Pressure response to 25")} |
| How big is each effect, and how certain? | Forest plot with the numbers beside it | {L("Gene effects on three")} |
| How did each individual respond? | Sorted waterfall or swimmer bars | {L("Best tumour-size","Time on treatment")} |
| How do more than three sets overlap? | UpSet plot, not a Venn diagram | {L("Gene overlaps across")} |
| Where were records lost? | Sankey with exits | {L("Where sequencing reads")} |
| Which few of a million tests matter? | Manhattan plot with muted background | {L("Genome scan for Raynaud")} |
| Is the variable a direction? | Polar chart; otherwise use straight axes | {L("GPS direction error")} |

### Design habits worth copying

1. **Show the raw data behind the summary.** Points, spikes or individual patients let the reader check the summary. {L("Spike rasters","Raincloud of entropy","Root-order")}.
2. **Use grey for context and one accent for the message.** {L("Genome scan for Raynaud","Stop-codon scores","Brain routes")}.
3. **Draw the reference line.** Chance level, zero effect or a known true value turns a shape into a test. {L("Classifier accuracy","Change-point estimates","Information carried by touch")}.
4. **Label directly.** A name at the end of a line or beside a cluster removes the trip to the legend. {L("Protein degradation","Survival after surgery","Two states of tumour")}.
5. **Keep a colour's meaning fixed across panels.** {L("Peptides found","Energy curves and phase map","Microbe resilience")}.
6. **Pair a picture of the pattern with exact numbers.** {L("Gene effects on three","Correlation triangle for","Fates of tetraploid")}.
7. **Order rows on purpose.** Sort by value, time or a category the reader cares about. {L("Extreme events facing","Best tumour-size","Gene effects on three")}.
8. **Share an axis to make two datasets answer one question.** {L("Katydid ears","Body-shape genome scan","Two genome scans")}.
9. **Match the colour scale to the data.** One direction for amounts, two directions only around a real midpoint, steps for stepped data. {L("Amino-acid frequencies","Correlation triangle for","Which precursor pairs")}.
10. **Use small drawings where they carry information.** Species outlines, electrode maps and substrate sketches answer "what is this?" without a caption. {L("Brain connections by","Six EEG","Protein degradation")}.

### Recurring weaknesses

| Weakness | Why it matters | Seen in | Do this instead |
|---|---|---|---|
| Rainbow or red-green colour | Creates false edges, or fails for colour-blind readers | {L("Cell areas as tissue","Best tumour-size","Spread of West Nile")} | Viridis-type scale, or blue and orange |
| Two-direction scale with no midpoint | Suggests negative values that do not exist | {L("Sample correlation across")} | One-direction scale |
| Too many category colours | Nobody can match thirty shades to a key | {L("Cancer types under","Global syphilis")} | Label directly, group, or highlight a few |
| Smoothing beyond the data | Density tails show values nobody observed | {L("S-phase percentages","Raincloud of entropy")} | Trim the density, or show points only |
| Ratios on a linear axis | Halving looks smaller than doubling | {L("Gene effects on three")} | Log axis |
| Default tick values | 7.39 or 0.179 slow the reader down | {L("Paired funnel","Funnel plot with")} | Round numbers |
| Broken, cut or changing scales | Invite false comparison | {L("Genome scan across 45","CUT&Tag","Species richness")} | State it in the figure, or share one scale |
| Missing key, unit or axis title | The figure fails outside its article | {L("Gene overlaps across","Runx3","Spectrogram of willow")} | Test the figure without its caption |
| Overplotting | Dense areas become one solid mass | {L("Cities and regions","Diet ordination")} | Transparency, bins or hulls |
| Text too small | Lost in print and on slides | {L("From a knowledge graph","Sample correlation across")} | Fewer labels, larger type |

### Before you publish a figure

- Can a reader state the message in one sentence, without the caption?
- Does every colour mean one thing, and does the figure still work in greyscale?
- Are sample size, units and the type of error bar written on it?
- Are scales shared, or clearly marked where they are not?
- Is anything drawn that the data does not support, such as smoothed tails or layout distance?

## How the figures were chosen

- **Source:** a random sample of article records from the PubMed Central open-access datasets, then a search of figure captions by chart type. 401 candidates were viewed as contact sheets and {n} were kept for variety of form and for what they teach.
- **Bias:** PubMed Central is mainly biomedical, so physics, engineering and social science are thin. This is a teaching set and not a survey, so the lists above do not show how common a habit or a weakness is.
- **Image quality:** {n-len(web)} figures are cropped from the article PDF. The other {len(web)} are PMC's smaller web versions, about 650 to 760 pixels wide: {"; ".join(f"[{x['subject']}](#{anchor(x)})" for x in web)}.
- **Data:** `assets/science_figures/reviews.json` holds every review with its caption, citation, DOI and licence. Scores run from 1 to 10 and rate the figure as a design reference.

## Draw figures like these

The image toolkit can draw the main chart form of {sum(x['form'] in DRAW for x in F)} of these {n} figures from your own data, as editable SVG or as an image: see [filters/CHARTS.md](filters/CHARTS.md). Each review below names the chart to use.

## Licence and credit

{nl['CC BY 4.0']} figures are CC BY 4.0 and {nl['CC0 1.0']} are CC0 1.0. Articles with non-commercial, no-derivatives or share-alike terms were left out. **For CC BY figures, give the authors, article, licence link and a note of any change you make.** Ready-made lines are below each figure and in `assets/ATTRIBUTION.md`. All figures here were saved as JPEG, and most were cropped from a PDF.

Chart layouts are generally free to reuse as ideas. The images themselves are covered by the terms above.

NIH NLM NCBI PubMed Central (PMC) Article Datasets - Full-Text Biomedical and Life Sciences Journal Articles on AWS was accessed on {D['accessed']} from https://registry.opendata.aws/ncbi-pmc. The National Library of Medicine does not endorse this library, and the copies here may not match the latest version in PMC.

# Figure reviews
""")
for t,name,q in THEMES:
    o.append(f"## {name}\n\n*{q}*\n")
    for x in sorted((x for x in F if x["theme"]==t),key=lambda x:-x["score"]):
        w,h=SIZE[x["file"]]; w=min(620,int(520*w/h)); doi=f"https://doi.org/{x['doi']}"
        o.append(f"""<a id="{anchor(x)}"></a>
### {x['subject']}

<img src="assets/{x['file']}" width="{w}">

`{x['form']}` · score {x['score']:g}

- **Plotting approach:** {x['approach']}
- **Why it works:** {x['rationale']}
- **Watch out:** {x['watch_out']}{draw(x)}

<sub>{x['authors'].rstrip('.')}. {x['article']}. <i>{x['journal']}</i> {x['year']}, {x['figure']}. <a href="{doi}">{x['doi']}</a>. <a href="{x['license_url']}">{x['license']}</a>. Changes: {x['changes']}.</sub>
""")
open(ROOT+"/SCIENCE_FIGURES.md","w",encoding="utf-8").write("\n".join(o))
print("figures",n,"web-size",len(web),dict(nl))
