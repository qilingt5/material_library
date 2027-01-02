# Scientific figures: plotting and design review

**100 published figures** in `assets/science_figures/`, from 100 articles in 27 journals (2017–2025). Each one is reviewed for how it is plotted, why the design works and what to avoid when copying it.

The reviews are one reader's judgement of the design. They say nothing about the quality of the research. To judge a result, read the article.

## Preview

<img src="assets/science_figures/distributions/pmc10924453_Ridgeline_of_mismatch_counts_by_SNP_distance.jpg" width="270"> <img src="assets/science_figures/time-series/pmc10550830_Pressure_response_to_25_volcanic_eruptions.jpg" width="270"> <img src="assets/science_figures/genome-scale/pmc10570309_Genome_scan_for_Raynaud_s_phenomenon.jpg" width="270"> <img src="assets/science_figures/sets-flows-and-parts/pmc8870572_Agreement_between_AI_and_radiologist_readings.jpg" width="270"> <img src="assets/science_figures/maps/pmc10762209_Monthly_ocean_current_cross_sections.jpg" width="270"> <img src="assets/science_figures/matrices-and-heatmaps/pmc11742018_Receptor_level_virus_load_and_disease_ranks_by_animal.jpg" width="270">

## What is here

| Theme | Question it answers | Figures | Forms |
|---|---|---|---|
| [Distributions](#distributions) | How are values spread, and do groups differ? | 10 | ridgeline, violin with image maps, raincloud, violin and ecdf, half violin strip, jitter with median, violin |
| [Relationships](#relationships) | How does one measure change with another? | 7 | scatter with smooth, scatter with regression, scatter with marginals, small multiple regression, ordination, ordination spider |
| [Time series](#time-series) | What changed, and when? | 9 | small multiples, highlighted line, direct labelled curves, line with ribbon, stacked panels, stacked area, model effects, line with inset, raster with rate |
| [Intervals and evidence](#intervals-and-evidence) | How large is the effect, and how sure are we? | 13 | lollipop composite, lollipop, lollipop two sided, waterfall, swimmer, forest plot, funnel plot, cumulative incidence, kaplan meier, predictive check |
| [Matrices and heatmaps](#matrices-and-heatmaps) | Which pairs stand out in a large grid? | 9 | correlation triangle, clustered heatmap, discrete matrix, annotated grid, dot matrix, rank heatmap |
| [Sets, flows and parts](#sets-flows-and-parts) | What overlaps, where does it go, what is it made of? | 9 | upset, composite bars, sankey, alluvial, network to sankey, sunburst, treemap |
| [Networks and trees](#networks-and-trees) | What is connected or descended from what? | 7 | network series, spatial tree, circular tree, facing trees, tree with icon table, tree with images, circular dendrogram |
| [Circular charts](#circular-charts) | Is the data itself circular, or are there many cross-links? | 9 | circos links, chord with boxplot, synteny, wind rose, rose small multiples, radar grid, radar, circular manhattan, polar histogram |
| [Maps and sections](#maps-and-sections) | Where does it happen? | 7 | multi layer map, heat map grid, choropleth with points, direction map, field with contour, section small multiples, bathymetry |
| [Genome-scale plots](#genome-scale-plots) | Which few of a million tests matter? | 5 | manhattan, mirrored manhattan, manhattan broken axis, volcano, bubble volcano |
| [Embeddings](#embeddings) | Which items are alike? | 3 | method comparison, embedding with heatmap, image embedding |
| [Fields and phases](#fields-and-phases) | Which state holds under which conditions? | 7 | phase diagram, region map, energy and phase, conceptual landscape, spectrogram, spectrogram composite |
| [Schematics](#schematics) | How does it work, and what was done? | 5 | swimlane workflow, annotated pipeline, summary model, inclusion flowchart, quadrant |

## Main findings

### Choosing a form

| If the question is | Use | Example |
|---|---|---|
| Do a few groups differ, with few samples? | Raw points plus a median, or a raincloud | [Raincloud of entropy by surgical adhesion grade](#pmc11198761) |
| How does a distribution shift across ordered groups? | Ridgeline | [Ridgeline of mismatch counts by SNP distance](#pmc10924453) |
| Does one pattern repeat in many cases? | Small multiples on one scale | [Pressure response to 25 volcanic eruptions](#pmc10550830) |
| How big is each effect, and how certain? | Forest plot with the numbers beside it | [Gene effects on three COVID-19 outcomes](#pmc10550956) |
| How did each individual respond? | Sorted waterfall or swimmer bars | [Best tumour-size change per patient](#pmc10924203); [Time on treatment for 45 patients](#pmc10762051) |
| How do more than three sets overlap? | UpSet plot, not a Venn diagram | [Gene overlaps across stages and populations](#pmc10166500) |
| Where were records lost? | Sankey with exits | [Where sequencing reads are lost during filtering](#pmc6196402) |
| Which few of a million tests matter? | Manhattan plot with muted background | [Genome scan for Raynaud's phenomenon](#pmc10570309) |
| Is the variable a direction? | Polar chart; otherwise use straight axes | [GPS direction error at six test points](#pmc6638960) |

### Design habits worth copying

1. **Show the raw data behind the summary.** Points, spikes or individual patients let the reader check the summary. [Spike rasters with smoothed firing rate](#pmc7029944); [Raincloud of entropy by surgical adhesion grade](#pmc11198761); [Root-order dissimilarity as jittered points with medians](#pmc8055976).
2. **Use grey for context and one accent for the message.** [Genome scan for Raynaud's phenomenon](#pmc10570309); [Stop-codon scores, treated against control](#pmc7544508); [Brain routes for recognising objects](#pmc8354632).
3. **Draw the reference line.** Chance level, zero effect or a known true value turns a shape into a test. [Classifier accuracy as rainclouds and trend lines](#pmc9192640); [Change-point estimates under rising noise: violins and ECDFs](#pmc10795988); [Information carried by touch-sensor types](#pmc9762576).
4. **Label directly.** A name at the end of a line or beside a cluster removes the trip to the legend. [Protein degradation curves with direct labels](#pmc6981147); [Survival after surgery by recurrence and risk score](#pmc5935683); [Two states of tumour cells from one patient](#pmc6520360).
5. **Keep a colour's meaning fixed across panels.** [Peptides found by mass-spectrometry method](#pmc10937930); [Energy curves and phase map of a superconductor](#pmc11696495); [Microbe resilience regions and response curves](#pmc6170546).
6. **Pair a picture of the pattern with exact numbers.** [Gene effects on three COVID-19 outcomes](#pmc10550956); [Correlation triangle for pleiotropy measures](#pmc10030035); [Fates of tetraploid cells through two divisions](#pmc7250578).
7. **Order rows on purpose.** Sort by value, time or a category the reader cares about. [Extreme events facing penguin species](#pmc12547633); [Best tumour-size change per patient](#pmc10924203); [Gene effects on three COVID-19 outcomes](#pmc10550956).
8. **Share an axis to make two datasets answer one question.** [Katydid ears tuned to bat calls](#pmc9519150); [Body-shape genome scan before and after correction](#pmc11065275); [Two genome scans as concentric rings](#pmc8055541).
9. **Match the colour scale to the data.** One direction for amounts, two directions only around a real midpoint, steps for stepped data. [Amino-acid frequencies in protein regions](#pmc6675126); [Correlation triangle for pleiotropy measures](#pmc10030035); [Which precursor pairs react, and at what temperature](#pmc10618174).
10. **Use small drawings where they carry information.** Species outlines, electrode maps and substrate sketches answer "what is this?" without a caption. [Brain connections by distance and similarity in four species](#pmc6456226); [Six EEG measures against age](#pmc9410707); [Protein degradation curves with direct labels](#pmc6981147).

### Recurring weaknesses

| Weakness | Why it matters | Seen in | Do this instead |
|---|---|---|---|
| Rainbow or red-green colour | Creates false edges, or fails for colour-blind readers | [Cell areas as tissue maps, violins and a size-DNA scatter](#pmc12599956); [Best tumour-size change per patient](#pmc10924203); [Spread of West Nile virus across North America](#pmc7648063) | Viridis-type scale, or blue and orange |
| Two-direction scale with no midpoint | Suggests negative values that do not exist | [Sample correlation across three embryonic tissues](#pmc6860989) | One-direction scale |
| Too many category colours | Nobody can match thirty shades to a key | [Cancer types under three embedding methods](#pmc11157742); [Global syphilis genomes with location rings](#pmc8612932) | Label directly, group, or highlight a few |
| Smoothing beyond the data | Density tails show values nobody observed | [S-phase percentages across twelve student-run replicates](#pmc10868854); [Raincloud of entropy by surgical adhesion grade](#pmc11198761) | Trim the density, or show points only |
| Ratios on a linear axis | Halving looks smaller than doubling | [Gene effects on three COVID-19 outcomes](#pmc10550956) | Log axis |
| Default tick values | 7.39 or 0.179 slow the reader down | [Paired funnel plots for two resistance outcomes](#pmc11661791); [Funnel plot with filled-in missing studies](#pmc7029938) | Round numbers |
| Broken, cut or changing scales | Invite false comparison | [Genome scan across 45 traits](#pmc7902658); [CUT&Tag reproducibility and efficiency](#pmc6488672); [Species richness of mammals and birds](#pmc7545165) | State it in the figure, or share one scale |
| Missing key, unit or axis title | The figure fails outside its article | [Gene overlaps across stages and populations](#pmc10166500); [Runx3 target genes](#pmc11729954); [Spectrogram of willow tit calls](#pmc5493917) | Test the figure without its caption |
| Overplotting | Dense areas become one solid mass | [Cities and regions committed to climate action](#pmc7648009); [Diet ordination with lines to site centroids](#pmc10170347) | Transparency, bins or hulls |
| Text too small | Lost in print and on slides | [From a knowledge graph to two drug pathways](#pmc8906585); [Sample correlation across three embryonic tissues](#pmc6860989) | Fewer labels, larger type |

### Before you publish a figure

- Can a reader state the message in one sentence, without the caption?
- Does every colour mean one thing, and does the figure still work in greyscale?
- Are sample size, units and the type of error bar written on it?
- Are scales shared, or clearly marked where they are not?
- Is anything drawn that the data does not support, such as smoothed tails or layout distance?

## How the figures were chosen

- **Source:** a random sample of article records from the PubMed Central open-access datasets, then a search of figure captions by chart type. 401 candidates were viewed as contact sheets and 100 were kept for variety of form and for what they teach.
- **Bias:** PubMed Central is mainly biomedical, so physics, engineering and social science are thin. This is a teaching set and not a survey, so the lists above do not show how common a habit or a weakness is.
- **Image quality:** 91 figures are cropped from the article PDF. The other 9 are PMC's smaller web versions, about 650 to 760 pixels wide: [Stop-codon scores, treated against control](#pmc7544508); [Six EEG measures against age](#pmc9410707); [Cortical stripe measures with significance marks](#pmc9995117); [Global HIV incidence, prevalence, deaths and treatment](#pmc6934077); [Meta-analysis of workplace deaths among migrant workers](#pmc11868777); [Sample correlation across three embryonic tissues](#pmc6860989); [Muscle-marker expression by cell cluster](#pmc8691832); [Fates of tetraploid cells through two divisions](#pmc7250578); [Dendrogram of 161 mouse samples](#pmc9833826).
- **Data:** `assets/science_figures/reviews.json` holds every review with its caption, citation, DOI and licence. Scores run from 1 to 10 and rate the figure as a design reference.

## Draw figures like these

The image toolkit can draw the main chart form of 80 of these 100 figures from your own data, as editable SVG or as an image: see [filters/CHARTS.md](filters/CHARTS.md). Each review below names the chart to use.

## Licence and credit

98 figures are CC BY 4.0 and 2 are CC0 1.0. Articles with non-commercial, no-derivatives or share-alike terms were left out. **For CC BY figures, give the authors, article, licence link and a note of any change you make.** Ready-made lines are below each figure and in `assets/ATTRIBUTION.md`. All figures here were saved as JPEG, and most were cropped from a PDF.

Chart layouts are generally free to reuse as ideas. The images themselves are covered by the terms above.

NIH NLM NCBI PubMed Central (PMC) Article Datasets - Full-Text Biomedical and Life Sciences Journal Articles on AWS was accessed on 2027-01-02 from https://registry.opendata.aws/ncbi-pmc. The National Library of Medicine does not endorse this library, and the copies here may not match the latest version in PMC.

# Figure reviews

## Distributions

*How are values spread, and do groups differ?*

<a id="pmc10924453"></a>
### Ridgeline of mismatch counts by SNP distance

<img src="assets/science_figures/distributions/pmc10924453_Ridgeline_of_mismatch_counts_by_SNP_distance.jpg" width="620">

`ridgeline` · score 9

- **Plotting approach:** Six density curves share one x-axis, offset vertically by SNP distance, ordered 0 to 5 and filled with a sequential viridis ramp.
- **Why it works:** The offset turns six overlapping densities into one diagonal shift that reads at a glance. Colour repeats the row order, so it strengthens the sequence instead of adding a new variable.
- **Watch out:** Overlap hides the base of each rear curve, and density height has no scale. Use it for shape and shift, not for reading values.
- **Draw this form:** `ridgeline` in the [chart toolkit](filters/CHARTS.md)

<sub>Leonardo de Oliveira Martins, Alison E. Mather, Andrew J. Page. Scalable neighbour search and alignment with uvaia. <i>PeerJ</i> 2024, Figure 2. <a href="https://doi.org/10.7717/peerj.16890">10.7717/peerj.16890</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10795988"></a>
### Change-point estimates under rising noise: violins and ECDFs

<img src="assets/science_figures/distributions/pmc10795988_Change_point_estimates_under_rising_noise_violins_and_ECDFs.jpg" width="620">

`violin-and-ecdf` · score 9

- **Plotting approach:** Horizontal violins stacked by noise level beside cumulative step curves in the same colours, with the true change point as a dashed line in both.
- **Why it works:** Two views of one result: violins show spread and shape, cumulative curves allow exact comparison. Shared colour and a shared truth line tie them together.
- **Watch out:** The seven-step spectral palette is less orderly than a single-hue ramp for an ordered variable.
- **Draw this form:** `ecdf` in the [chart toolkit](filters/CHARTS.md)

<sub>Yong-Jin Huang, Chun-Wei Chang, Chih-hao Hsieh. Detecting shifts in nonlinear dynamics using Empirical Dynamic Modeling with Nested-Library Analysis. <i>PLoS Comput Biol</i> 2024, Fig 6. <a href="https://doi.org/10.1371/journal.pcbi.1011759">10.1371/journal.pcbi.1011759</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10868854"></a>
### S-phase percentages across twelve student-run replicates

<img src="assets/science_figures/distributions/pmc10868854_S_phase_percentages_across_twelve_student_run_replicates.jpg" width="620">

`half-violin-strip` · score 8.5

- **Plotting approach:** One narrow facet per replicate with points, a large median dot and a half-violin; colour runs from blue to green through time.
- **Why it works:** Facet strips replace a crowded axis and the larger median dot gives one value to follow from left to right. The colour ramp encodes time order.
- **Watch out:** Densities from about ten points are mostly smoothing, and some run below 0%, which is impossible here. Bound the kernel or show points only.
- **Draw this form:** `raincloud` in the [chart toolkit](filters/CHARTS.md)

<sub>Joachim Goedhart. Studentsourcing—Aggregating and reusing data from a practical cell biology course. <i>PLoS Comput Biol</i> 2024, Fig 5. <a href="https://doi.org/10.1371/journal.pcbi.1011836">10.1371/journal.pcbi.1011836</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc12599956"></a>
### Cell areas as tissue maps, violins and a size-DNA scatter

<img src="assets/science_figures/distributions/pmc12599956_Cell_areas_as_tissue_maps_violins_and_a_size_DNA_scatter.jpg" width="620">

`violin-with-image-maps` · score 8

- **Plotting approach:** Segmented tissue is coloured by cell area beside violins with every cell drawn as a dot, then a scatter of cell area against nuclear signal.
- **Why it works:** Spatial map, distribution and mechanism use the same measure, so the reader can move from where to how much to why. Green and purple keep the same meaning in both charts.
- **Watch out:** The maps use a rainbow (jet) scale, which creates false edges. A perceptually even map such as viridis would be safer.

<sub>Frances K. Clark, Gauthier Weissbart, Xihang Wang et al. A common pathway controls cell size in the sepal and leaf epidermis leading to a nonrandom pattern of giant cells. <i>PLoS Biol</i> 2025, Fig 2. <a href="https://doi.org/10.1371/journal.pbio.3003469">10.1371/journal.pbio.3003469</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc9192640"></a>
### Classifier accuracy as rainclouds and trend lines

<img src="assets/science_figures/distributions/pmc9192640_Classifier_accuracy_as_rainclouds_and_trend_lines.jpg" width="620">

`raincloud` · score 8

- **Plotting approach:** Half-violin, box and raw points per condition, with group means joined across algorithms and a dashed chance line at 50%.
- **Why it works:** The raincloud shows shape, summary and raw data together. The chance line gives every panel the same test: is this above guessing?
- **Watch out:** Panel c packs twelve rainclouds into one axis, so the densities become slivers. Split it or drop one layer.
- **Draw this form:** `raincloud` in the [chart toolkit](filters/CHARTS.md)

<sub>Angela I. Renton, David R. Painter, Jason B. Mattingley. Optimising the classification of feature-based attention in frequency-tagged electroencephalography data. <i>Sci Data</i> 2022, Fig. 5. <a href="https://doi.org/10.1038/s41597-022-01398-z">10.1038/s41597-022-01398-z</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc11198761"></a>
### Raincloud of entropy by surgical adhesion grade

<img src="assets/science_figures/distributions/pmc11198761_Raincloud_of_entropy_by_surgical_adhesion_grade.jpg" width="535">

`raincloud` · score 8

- **Plotting approach:** Half-violin, box plot and jittered points for three ordered grades in a single hue, with one comparison bracket.
- **Why it works:** One colour is enough because the x-axis already names the groups. Showing every point makes the small sample honest.
- **Watch out:** Boxes overlap the density and the points. The density tails also extend past the data, which suggests values nobody observed.
- **Draw this form:** `raincloud` in the [chart toolkit](filters/CHARTS.md)

<sub>Keni Zheng, Matthew C. Murphy, Emanuele Camerucci et al. Improved quantification of tumor adhesion in meningiomas using MR elastography-based slip interface imaging. <i>PLoS One</i> 2024, Fig 3. <a href="https://doi.org/10.1371/journal.pone.0305247">10.1371/journal.pone.0305247</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc11661606"></a>
### Heritability across six phenotype definitions

<img src="assets/science_figures/distributions/pmc11661606_Heritability_across_six_phenotype_definitions.jpg" width="620">

`raincloud` · score 8

- **Plotting approach:** Rainclouds for six methods in a green, blue and red family palette, where related methods share a hue.
- **Why it works:** Hue families group the methods before any label is read, and the raw points reveal how unequal the group sizes are.
- **Watch out:** The palest group nearly disappears on white, and the axis labels are small for the width.
- **Draw this form:** `raincloud` in the [chart toolkit](filters/CHARTS.md)

<sub>Meng Yuan, Seppe Goovaerts, Michiel Vanneste et al. Mapping genes for human face shape: Exploration of univariate phenotyping strategies. <i>PLoS Comput Biol</i> 2024, Fig 2. <a href="https://doi.org/10.1371/journal.pcbi.1012617">10.1371/journal.pcbi.1012617</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc8055976"></a>
### Root-order dissimilarity as jittered points with medians

<img src="assets/science_figures/distributions/pmc8055976_Root_order_dissimilarity_as_jittered_points_with_medians.jpg" width="620">

`jitter-with-median` · score 7.5

- **Plotting approach:** Faded jittered points behind a solid centre marker with standard-error bars for three groups.
- **Why it works:** Transparency pushes raw data into the background, so the summary reads first while the spread stays visible.
- **Watch out:** The tiny error bars describe the precision of the centre, not the spread, and the legend repeats the axis labels.
- **Draw this form:** `raincloud` in the [chart toolkit](filters/CHARTS.md)

<sub>William L. King, Caylon F. Yates, Jing Guo et al. The hierarchy of root branching order determines bacterial composition, microbial carrying capacity and microbial filtering. <i>Commun Biol</i> 2021, Fig. 3. <a href="https://doi.org/10.1038/s42003-021-01988-4">10.1038/s42003-021-01988-4</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc7544508"></a>
### Stop-codon scores, treated against control

<img src="assets/science_figures/distributions/pmc7544508_Stop_codon_scores_treated_against_control.jpg" width="597">

`violin` · score 7.5

- **Plotting approach:** Violins with median and quartile lines, treatment in orange and control in grey, split by a divider with a zero line.
- **Why it works:** Grey for the control and one accent for the treatment puts attention where the claim is. The zero line gives the log ratio a natural reference.
- **Watch out:** Star brackets sit above the frame and take as much room as the data. Exact values in a table would be clearer.
- **Draw this form:** `raincloud` in the [chart toolkit](filters/CHARTS.md)

<sub>Kyle Mangano, Tanja Florin, Xinhao Shao et al. Genome-wide effects of the antimicrobial peptide apidaecin on translation termination in bacteria. <i>eLife</i> 2020, Figure 3—figure supplement 2. <a href="https://doi.org/10.7554/eLife.62655">10.7554/eLife.62655</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: PMC web version, saved as JPEG.</sub>

<a id="pmc11065424"></a>
### Two outlined violins of class balance

<img src="assets/science_figures/distributions/pmc11065424_Two_outlined_violins_of_class_balance.jpg" width="620">

`violin` · score 7

- **Plotting approach:** Two unfilled violins with the sample size written in each axis label.
- **Why it works:** Minimal ink suits a two-group comparison, and n in the label is a habit worth copying.
- **Watch out:** There is no median, quartile or point layer, so the reader sees shape but cannot read a typical value.
- **Draw this form:** `raincloud` in the [chart toolkit](filters/CHARTS.md)

<sub>David Geller-McGrath, Kishori M Konwar, Virginia P Edgcomb et al. Predicting metabolic modules in incomplete bacterial genomes with MetaPathPredict. <i>eLife</i> 2024, Appendix 1—figure 3. <a href="https://doi.org/10.7554/eLife.85749">10.7554/eLife.85749</a>. <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

## Relationships

*How does one measure change with another?*

<a id="pmc9410549"></a>
### Urban-rural hypertension gap against development

<img src="assets/science_figures/relationships/pmc9410549_Urban_rural_hypertension_gap_against_development.jpg" width="520">

`scatter-with-smooth` · score 9

- **Plotting approach:** Bubble scatter with fitted curves and confidence ribbons on top; fitted prevalence for each setting below, for two predictors.
- **Why it works:** The top row plots the difference directly, with a dashed line at zero. The bottom row explains that difference by showing both parts.
- **Watch out:** The green and blue ribbons overlap into a third colour, and the bubble size has no key.
- **Draw this form:** `scatter` in the [chart toolkit](filters/CHARTS.md)

<sub>Otavio T. Ranzani, Anjani Kalra, Chiara Di Girolamo et al. Urban-rural differences in hypertension prevalence in low-income and middle-income countries, 1990–2020: A systematic review and meta-analysis. <i>PLoS Med</i> 2022, Fig 3. <a href="https://doi.org/10.1371/journal.pmed.1004079">10.1371/journal.pmed.1004079</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10716640"></a>
### Hormone level against body condition in three stick-nest rat populations

<img src="assets/science_figures/relationships/pmc10716640_Hormone_level_against_body_condition_in_three_stick_nest_rat.jpg" width="620">

`scatter-with-regression` · score 8

- **Plotting approach:** Scatter with one regression line and grey confidence band per population, in three viridis colours that differ in lightness.
- **Why it works:** Lightness differences keep the groups apart even in greyscale. Neutral grey bands keep the focus on the lines.
- **Watch out:** Identical grey bands cannot be matched to their lines where they cross. Tint each band with its group colour.
- **Draw this form:** `scatter` in the [chart toolkit](filters/CHARTS.md)

<sub>Kelly S. Williams-Kelly, Laurence Berry, Kim Branch et al. Physiological response after translocation differs between source populations in a threatened mammal. <i>R Soc Open Sci</i> 2023, Figure 3. <a href="https://doi.org/10.1098/rsos.230836">10.1098/rsos.230836</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6456226"></a>
### Brain connections by distance and similarity in four species

<img src="assets/science_figures/relationships/pmc6456226_Brain_connections_by_distance_and_similarity_in_four_species.jpg" width="511">

`scatter-with-marginals` · score 8

- **Plotting approach:** Four scatter panels with density curves in both margins, purple for present and teal for absent, and a small brain outline per species.
- **Why it works:** Marginal curves separate the two effects that overlap in the cloud. Icons identify each species faster than a title would.
- **Watch out:** Marginal curves hang downward and outward with no scale, and dense areas overplot.
- **Draw this form:** `scatter` in the [chart toolkit](filters/CHARTS.md)

<sub>Alexandros Goulas, Piotr Majka, Marcello G. P. Rosa et al. A blueprint of mammalian cortical connectomes. <i>PLoS Biol</i> 2019, Fig 2. <a href="https://doi.org/10.1371/journal.pbio.2005346">10.1371/journal.pbio.2005346</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc12048509"></a>
### Promoter occupancy against initiation time in fly and mouse

<img src="assets/science_figures/relationships/pmc12048509_Promoter_occupancy_against_initiation_time_in_fly_and_mouse.jpg" width="528">

`scatter-with-marginals` · score 8

- **Plotting approach:** Transparent points with filled marginal densities on the top and right, in two colours.
- **Why it works:** The joint view shows the curved relationship and the margins show that the species differ mainly in occupancy.
- **Watch out:** The legend shows transparent dots that are hard to match, and heavy overlap merges into a solid band.
- **Draw this form:** `scatter` in the [chart toolkit](filters/CHARTS.md)

<sub>Kasit Chatsirisupachai, Christina J I Moene, Rozemarijn Kleinendorst et al. Mouse promoters are characterised by low occupancy and high turnover of RNA polymerase II. <i>Mol Syst Biol</i> 2025, Figure EV5. <a href="https://doi.org/10.1038/s44320-025-00094-5">10.1038/s44320-025-00094-5</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc11166948"></a>
### PCA of samples before and after spaceflight

<img src="assets/science_figures/relationships/pmc11166948_PCA_of_samples_before_and_after_spaceflight.jpg" width="620">

`ordination` · score 7.5

- **Plotting approach:** Two-colour PCA with variance explained in the axis titles and large plain markers.
- **Why it works:** Variance in the axis labels tells the reader how much to trust the picture. Orange and blue stay distinct for colour-blind readers.
- **Watch out:** The two axes are not on equal scale, which distorts distances. Points from the same person could be linked.
- **Draw this form:** `scatter` in the [chart toolkit](filters/CHARTS.md)

<sub>Josef Borg, Conor Loy, JangKeun Kim et al. Spatiotemporal expression and control of haemoglobin in space. <i>Nat Commun</i> 2024, Fig. 8. <a href="https://doi.org/10.1038/s41467-024-49289-8">10.1038/s41467-024-49289-8</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc9410707"></a>
### Six EEG measures against age

<img src="assets/science_figures/relationships/pmc9410707_Six_EEG_measures_against_age.jpg" width="620">

`small-multiple-regression` · score 7

- **Plotting approach:** Six equal scatter panels with the same x-axis and one red fit each, plus a head diagram marking the electrodes.
- **Why it works:** Repeating one simple design lets the slopes be compared quickly, and the head diagram answers where the data came from.
- **Watch out:** There are no uncertainty bands and the labels are small at print size.
- **Draw this form:** `scatter` in the [chart toolkit](filters/CHARTS.md)

<sub>Marius Tröndle, Tzvetan Popov, Sabine Dziemian et al. Decomposing the role of alpha oscillations during brain maturation. <i>eLife</i> 2022, Figure 1—figure supplement 2. <a href="https://doi.org/10.7554/eLife.77571">10.7554/eLife.77571</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: PMC web version, saved as JPEG.</sub>

<a id="pmc10170347"></a>
### Diet ordination with lines to site centroids

<img src="assets/science_figures/relationships/pmc10170347_Diet_ordination_with_lines_to_site_centroids.jpg" width="620">

`ordination-spider` · score 7

- **Plotting approach:** Each individual is joined to its group centroid, so each group becomes a star.
- **Why it works:** The spokes show centre and spread at once and keep membership clear where groups overlap.
- **Watch out:** With this many spokes the lines dominate the points. Ellipses or hulls would be lighter.
- **Draw this form:** `scatter` in the [chart toolkit](filters/CHARTS.md)

<sub>Ewan H. Stenhouse, Paul Bellamy, Will Kirby et al. Herbivorous dietary selection shown by hawfinch (Coccothraustes coccothraustes) within mixed woodland habitats. <i>R Soc Open Sci</i> 2023, Figure 1. <a href="https://doi.org/10.1098/rsos.230156">10.1098/rsos.230156</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

## Time series

*What changed, and when?*

<a id="pmc10550830"></a>
### Pressure response to 25 volcanic eruptions

<img src="assets/science_figures/time-series/pmc10550830_Pressure_response_to_25_volcanic_eruptions.jpg" width="615">

`small-multiples` · score 9.5

- **Plotting approach:** A five-by-five grid of identical panels with median line, 5-95% band and sample ensemble members; fill colour encodes eruption size.
- **Why it works:** Identical scales make this a fair visual table. Colour carries a second variable across panels, and the year and magnitude sit in each strip title.
- **Watch out:** Most panels are close to zero, so the finding is a lack of pattern. Say so in the caption.
- **Draw this form:** `smallMultiples` in the [chart toolkit](filters/CHARTS.md)

<sub>Georgina Falster, Bronwen Konecky, Sloan Coats et al. Forced changes in the Pacific Walker circulation over the past millennium. <i>Nature</i> 2023, Extended Data Fig. 10. <a href="https://doi.org/10.1038/s41586-023-06447-0">10.1038/s41586-023-06447-0</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6981147"></a>
### Protein degradation curves with direct labels

<img src="assets/science_figures/time-series/pmc6981147_Protein_degradation_curves_with_direct_labels.jpg" width="620">

`direct-labelled-curves` · score 8.5

- **Plotting approach:** Raw points with fitted curves, each labelled at its end in the matching colour, and a drawing of the substrate above each panel.
- **Why it works:** Direct labels remove the legend lookup. The drawing shows what changed between the two panels.
- **Watch out:** Yellow text on white is hard to read, and red, green and orange are close for some readers.
- **Draw this form:** `line` in the [chart toolkit](filters/CHARTS.md)

<sub>Kirby Martinez-Fonts, Caroline Davis, Takuya Tomita et al. The proteasome 19S cap and its ubiquitin receptors provide a versatile recognition platform for substrates. <i>Nat Commun</i> 2020, Fig. 7. <a href="https://doi.org/10.1038/s41467-019-13906-8">10.1038/s41467-019-13906-8</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6934077"></a>
### Global HIV incidence, prevalence, deaths and treatment

<img src="assets/science_figures/time-series/pmc6934077_Global_HIV_incidence_prevalence_deaths_and_treatment.jpg" width="437">

`stacked-panels` · score 8.5

- **Plotting approach:** Four stacked panels on one shared time axis, each with its own y-scale, the same three colours and 95% uncertainty bands.
- **Why it works:** One time axis lets cause and effect be read vertically, and each measure keeps a scale that suits it.
- **Watch out:** The scales differ widely between panels, so heights must not be compared across them.
- **Draw this form:** `line` in the [chart toolkit](filters/CHARTS.md)

<sub>GBD 2017 HIV collaborators. Global, regional, and national incidence, prevalence, and mortality of HIV, 1980–2017, and forecasts to 2030, for 195 countries and territories: a systematic analysis for the Global Burden of Diseases, Injuries, and Risk Factors Study 2017. <i>Lancet HIV</i> 2019, Figure 1. <a href="https://doi.org/10.1016/S2352-3018(19)30196-1">10.1016/S2352-3018(19)30196-1</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: PMC web version, saved as JPEG.</sub>

<a id="pmc11527316"></a>
### Predicted chance of leaving by learning progress

<img src="assets/science_figures/time-series/pmc11527316_Predicted_chance_of_leaving_by_learning_progress.jpg" width="381">

`model-effects` · score 8.5

- **Plotting approach:** Model predictions at plus and minus one standard deviation, with ribbons, split into early and late sampling.
- **Why it works:** Colour and dash pattern both separate the lines, so the chart survives greyscale. Plotting predictions shows an interaction that coefficients would hide.
- **Watch out:** The y-range differs between rows, and no raw data shows where the model is supported.
- **Draw this form:** `line` in the [chart toolkit](filters/CHARTS.md)

<sub>Francesco Poli, Maran Koolen, Carlos A. Velázquez-Vargas et al. Autistic traits foster effective curiosity-driven exploration. <i>PLoS Comput Biol</i> 2024, Fig 4. <a href="https://doi.org/10.1371/journal.pcbi.1012453">10.1371/journal.pcbi.1012453</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc7029944"></a>
### Spike rasters with smoothed firing rate

<img src="assets/science_figures/time-series/pmc7029944_Spike_rasters_with_smoothed_firing_rate.jpg" width="620">

`raster-with-rate` · score 8.5

- **Plotting approach:** Twelve panels with one dot per spike in trial rows, a red smoothed rate on top and dashed lines marking the choice period.
- **Why it works:** Raw events and the summary share one time axis, so the reader can check the estimate against the data.
- **Watch out:** The rate axis is labelled but the trial axis is not, so the two readings need the caption.
- **Draw this form:** `eventRaster` in the [chart toolkit](filters/CHARTS.md)

<sub>Kang Li, Mikiko Kadohisa, Makoto Kusunoki et al. Distinguishing between parallel and serial processing in visual attention from neurobiological data. <i>R Soc Open Sci</i> 2020, Figure 2. <a href="https://doi.org/10.1098/rsos.191553">10.1098/rsos.191553</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10868779"></a>
### SARS-CoV-2 mutations by variant and continent

<img src="assets/science_figures/time-series/pmc10868779_SARS_CoV_2_mutations_by_variant_and_continent.jpg" width="620">

`stacked-area` · score 8

- **Plotting approach:** Stacked areas for the totals above, and small multiples by variant and by continent below.
- **Why it works:** The totals show successive waves and the small multiples give each group its own flat baseline.
- **Watch out:** Only the bottom layer of a stack has a flat baseline, and y-scales differ between rows.
- **Draw this form:** `stackedArea` in the [chart toolkit](filters/CHARTS.md)

<sub>Kieran D. Lamb, Martha M. Luka, Megan Saathoff et al. Mutational signature dynamics indicate SARS-CoV-2’s evolutionary capacity is driven by host antiviral molecules. <i>PLoS Comput Biol</i> 2024, Fig 5. <a href="https://doi.org/10.1371/journal.pcbi.1011795">10.1371/journal.pcbi.1011795</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc12614791"></a>
### Body-size records through 170 years of research

<img src="assets/science_figures/time-series/pmc12614791_Body_size_records_through_170_years_of_research.jpg" width="620">

`highlighted-line` · score 7.5

- **Plotting approach:** Coloured regional series behind a thick black global line, with labels at the line ends and small distribution icons by the axis.
- **Why it works:** The heavy black line separates the main story from its context. The small icons explain what positive and negative skewness look like.
- **Watch out:** Many thin colours cross heavily early on, and the end labels are tiny.
- **Draw this form:** `line` in the [chart toolkit](filters/CHARTS.md)

<sub>Adam Lindholm, Roger A. Close. Persistent body size bias in the fossil record of Cenozoic North American mammals. <i>Proc Biol Sci</i> 2025, Figure 2. <a href="https://doi.org/10.1098/rspb.2025.1780">10.1098/rspb.2025.1780</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc9995117"></a>
### Cortical stripe measures with significance marks

<img src="assets/science_figures/time-series/pmc9995117_Cortical_stripe_measures_with_significance_marks.jpg" width="522">

`line-with-ribbon` · score 7.5

- **Plotting approach:** Mean lines with ribbons, grey for the comparison and a colour for the focus group; stars sit on lines linking the two curves.
- **Why it works:** The grey baseline stays constant across all four panels, so the coloured deviation is the message.
- **Watch out:** The vertical significance lines look like error bars. Put the stars in a strip along the top.
- **Draw this form:** `line` in the [chart toolkit](filters/CHARTS.md)

<sub>Daniel Haenelt, Robert Trampel, Shahin Nasr et al. High-resolution quantitative and functional MRI indicate lower myelination of thin and thick stripes in human secondary visual cortex. <i>eLife</i> 2023, Figure 5—figure supplement 1. <a href="https://doi.org/10.7554/eLife.78756">10.7554/eLife.78756</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: PMC web version, saved as JPEG.</sub>

<a id="pmc9682303"></a>
### Fish shape disparity through time with an inset

<img src="assets/science_figures/time-series/pmc9682303_Fish_shape_disparity_through_time_with_an_inset.jpg" width="620">

`line-with-inset` · score 7.5

- **Plotting approach:** Step lines for three subfamilies and the whole family, with an inset that enlarges the small values.
- **Why it works:** The inset solves a scale problem without a broken axis or a log scale.
- **Watch out:** The family line is unlabelled in the legend, and the inset covers a fifth of the plot.

<sub>Corinthia R. Black, Jonathan W. Armbruster. Evolutionary integration and modularity in the diversity of the suckermouth armoured catfishes. <i>R Soc Open Sci</i> 2022, Figure 4. <a href="https://doi.org/10.1098/rsos.220713">10.1098/rsos.220713</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

## Intervals and evidence

*How large is the effect, and how sure are we?*

<a id="pmc12547633"></a>
### Extreme events facing penguin species

<img src="assets/science_figures/intervals-and-evidence/pmc12547633_Extreme_events_facing_penguin_species.jpg" width="457">

`lollipop-composite` · score 9

- **Plotting approach:** Mirrored densities above; below, one row per species with stacked shares and a min-max line, sea to the left and land to the right of zero.
- **Why it works:** The mirrored axis makes sea against land a left-right comparison. Rows are ordered by conservation status, which ties the data to its purpose.
- **Watch out:** Bars show shares and lines show magnitudes on one 0-1 axis, so the same position means two things.
- **Draw this form:** `lollipop` in the [chart toolkit](filters/CHARTS.md)

<sub>Míriam Gimeno, Francisco Ramírez, Marta Coll et al. Cumulative Extreme Events Threaten Penguin Habitats Across the Southern Hemisphere. <i>Glob Chang Biol</i> 2025, FIGURE 5. <a href="https://doi.org/10.1111/gcb.70562">10.1111/gcb.70562</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10924203"></a>
### Best tumour-size change per patient

<img src="assets/science_figures/intervals-and-evidence/pmc10924203_Best_tumour_size_change_per_patient.jpg" width="620">

`waterfall` · score 9

- **Plotting approach:** One bar per patient sorted from growth to shrinkage, coloured by clinical benefit, with labelled response thresholds.
- **Why it works:** Sorting turns individual outcomes into one readable curve. The labelled thresholds convert a percentage into a clinical category.
- **Watch out:** Red and green carry the key contrast. Blue and orange would be safer.
- **Draw this form:** `waterfall` in the [chart toolkit](filters/CHARTS.md)

<sub>Karlijn Verkerk, Birgit S. Geurts, Laurien J. Zeverijn et al. Cemiplimab in locally advanced or metastatic cutaneous squamous cell carcinoma: prospective real-world data from the DRUG Access Protocol. <i>Lancet Reg Health Eur</i> 2024, Fig. 2. <a href="https://doi.org/10.1016/j.lanepe.2024.100875">10.1016/j.lanepe.2024.100875</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10550956"></a>
### Gene effects on three COVID-19 outcomes

<img src="assets/science_figures/intervals-and-evidence/pmc10550956_Gene_effects_on_three_COVID_19_outcomes.jpg" width="620">

`forest-plot` · score 9

- **Plotting approach:** Grouped forest plot with one block per gene, three ordered outcomes each, a line at 1 and the exact numbers in columns on the right.
- **Why it works:** Chart and table share the same rows, so the pattern and the exact values are both there. Repeating the order in each block shows where the effect grows with severity.
- **Watch out:** Odds ratios are drawn on a linear axis. A log axis would treat 0.5 and 2 as equal effects.
- **Draw this form:** `forest` in the [chart toolkit](filters/CHARTS.md)

<sub>Tomoko Nakanishi, Julian Willett, Yossi Farjoun et al. Alternative splicing in lung influences COVID-19 severity and respiratory diseases. <i>Nat Commun</i> 2023, Fig. 3. <a href="https://doi.org/10.1038/s41467-023-41912-4">10.1038/s41467-023-41912-4</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc11743916"></a>
### Cervical lesions in vaccine-targeted and earlier cohorts

<img src="assets/science_figures/intervals-and-evidence/pmc11743916_Cervical_lesions_in_vaccine_targeted_and_earlier_cohorts.jpg" width="620">

`cumulative-incidence` · score 9

- **Plotting approach:** Rising cumulative incidence steps with confidence bands, and a table of people at risk and events under the same time axis.
- **Why it works:** Plotting incidence upward with a 0-3% axis shows a rare outcome that a survival curve near 100% would hide. The table shows how the evidence thins.
- **Watch out:** The short y-axis makes a small absolute risk look large, so state the percentages in the text.
- **Draw this form:** `survival` in the [chart toolkit](filters/CHARTS.md)

<sub>Abyan Irzaldy, Tine Jerman, Inge M.C.M. de Kok et al. Impact of a national HPV vaccination programme for preadolescent girls on cytology screening performance and CIN2+ incidence: five-year population-based cervical screening results from Slovenia. <i>Lancet Reg Health Eur</i> 2024, Fig. 2. <a href="https://doi.org/10.1016/j.lanepe.2024.101203">10.1016/j.lanepe.2024.101203</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc11868777"></a>
### Meta-analysis of workplace deaths among migrant workers

<img src="assets/science_figures/intervals-and-evidence/pmc11868777_Meta_analysis_of_workplace_deaths_among_migrant_workers.jpg" width="620">

`forest-plot` · score 8.5

- **Plotting approach:** Classic forest plot: study squares with intervals, a diamond for the pooled estimate, log axis and heterogeneity printed below.
- **Why it works:** The log axis makes ratios symmetric around 1 and the diamond separates the summary from the studies.
- **Watch out:** Small low-resolution source. With heterogeneity of 99%, the pooled diamond needs careful wording.
- **Draw this form:** `forest` in the [chart toolkit](filters/CHARTS.md)

<sub>Karen Lau, Robert Aldridge, Marie Norredam et al. Workplace mortality risk and social determinants among migrant workers: a systematic review and meta-analysis. <i>Lancet Public Health</i> 2019, Figure 2. <a href="https://doi.org/10.1016/S2468-2667(24)00226-3">10.1016/S2468-2667(24)00226-3</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: PMC web version, saved as JPEG.</sub>

<a id="pmc5935683"></a>
### Survival after surgery by recurrence and risk score

<img src="assets/science_figures/intervals-and-evidence/pmc5935683_Survival_after_surgery_by_recurrence_and_risk_score.jpg" width="620">

`kaplan-meier` · score 8.5

- **Plotting approach:** Two Kaplan-Meier panels with curves labelled directly, one p-value each and the number at risk below.
- **Why it works:** Direct labels, two colours and nothing extra. The pair shows that two different ways of splitting patients both separate them.
- **Watch out:** No confidence bands or censoring marks, although few patients remain by year ten.
- **Draw this form:** `survival` in the [chart toolkit](filters/CHARTS.md)

<sub>Sean P. Pitroda, Nikolai N. Khodarev, Lei Huang et al. Integrated molecular subtyping defines a curable oligometastatic state in colorectal liver metastasis. <i>Nat Commun</i> 2018, Fig. 1. <a href="https://doi.org/10.1038/s41467-018-04278-6">10.1038/s41467-018-04278-6</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc9422117"></a>
### Tumour shrinkage by HER2 mutation type

<img src="assets/science_figures/intervals-and-evidence/pmc9422117_Tumour_shrinkage_by_HER2_mutation_type.jpg" width="620">

`waterfall` · score 8

- **Plotting approach:** Sorted bars coloured by mutation subtype, with threshold lines and a results table set inside the empty corner.
- **Why it works:** The table uses space the sort leaves empty and puts exact numbers beside the picture.
- **Watch out:** Six colours over 33 bars make subtype patterns hard to see, and the threshold lines are not labelled.
- **Draw this form:** `waterfall` in the [chart toolkit](filters/CHARTS.md)

<sub>Guangjian Yang, Haiyan Xu, Yaning Yang et al. Pyrotinib combined with apatinib for targeting metastatic non-small cell lung cancer with HER2 alterations: a prospective, open-label, single-arm phase 2 study (PATHER2). <i>BMC Med</i> 2022, Fig. 1. <a href="https://doi.org/10.1186/s12916-022-02470-6">10.1186/s12916-022-02470-6</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10762051"></a>
### Time on treatment for 45 patients

<img src="assets/science_figures/intervals-and-evidence/pmc10762051_Time_on_treatment_for_45_patients.jpg" width="620">

`swimmer` · score 8

- **Plotting approach:** One horizontal bar per patient sorted by duration, with event symbols and a header band marking the two treatment phases.
- **Why it works:** Length shows duration and symbols show events, so a whole trial fits in one image without losing any patient.
- **Watch out:** Six small symbols are hard to tell apart. Use fewer, larger shapes.
- **Draw this form:** `swimmer` in the [chart toolkit](filters/CHARTS.md)

<sub>Mark C. Markowski, Mary-Ellen Taplin, Rahul Aggarwal et al. Bipolar androgen therapy plus nivolumab for patients with metastatic castration-resistant prostate cancer: the COMBAT phase II trial. <i>Nat Commun</i> 2024, Fig. 2. <a href="https://doi.org/10.1038/s41467-023-44514-2">10.1038/s41467-023-44514-2</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc7029938"></a>
### Funnel plot with filled-in missing studies

<img src="assets/science_figures/intervals-and-evidence/pmc7029938_Funnel_plot_with_filled_in_missing_studies.jpg" width="602">

`funnel-plot` · score 8

- **Plotting approach:** Effect against standard error with an inverted axis, a white funnel on grey, and open circles for imputed studies.
- **Why it works:** Shading outside the funnel makes outliers obvious. Open against filled circles separates estimated from observed.
- **Watch out:** The axis ticks (0.09, 0.179) are software defaults. Round numbers read faster.
- **Draw this form:** `funnel` in the [chart toolkit](filters/CHARTS.md)

<sub>J. P. Reynolds, K. Stautz, M. Pilling et al. Communicating the effectiveness and ineffectiveness of government policies and their impact on public support: a systematic review with meta-analysis. <i>R Soc Open Sci</i> 2020, Figure 2. <a href="https://doi.org/10.1098/rsos.190522">10.1098/rsos.190522</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6351525"></a>
### Predictive check of a drug-concentration model

<img src="assets/science_figures/intervals-and-evidence/pmc6351525_Predictive_check_of_a_drug_concentration_model.jpg" width="620">

`predictive-check` · score 8

- **Plotting approach:** Observed points and percentile lines over shaded model predictions on a log axis, with survival checks beside it.
- **Why it works:** Drawing observed lines over predicted bands turns model fit into a simple question: does the line stay inside the band?
- **Watch out:** Three line styles and two bands need the caption, and the quantification limit is labelled only by its acronym.

<sub>Palang Chotsiri, Issaka Zongo, Paul Milligan et al. Optimal dosing of dihydroartemisinin-piperaquine for seasonal malaria chemoprevention in young children. <i>Nat Commun</i> 2019, Fig. 1. <a href="https://doi.org/10.1038/s41467-019-08297-9">10.1038/s41467-019-08297-9</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc7071676"></a>
### Mutation counts along the AP4B1 protein

<img src="assets/science_figures/intervals-and-evidence/pmc7071676_Mutation_counts_along_the_AP4B1_protein.jpg" width="620">

`lollipop` · score 7.5

- **Plotting approach:** Lollipop heights count the reports at each position, above a bar of protein domains.
- **Why it works:** Thin stems keep neighbouring positions apart where bars would merge, and the domain bar gives position a meaning.
- **Watch out:** The stem line widths vary and the italic titles crowd the top edge.
- **Draw this form:** `lollipop` in the [chart toolkit](filters/CHARTS.md)

<sub>Wen-Cong Ruan, Jia Wang, Yong-Lin Yu et al. Novel variants in AP4B1 cause spastic tetraplegia, moderate psychomotor development delay and febrile seizures in a Chinese patient: a case report. <i>BMC Med Genet</i> 2020, Fig. 4. <a href="https://doi.org/10.1186/s12881-020-0988-3">10.1186/s12881-020-0988-3</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc9762605"></a>
### THPO variants above and below the gene model

<img src="assets/science_figures/intervals-and-evidence/pmc9762605_THPO_variants_above_and_below_the_gene_model.jpg" width="620">

`lollipop-two-sided` · score 7

- **Plotting approach:** Two disease groups sit on opposite sides of the same gene track, in black and red.
- **Why it works:** Using both sides of the track encodes the group by position, so colour is only a second cue.
- **Watch out:** The two transcripts use different numbering, and the symbol key is small.
- **Draw this form:** `lollipop` in the [chart toolkit](filters/CHARTS.md)

<sub>Seok Ryun Kwon, Man Jin Kim, Young-eun Lee et al. Novel THPO variant in hereditary thrombocytopenia: A potential candidate variant for predisposition to myeloid neoplasm. <i>PLoS One</i> 2022, Fig 6. <a href="https://doi.org/10.1371/journal.pone.0271624">10.1371/journal.pone.0271624</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc11661791"></a>
### Paired funnel plots for two resistance outcomes

<img src="assets/science_figures/intervals-and-evidence/pmc11661791_Paired_funnel_plots_for_two_resistance_outcomes.jpg" width="517">

`funnel-plot` · score 7

- **Plotting approach:** Two funnels with matching axes, shown side by side in greyscale.
- **Why it works:** Matching axes allow the two outcomes to be compared for asymmetry directly.
- **Watch out:** Ticks such as 7.39 and 54.60 are powers of e left unrounded. Relabel to 1, 10 and 100.
- **Draw this form:** `funnel` in the [chart toolkit](filters/CHARTS.md)

<sub>Berit Siedentop, Viacheslav N Kachalov, Christopher Witzany et al. The effect of combining antibiotics on resistance: A systematic review and meta-analysis. <i>eLife</i> 2024, Appendix 5—figure 1. <a href="https://doi.org/10.7554/eLife.93740">10.7554/eLife.93740</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

## Matrices and heatmaps

*Which pairs stand out in a large grid?*

<a id="pmc10590410"></a>
### Catalyst screen with structures in the cells

<img src="assets/science_figures/matrices-and-heatmaps/pmc10590410_Catalyst_screen_with_structures_in_the_cells.jpg" width="620">

`annotated-grid` · score 9

- **Plotting approach:** A grid of molecular structures whose cell colour shows selectivity on a diverging scale, with the value printed and grey for missing.
- **Why it works:** Structure, number and colour share one cell, so a chemist can link shape to outcome without a lookup table.
- **Watch out:** The layout follows catalyst number, so similar results are not adjacent.
- **Draw this form:** `heatmap` in the [chart toolkit](filters/CHARTS.md)

<sub>Wenjing Nie, Qiongqiong Wan, Jian Sun et al. Ultra-high-throughput mapping of the chemical space of asymmetric catalysis enables accelerated reaction discovery. <i>Nat Commun</i> 2023, Fig. 5. <a href="https://doi.org/10.1038/s41467-023-42446-5">10.1038/s41467-023-42446-5</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10030035"></a>
### Correlation triangle for pleiotropy measures

<img src="assets/science_figures/matrices-and-heatmaps/pmc10030035_Correlation_triangle_for_pleiotropy_measures.jpg" width="620">

`correlation-triangle` · score 8.5

- **Plotting approach:** Lower triangle with a diverging orange-blue scale centred on zero and the rounded value printed in every cell.
- **Why it works:** Half the matrix is redundant, so it is removed. Printed values give precision and colour gives the pattern.
- **Watch out:** One-decimal rounding shows several different values as 0 or 1.
- **Draw this form:** `heatmap` in the [chart toolkit](filters/CHARTS.md)

<sub>Merritt Khaipho-Burch, Taylor Ferebee, Anju Giri et al. Elucidating the patterns of pleiotropy and its biological relevance in maize. <i>PLoS Genet</i> 2023, Fig 3. <a href="https://doi.org/10.1371/journal.pgen.1010664">10.1371/journal.pgen.1010664</a>. <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6488672"></a>
### CUT&Tag reproducibility and efficiency

<img src="assets/science_figures/matrices-and-heatmaps/pmc6488672_CUT_Tag_reproducibility_and_efficiency.jpg" width="394">

`correlation-triangle` · score 8.5

- **Plotting approach:** Annotated correlation triangle above, and directly labelled efficiency curves against sequencing depth below.
- **Why it works:** The matrix answers whether the method is repeatable and the curves answer whether it is cheaper: two questions, two forms.
- **Watch out:** The colour scale starts at 0.5, so 0.7 looks very dark. Always state a cut scale.
- **Draw this form:** `heatmap` in the [chart toolkit](filters/CHARTS.md)

<sub>Hatice S. Kaya-Okur, Steven J. Wu, Christine A. Codomo et al. CUT&Tag for efficient epigenomic profiling of small samples and single cells. <i>Nat Commun</i> 2019, Fig. 3. <a href="https://doi.org/10.1038/s41467-019-09982-5">10.1038/s41467-019-09982-5</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10618174"></a>
### Which precursor pairs react, and at what temperature

<img src="assets/science_figures/matrices-and-heatmaps/pmc10618174_Which_precursor_pairs_react_and_at_what_temperature.jpg" width="489">

`discrete-matrix` · score 8.5

- **Plotting approach:** Triangular matrix in five ordered blue steps, with star, circle and cross symbols for the product formed.
- **Why it works:** Discrete steps match an experiment run at fixed temperatures. Symbols add the outcome without a second colour scale.
- **Watch out:** White means no result was learned, yet the 600 degree tint is almost white. Use hatching for missing data. The caption also names the cross and circle in the reverse order to the key.
- **Draw this form:** `heatmap` in the [chart toolkit](filters/CHARTS.md)

<sub>Nathan J. Szymanski, Pragnay Nevatia, Christopher J. Bartel et al. Autonomous and dynamic precursor selection for solid-state materials synthesis. <i>Nat Commun</i> 2023, Fig. 4. <a href="https://doi.org/10.1038/s41467-023-42329-9">10.1038/s41467-023-42329-9</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc9307755"></a>
### Lipid changes after bacterial infection

<img src="assets/science_figures/matrices-and-heatmaps/pmc9307755_Lipid_changes_after_bacterial_infection.jpg" width="584">

`clustered-heatmap` · score 8

- **Plotting approach:** Row-scaled heatmap with clustered columns, a pathway colour bar on the left and stars for significance in the cells.
- **Why it works:** Rows follow biology and columns follow the data, so known groups and discovered groups are both visible.
- **Watch out:** Row scaling shows relative change only. A dark cell does not mean a large amount.
- **Draw this form:** `heatmap` in the [chart toolkit](filters/CHARTS.md)

<sub>Jason D. Maarsingh, Paweł Łaniewski, Melissa M. Herbst-Kralovetz. Immunometabolic and potential tumor-promoting changes in 3D cervical cell models infected with bacterial vaginosis-associated bacteria. <i>Commun Biol</i> 2022, Fig. 8. <a href="https://doi.org/10.1038/s42003-022-03681-6">10.1038/s42003-022-03681-6</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6675126"></a>
### Amino-acid frequencies in protein regions

<img src="assets/science_figures/matrices-and-heatmaps/pmc6675126_Amino_acid_frequencies_in_protein_regions.jpg" width="619">

`clustered-heatmap` · score 8

- **Plotting approach:** Clustered heatmap on both axes with a single-hue purple scale.
- **Why it works:** A frequency has no midpoint, so a one-direction scale is the right choice. Clustering places similar regions side by side.
- **Watch out:** The very common residues take most of the colour range and flatten the rest.
- **Draw this form:** `heatmap` in the [chart toolkit](filters/CHARTS.md)

<sub>Walter Basile, Marco Salvatore, Claudio Bassot et al. Why do eukaryotic proteins contain more intrinsically disordered regions?. <i>PLoS Comput Biol</i> 2019, Fig 5. <a href="https://doi.org/10.1371/journal.pcbi.1007186">10.1371/journal.pcbi.1007186</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc8691832"></a>
### Muscle-marker expression by cell cluster

<img src="assets/science_figures/matrices-and-heatmaps/pmc8691832_Muscle_marker_expression_by_cell_cluster.jpg" width="620">

`dot-matrix` · score 8

- **Plotting approach:** Dot size shows the share of cells and colour strength shows mean expression, with three sample hues in each cluster row.
- **Why it works:** Two numbers per cell fit in one compact grid, which a heatmap cannot do.
- **Watch out:** Three separate colour ramps plus size is a lot to decode. Small dots also lose their colour.
- **Draw this form:** `dotMatrix` in the [chart toolkit](filters/CHARTS.md)

<sub>Emilie Barruet, Steven M Garcia, Jake Wu et al. Modeling the ACVR1R206H mutation in human skeletal muscle stem cells. <i>eLife</i> 2021, Figure 6—figure supplement 1. <a href="https://doi.org/10.7554/eLife.66107">10.7554/eLife.66107</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: PMC web version, saved as JPEG.</sub>

<a id="pmc6860989"></a>
### Sample correlation across three embryonic tissues

<img src="assets/science_figures/matrices-and-heatmaps/pmc6860989_Sample_correlation_across_three_embryonic_tissues.jpg" width="467">

`clustered-heatmap` · score 7.5

- **Plotting approach:** A 120-sample correlation heatmap with a dendrogram and small tissue drawings on the main branches.
- **Why it works:** Blocks along the diagonal confirm that samples group by tissue, and the drawings label clusters without text.
- **Watch out:** A red-blue scale from 0 to 1 suggests negative values that do not exist, and the row labels are too small to read.
- **Draw this form:** `heatmap` in the [chart toolkit](filters/CHARTS.md)

<sub>Daniel Andergassen, Zachary D Smith, Jordan P Lewandowski et al. In vivo Firre and Dxz4 deletion elucidates roles for autosomal gene regulation. <i>eLife</i> 2019, Figure 2—figure supplement 1. <a href="https://doi.org/10.7554/eLife.47214">10.7554/eLife.47214</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: PMC web version, saved as JPEG.</sub>

<a id="pmc11742018"></a>
### Receptor level, virus load and disease ranks by animal

<img src="assets/science_figures/matrices-and-heatmaps/pmc11742018_Receptor_level_virus_load_and_disease_ranks_by_animal.jpg" width="461">

`rank-heatmap` · score 7.5

- **Plotting approach:** All measures converted to ranks on one colour scale, with thick lines separating three groups of columns.
- **Why it works:** Ranks put unlike units on one scale and the heavy dividers give structure.
- **Watch out:** Ranks remove the size of differences, and nine animals are few for a correlation claim.
- **Draw this form:** `heatmap` in the [chart toolkit](filters/CHARTS.md)

<sub>Long Fung Chau, Simon Lillico, Tanja Opriessnig et al. Human ACE2 transgenic pigs are susceptible to SARS-CoV-2 and develop COVID-19-like disease. <i>Nat Commun</i> 2025, Fig. 8. <a href="https://doi.org/10.1038/s41467-024-54615-1">10.1038/s41467-024-54615-1</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

## Sets, flows and parts

*What overlaps, where does it go, what is it made of?*

<a id="pmc10166500"></a>
### Gene overlaps across stages and populations

<img src="assets/science_figures/sets-flows-and-parts/pmc10166500_Gene_overlaps_across_stages_and_populations.jpg" width="548">

`upset` · score 8.5

- **Plotting approach:** PCA above an UpSet plot: sorted bars for each overlap, a dot matrix for membership and side bars for set size.
- **Why it works:** Six sets would be unreadable as a Venn diagram. Colour links chosen bars to groups discussed in the text.
- **Watch out:** The bar colours have no key in the figure, so the reader needs the caption.
- **Draw this form:** `upset` in the [chart toolkit](filters/CHARTS.md)

<sub>Amanda Glaser-Schmitt, John Parsch. Dynamics and stage-specificity of between-population gene expression divergence in the Drosophila melanogaster larval fat body. <i>PLoS Genet</i> 2023, Fig 1. <a href="https://doi.org/10.1371/journal.pgen.1010730">10.1371/journal.pgen.1010730</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10937930"></a>
### Peptides found by mass-spectrometry method

<img src="assets/science_figures/sets-flows-and-parts/pmc10937930_Peptides_found_by_mass_spectrometry_method.jpg" width="620">

`composite-bars` · score 8.5

- **Plotting approach:** Bars, UpSet plot and two stacked-share charts that use one colour per instrument throughout.
- **Why it works:** A fixed colour per instrument carries the reader through four chart types without learning a new key.
- **Watch out:** Three close reds stand for three instruments and are hard to separate in the small panels.
- **Draw this form:** `bars` in the [chart toolkit](filters/CHARTS.md)

<sub>David Gomez-Zepeda, Danielle Arnold-Schild, Julian Beyrle et al. Thunder-DDA-PASEF enables high-coverage immunopeptidomics and is boosted by MS2Rescore with MS2PIP timsTOF fragmentation prediction model. <i>Nat Commun</i> 2024, Fig. 5. <a href="https://doi.org/10.1038/s41467-024-46380-y">10.1038/s41467-024-46380-y</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc7250578"></a>
### Fates of tetraploid cells through two divisions

<img src="assets/science_figures/sets-flows-and-parts/pmc7250578_Fates_of_tetraploid_cells_through_two_divisions.jpg" width="620">

`sankey` · score 8.5

- **Plotting approach:** Two-step Sankey with widths by cell count, and each ribbon labelled with percentage and count.
- **Why it works:** Widths show where cells go, and the printed counts stop percentages of tiny groups from misleading.
- **Watch out:** Labels cross ribbon edges on the thin flows, and the significance bracket is easy to miss.
- **Draw this form:** `sankey` in the [chart toolkit](filters/CHARTS.md)

<sub>Nicolaas C Baudoin, Joshua M Nicholson, Kimberly Soto et al. Asymmetric clustering of centrosomes defines the early evolution of tetraploid cells. <i>eLife</i> 2020, Figure 3—figure supplement 1. <a href="https://doi.org/10.7554/eLife.54565">10.7554/eLife.54565</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: PMC web version, saved as JPEG.</sub>

<a id="pmc6196402"></a>
### Where sequencing reads are lost during filtering

<img src="assets/science_figures/sets-flows-and-parts/pmc6196402_Where_sequencing_reads_are_lost_during_filtering.jpg" width="620">

`sankey` · score 8

- **Plotting approach:** A single arrow that loses a branch at each filter step, with the percentage printed on each.
- **Why it works:** One flow with exits is the clearest way to show where data went. Every pipeline paper could use one.
- **Watch out:** The final 2% is a hairline at the top, although it is the part that matters most.
- **Draw this form:** `sankey` in the [chart toolkit](filters/CHARTS.md)

<sub>Seth Sims, Atkinson G. Longmire, David S. Campo et al. Automated quality control for a molecular surveillance system. <i>BMC Bioinformatics</i> 2018, Fig. 1. <a href="https://doi.org/10.1186/s12859-018-2329-5">10.1186/s12859-018-2329-5</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc9432762"></a>
### Bacterial genera shared by milk, blood and faeces

<img src="assets/science_figures/sets-flows-and-parts/pmc9432762_Bacterial_genera_shared_by_milk_blood_and_faeces.jpg" width="620">

`upset` · score 7.5

- **Plotting approach:** A basic UpSet plot of three sets with counts on every bar.
- **Why it works:** Sorted bars make the main result, milk alone, clear at once.
- **Watch out:** With three sets a Venn diagram would also work and be more familiar.
- **Draw this form:** `upset` in the [chart toolkit](filters/CHARTS.md)

<sub>Khethiwe Mtshali, Zamantungwa Thobeka Happiness Khumalo, Stanford Kwenda et al. Exploration and comparison of bacterial communities present in bovine faeces, milk and blood using 16S rRNA metagenomic sequencing. <i>PLoS One</i> 2022, Fig 7. <a href="https://doi.org/10.1371/journal.pone.0273799">10.1371/journal.pone.0273799</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc5493920"></a>
### Food-web groups over six time points

<img src="assets/science_figures/sets-flows-and-parts/pmc5493920_Food_web_groups_over_six_time_points.jpg" width="620">

`alluvial` · score 7.5

- **Plotting approach:** Grey alluvial flows between labelled groups along a dated axis, with fading for units that enter or leave.
- **Why it works:** Without colour, the splits and merges become the only signal. Fading shows entry and exit in an intuitive way.
- **Watch out:** Vertical labels are laid over the flows, which makes both harder to read.
- **Draw this form:** `sankey` in the [chart toolkit](filters/CHARTS.md)

<sub>Vincent Miele, Catherine Matias. Revealing the hidden structure of dynamic ecological networks. <i>R Soc Open Sci</i> 2017, Figure 6. <a href="https://doi.org/10.1098/rsos.170251">10.1098/rsos.170251</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc8870572"></a>
### Agreement between AI and radiologist readings

<img src="assets/science_figures/sets-flows-and-parts/pmc8870572_Agreement_between_AI_and_radiologist_readings.jpg" width="542">

`sunburst` · score 7.5

- **Plotting approach:** Four rings split the cases by AI result, human result, action taken and final agreement.
- **Why it works:** Blue for agreement and pink for disagreement holds across all rings, so the overall answer survives the detail.
- **Watch out:** Angles and ring areas are hard to compare, and letter-spaced curved text is slow to read. Nested bars would be more exact.
- **Draw this form:** `sunburst` in the [chart toolkit](filters/CHARTS.md)

<sub>Eun Young Kim, Young Jae Kim, Won-Jun Choi et al. Concordance rate of radiologists and a commercialized deep-learning solution for chest X-ray: Real-world experience with a multicenter health screening cohort. <i>PLoS One</i> 2022, Fig 2. <a href="https://doi.org/10.1371/journal.pone.0264383">10.1371/journal.pone.0264383</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc8906585"></a>
### From a knowledge graph to two drug pathways

<img src="assets/science_figures/sets-flows-and-parts/pmc8906585_From_a_knowledge_graph_to_two_drug_pathways.jpg" width="620">

`network-to-sankey` · score 7

- **Plotting approach:** A dense network with two boxed zooms, each redrawn as a Sankey of paths from drug to disease.
- **Why it works:** The network shows scale and the Sankey shows meaning, so overview and detail each get a suitable form.
- **Watch out:** The node labels in the Sankeys are too small to read, and the network itself carries little information.

<sub>Daniel Domingo-Fernández, Yojana Gadiya, Abhishek Patel et al. Causal reasoning over knowledge graphs leveraging drug-perturbed and disease-specific transcriptomic signatures for drug discovery. <i>PLoS Comput Biol</i> 2022, Fig 2. <a href="https://doi.org/10.1371/journal.pcbi.1009909">10.1371/journal.pcbi.1009909</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc12753082"></a>
### Disease reports by ICD-11 chapter

<img src="assets/science_figures/sets-flows-and-parts/pmc12753082_Disease_reports_by_ICD_11_chapter.jpg" width="620">

`treemap` · score 7

- **Plotting approach:** Area-coded rectangles for each chapter with the full names in a key above.
- **Why it works:** One dominant block makes the imbalance obvious, which is the main finding.
- **Watch out:** No values are printed, labels such as Chapter 6 need the key, and several colours are near duplicates.

<sub>Joshua F. Ginnane, Claudia Martin, Rebecca J. Winter et al. The determinants of health and health status of individuals in police custody in Australia: A scoping review. <i>PLoS One</i> 2025, Fig 4. <a href="https://doi.org/10.1371/journal.pone.0338957">10.1371/journal.pone.0338957</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

## Networks and trees

*What is connected or descended from what?*

<a id="pmc10588774"></a>
### Sex-determination evidence across bivalves

<img src="assets/science_figures/networks-and-trees/pmc10588774_Sex_determination_evidence_across_bivalves.jpg" width="614">

`tree-with-icon-table` · score 9

- **Plotting approach:** A simple tree whose rows extend into a table of icons, one column per type of evidence, with zebra striping.
- **Why it works:** The tree orders the table, so gaps in knowledge show up as empty cells in an evolutionary context.
- **Watch out:** The icons need the key below, and small gene names are set at an angle.
- **Draw this form:** `tree` in the [chart toolkit](filters/CHARTS.md)

<sub>Filippo Nicolini, Fabrizio Ghiselli, Andrea Luchetti et al. Bivalves as Emerging Model Systems to Study the Mechanisms and Evolution of Sex Determination: A Genomic Point of View. <i>Genome Biol Evol</i> 2023, Fig. 1. <a href="https://doi.org/10.1093/gbe/evad181">10.1093/gbe/evad181</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc7648063"></a>
### Spread of West Nile virus across North America

<img src="assets/science_figures/networks-and-trees/pmc7648063_Spread_of_West_Nile_virus_across_North_America.jpg" width="620">

`spatial-tree` · score 8.5

- **Plotting approach:** A dated family tree drawn on a grey map, with nodes coloured by year and curved lines showing direction, plus inset charts of speed.
- **Why it works:** A quiet grey map lets colour carry time alone. Curved lines encode direction without arrowheads.
- **Watch out:** Red-to-green time colours are a poor choice for colour-blind readers, and white text on pale grey is faint.

<sub>Simon Dellicour, Sebastian Lequime, Bram Vrancken et al. Epidemiological hypothesis testing using a phylogeographic and phylodynamic framework. <i>Nat Commun</i> 2020, Fig. 1. <a href="https://doi.org/10.1038/s41467-020-19122-z">10.1038/s41467-020-19122-z</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc8555322"></a>
### Two competing flowering-plant family trees

<img src="assets/science_figures/networks-and-trees/pmc8555322_Two_competing_flowering_plant_family_trees.jpg" width="620">

`facing-trees` · score 8.5

- **Plotting approach:** Two trees face each other with the same group names, and coloured lines trace which study supports which shape.
- **Why it works:** Mirroring makes disagreement visible as crossing positions. Overlaid lines count the supporting evidence.
- **Watch out:** Four close parallel lines are difficult to follow at the crossings.

<sub>Hong-Tao Li, Yang Luo, Lu Gan et al. Plastid phylogenomic insights into relationships of all flowering plant families. <i>BMC Biol</i> 2021, Fig. 4. <a href="https://doi.org/10.1186/s12915-021-01166-2">10.1186/s12915-021-01166-2</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6127325"></a>
### Soil microbe networks from grassland to forest

<img src="assets/science_figures/networks-and-trees/pmc6127325_Soil_microbe_networks_from_grassland_to_forest.jpg" width="620">

`network-series` · score 8

- **Plotting approach:** Four networks in the same style, ordered by vegetation, with node colour for organism group and size for connections.
- **Why it works:** Keeping the style fixed makes growing density the message across the row.
- **Watch out:** Layout position has no meaning and dense panels hide edges. Add a small bar of edge counts.
- **Draw this form:** `network` in the [chart toolkit](filters/CHARTS.md)

<sub>Ademir Sergio Ferreira de Araujo, Lucas William Mendes, Leandro Nascimento Lemos et al. Protist species richness and soil microbiome complexity increase towards climax vegetation in the Brazilian Cerrado. <i>Commun Biol</i> 2018, Fig. 4. <a href="https://doi.org/10.1038/s42003-018-0129-0">10.1038/s42003-018-0129-0</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc8612932"></a>
### Global syphilis genomes with location rings

<img src="assets/science_figures/networks-and-trees/pmc8612932_Global_syphilis_genomes_with_location_rings.jpg" width="617">

`circular-tree` · score 8

- **Plotting approach:** A circular tree of 726 genomes ringed by coloured strips for continent, country and lineage.
- **Why it works:** The circle fits hundreds of tips on one page and the rings show that location does not follow ancestry.
- **Watch out:** More than twenty country colours cannot be told apart. The single-region rings are the part that works.
- **Draw this form:** `tree` in the [chart toolkit](filters/CHARTS.md)

<sub>Mathew A. Beale, Michael Marks, Michelle J. Cole et al. Global phylogeny of Treponema pallidum lineages reveals recent expansion and spread of contemporary syphilis. <i>Nat Microbiol</i> 2021, Extended Data Fig. 1. <a href="https://doi.org/10.1038/s41564-021-01000-z">10.1038/s41564-021-01000-z</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc5530312"></a>
### Fish family tree with species pictures

<img src="assets/science_figures/networks-and-trees/pmc5530312_Fish_family_tree_with_species_pictures.jpg" width="620">

`tree-with-images` · score 7.5

- **Plotting approach:** A seven-tip tree with a scale bar and a cut-out picture beside each name.
- **Why it works:** Pictures make the groups recognisable to non-specialists at almost no cost in space.
- **Watch out:** Pictures at the tips shift the label alignment, and no branch support values are shown.

<sub>Kai Liu, Dongpo Xu, Jia Li et al. Whole genome sequencing of Chinese clearhead icefish, Protosalanx hyalocranius. <i>Gigascience</i> 2017, Figure 2. <a href="https://doi.org/10.1093/gigascience/giw012">10.1093/gigascience/giw012</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc9833826"></a>
### Dendrogram of 161 mouse samples

<img src="assets/science_figures/networks-and-trees/pmc9833826_Dendrogram_of_161_mouse_samples.jpg" width="518">

`circular-dendrogram` · score 7

- **Plotting approach:** Circular dendrogram with coloured main branches and coloured sample names.
- **Why it works:** A compact way to check that replicates of a strain land next to each other.
- **Watch out:** Branch colours and label colours use the same palette for different things. Low-resolution source.
- **Draw this form:** `tree` in the [chart toolkit](filters/CHARTS.md)

<sub>Jeffrey Molendijk, Ronnie Blazev, Richard J Mills et al. Proteome-wide systems genetics identifies UFMylation as a regulator of skeletal muscle function. <i>eLife</i> 2022, Figure 1—figure supplement 1. <a href="https://doi.org/10.7554/eLife.82951">10.7554/eLife.82951</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: PMC web version, saved as JPEG.</sub>

## Circular charts

*Is the data itself circular, or are there many cross-links?*

<a id="pmc9192739"></a>
### One genetic variant linked to forty proteins

<img src="assets/science_figures/circular/pmc9192739_One_genetic_variant_linked_to_forty_proteins.jpg" width="520">

`circos-links` · score 8.5

- **Plotting approach:** A chromosome ring with black links from a single locus to each protein gene, and red and blue only for the named ones.
- **Why it works:** Neutral links with two accent colours keep the focus on the key proteins. One marked origin makes this far clearer than a full link map.
- **Watch out:** The decorative chromosome bands are brighter than the data.
- **Draw this form:** `chord` in the [chart toolkit](filters/CHARTS.md)

<sub>Valur Emilsson, Elias F. Gudmundsson, Thorarinn Jonmundsson et al. A proteogenomic signature of age-related macular degeneration in blood. <i>Nat Commun</i> 2022, Fig. 5. <a href="https://doi.org/10.1038/s41467-022-31085-x">10.1038/s41467-022-31085-x</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10547704"></a>
### Movement of Salmonella between world regions

<img src="assets/science_figures/circular/pmc10547704_Movement_of_Salmonella_between_world_regions.jpg" width="620">

`chord-with-boxplot` · score 8.5

- **Plotting approach:** A chord diagram coloured by source region beside box plots of time spent in each, in the same colours.
- **Why it works:** The chord shows the direction of flow and the box plot gives the exact comparison that chords cannot.
- **Watch out:** The box-plot axis starts at 0.1, and the chord ribbons are hard to rank by size.
- **Draw this form:** `chord` in the [chart toolkit](filters/CHARTS.md)

<sub>Hao Chung The, Phuong Pham, Tuyen Ha Thanh et al. Multidrug resistance plasmids underlie clonal expansions and international spread of Salmonella enterica serotype 1,4,[5],12:i:- ST34 in Southeast Asia. <i>Commun Biol</i> 2023, Fig. 5. <a href="https://doi.org/10.1038/s42003-023-05365-1">10.1038/s42003-023-05365-1</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc8055541"></a>
### Two genome scans as concentric rings

<img src="assets/science_figures/circular/pmc8055541_Two_genome_scans_as_concentric_rings.jpg" width="525">

`circular-manhattan` · score 8.5

- **Plotting approach:** Two Manhattan plots on inner and outer rings around one chromosome axis, in greys with a red threshold circle.
- **Why it works:** Dashed spokes line up hits between the rings. Grey data with one red line keeps the threshold dominant.
- **Watch out:** The inner ring is compressed, so equal values look smaller there.

<sub>Varun Warrier, Alex S F Kwong, Mannan Luo et al. Gene–environment correlations and causal effects of childhood maltreatment on physical and mental health: a genetically informed approach. <i>Lancet Psychiatry</i> 2021, Figure 3. <a href="https://doi.org/10.1016/S2215-0366(20)30569-1">10.1016/S2215-0366(20)30569-1</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc9270728"></a>
### Matching chromosomes of two catfish species

<img src="assets/science_figures/circular/pmc9270728_Matching_chromosomes_of_two_catfish_species.jpg" width="510">

`synteny` · score 8

- **Plotting approach:** Two genomes face each other on a circle, with ribbons joining matching genes and one colour per chromosome.
- **Why it works:** Parallel ribbons show one-to-one matching immediately, so the few crossing lines stand out as the exceptions.
- **Watch out:** Twenty-nine colours cannot be unique, but position does the real work here.

<sub>Haolong Wang, Baofeng Su, Ian A E Butts et al. Chromosome-level assembly and annotation of the blue catfish Ictalurus furcatus, an aquaculture species for hybrid catfish reproduction, epigenetics, and heterosis studies. <i>Gigascience</i> 2022, Figure 3. <a href="https://doi.org/10.1093/gigascience/giac070">10.1093/gigascience/giac070</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6638960"></a>
### GPS direction error at six test points

<img src="assets/science_figures/circular/pmc6638960_GPS_direction_error_at_six_test_points.jpg" width="620">

`rose-small-multiples` · score 8

- **Plotting approach:** Six grey rose diagrams with the same scale, one per location.
- **Why it works:** A plain shared design makes bias in direction easy to compare. Greyscale is enough because the shape is the message.
- **Watch out:** There is no radial scale on the rings, so only relative length can be read.
- **Draw this form:** `rose` in the [chart toolkit](filters/CHARTS.md)

<sub>Krista Merry, Pete Bettinger. Smartphone GPS accuracy study in an urban environment. <i>PLoS One</i> 2019, Fig 4. <a href="https://doi.org/10.1371/journal.pone.0219890">10.1371/journal.pone.0219890</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc9762576"></a>
### Information carried by touch-sensor types

<img src="assets/science_figures/circular/pmc9762576_Information_carried_by_touch_sensor_types.jpg" width="463">

`radar-grid` · score 8

- **Plotting approach:** A grid of radar charts, by feature across and density down, each with a dotted ring for the combined total, plus bars below.
- **Why it works:** The dotted ring sets a target inside each radar, so the gap is visible. Column colours hold in the bars.
- **Watch out:** Radar area depends on the order of the axes. The bars below carry the firmer comparison.
- **Draw this form:** `radar` in the [chart toolkit](filters/CHARTS.md)

<sub>Giulia Corniani, Miguel A. Casal, Stefano Panzeri et al. Population coding strategies in human tactile afferents. <i>PLoS Comput Biol</i> 2022, Fig 5. <a href="https://doi.org/10.1371/journal.pcbi.1010763">10.1371/journal.pcbi.1010763</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc12216610"></a>
### Nerve direction in four whisker types

<img src="assets/science_figures/circular/pmc12216610_Nerve_direction_in_four_whisker_types.jpg" width="620">

`polar-histogram` · score 8

- **Plotting approach:** Three-dimensional reconstructions above polar histograms drawn inside the same anatomical outline, with a summary index at the right.
- **Why it works:** Keeping the outline behind each histogram ties the angle to anatomy. The path runs from picture to data to one number.
- **Watch out:** Radial labels are tiny, and the index axis starts at 50.
- **Draw this form:** `rose` in the [chart toolkit](filters/CHARTS.md)

<sub>Ben Gerhardt, Tobias Rodde, Jette Alfken et al. Follicle architecture and innervation of functionally distinct rat vibrissae. <i>Commun Biol</i> 2025, Fig. 5. <a href="https://doi.org/10.1038/s42003-025-08336-w">10.1038/s42003-025-08336-w</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6170549"></a>
### Annual wind rose for a research area

<img src="assets/science_figures/circular/pmc6170549_Annual_wind_rose_for_a_research_area.jpg" width="620">

`wind-rose` · score 7.5

- **Plotting approach:** Sixteen directions with bar length for frequency and stacked colour for wind speed.
- **Why it works:** Direction is circular, so a polar chart is the natural form and not a decoration.
- **Watch out:** The colours are not ordered by lightness, so speed cannot be read without the key. Outer segments also look bigger than they are.
- **Draw this form:** `rose` in the [chart toolkit](filters/CHARTS.md)

<sub>Zhengqiu Zhu, Bin Chen, Sihang Qiu et al. A data-driven approach for optimal design of integrated air quality monitoring network in a chemical cluster. <i>R Soc Open Sci</i> 2018, Figure 7. <a href="https://doi.org/10.1098/rsos.180889">10.1098/rsos.180889</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc12753081"></a>
### Policy scores on nine criteria

<img src="assets/science_figures/circular/pmc12753081_Policy_scores_on_nine_criteria.jpg" width="620">

`radar` · score 6.5

- **Plotting approach:** Four overlaid radar outlines with different markers over nine axes.
- **Why it works:** It gives a quick profile view, and the marker shapes back up the colours.
- **Watch out:** Scale labels overlap the lines and area exaggerates the differences. A dot plot with nine rows would be easier to read.
- **Draw this form:** `radar` in the [chart toolkit](filters/CHARTS.md)

<sub>Zheng Li, Peng Du, Wanjin Deng et al. The decade of China’s football reform: Evolutionary characteristics, performance evaluation, and reflections and insights. <i>PLoS One</i> 2025, Fig 6. <a href="https://doi.org/10.1371/journal.pone.0339264">10.1371/journal.pone.0339264</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

## Maps and sections

*Where does it happen?*

<a id="pmc12162880"></a>
### Energy import options for Europe

<img src="assets/science_figures/maps/pmc12162880_Energy_import_options_for_Europe.jpg" width="469">

`multi-layer-map` · score 8.5

- **Plotting approach:** World and regional choropleths in one viridis scale, with inset charts, network lines and a cost distribution.
- **Why it works:** One map frame holds costs, routes and examples, and arrows tie each inset to its place.
- **Watch out:** Very dense: suited to a full page or a poster, and too much for a slide.

<sub>Fabian Neumann, Johannes Hampp, Tom Brown. Green energy and steel imports reduce Europe’s net-zero infrastructure needs. <i>Nat Commun</i> 2025, Fig. 1. <a href="https://doi.org/10.1038/s41467-025-60652-1">10.1038/s41467-025-60652-1</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc7545165"></a>
### Species richness of mammals and birds

<img src="assets/science_figures/maps/pmc7545165_Species_richness_of_mammals_and_birds.jpg" width="620">

`heat-map-grid` · score 8.5

- **Plotting approach:** Six world maps in two columns by animal and three rows by measure, with zoom boxes over small hotspots.
- **Why it works:** A strict grid gives two simple comparisons, across and down. Zoom boxes rescue islands that would vanish.
- **Watch out:** Each map has its own scale maximum, so equal red does not mean equal counts.

<sub>Nicolas Loiseau, Nicolas Mouquet, Nicolas Casajus et al. Global distribution and conservation status of ecologically rare mammal and bird species. <i>Nat Commun</i> 2020, Fig. 4. <a href="https://doi.org/10.1038/s41467-020-18779-w">10.1038/s41467-020-18779-w</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc11658769"></a>
### Ancestor locations for four plant samples

<img src="assets/science_figures/maps/pmc11658769_Ancestor_locations_for_four_plant_samples.jpg" width="511">

`direction-map` · score 8.5

- **Plotting approach:** Lines from each sample to its inferred ancestors on a plain map, with a small polar histogram at the origin.
- **Why it works:** The lines show raw positions and the tiny rose sums up direction at the same point.
- **Watch out:** Lines overlap near the origin, and the roses are small at print size.

<sub>Matthew Osmond, Graham Coop. Estimating dispersal rates and locating genetic ancestors with genome-wide genealogies. <i>eLife</i> 2024, Figure 4. <a href="https://doi.org/10.7554/eLife.72177">10.7554/eLife.72177</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc11166980"></a>
### Rain rate around Hurricane Harvey

<img src="assets/science_figures/maps/pmc11166980_Rain_rate_around_Hurricane_Harvey.jpg" width="478">

`field-with-contour` · score 8.5

- **Plotting approach:** Filled rain classes with distance rings, a pink rain boundary and a line from storm centre to peak rain.
- **Why it works:** The figure explains how each metric is measured on a real case, which is clearer than a formula.
- **Watch out:** The colour steps change from blue to orange at 3, which looks like a physical edge.
- **Draw this form:** `field` in the [chart toolkit](filters/CHARTS.md)

<sub>Gabriel Morin, Mathieu Boudreault, Jorge L. García-Franco. A Global Multi-Source Tropical Cyclone Precipitation (MSTCP) Dataset. <i>Sci Data</i> 2024, Fig. 1. <a href="https://doi.org/10.1038/s41597-024-03395-w">10.1038/s41597-024-03395-w</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10762209"></a>
### Monthly ocean current cross-sections

<img src="assets/science_figures/maps/pmc10762209_Monthly_ocean_current_cross_sections.jpg" width="620">

`section-small-multiples` · score 8.5

- **Plotting approach:** Twelve monthly depth sections with velocity as colour, density as black contours and key speeds in white.
- **Why it works:** Colour for one field and lines for another lets two variables share a panel. The calendar grid shows the season.
- **Watch out:** Contour labels collide near the surface.
- **Draw this form:** `field` in the [chart toolkit](filters/CHARTS.md)

<sub>Bernadette M. Sloyan, Rebecca Cowley, Christopher C. Chapman. East Australian Current velocity, temperature and salinity data products. <i>Sci Data</i> 2024, Fig. 5. <a href="https://doi.org/10.1038/s41597-023-02857-x">10.1038/s41597-023-02857-x</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc5760725"></a>
### Gas-hydrate zone on the Black Sea floor

<img src="assets/science_figures/maps/pmc5760725_Gas_hydrate_zone_on_the_Black_Sea_floor.jpg" width="620">

`bathymetry` · score 8.5

- **Plotting approach:** Shaded sea-floor relief with depth colours, mapped limits, gas-flare dots, a locator map and a zoomed inset.
- **Why it works:** Locator, main map and zoom answer where, what and detail in order. Bright blue dots stand out from the earthy relief.
- **Watch out:** The blue dots sit close to the blue of deep water in the lower half.

<sub>Vincent Riboulot, Stephan Ker, Nabil Sultan et al. Freshwater lake to salt-water sea causing widespread hydrate dissociation in the Black Sea. <i>Nat Commun</i> 2018, Fig. 1. <a href="https://doi.org/10.1038/s41467-017-02271-z">10.1038/s41467-017-02271-z</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc7648009"></a>
### Cities and regions committed to climate action

<img src="assets/science_figures/maps/pmc7648009_Cities_and_regions_committed_to_climate_action.jpg" width="620">

`choropleth-with-points` · score 7.5

- **Plotting approach:** Country shading by share with a dot for each actor.
- **Why it works:** Two layers separate national share from local position.
- **Watch out:** Dots pile into a solid mass over Europe. Use hexagon bins or transparency. Shares also favour large countries.
- **Draw this form:** `map` in the [chart toolkit](filters/CHARTS.md)

<sub>Angel Hsu, Zhi Yi Yeo, Ross Rauber et al. ClimActor, harmonized transnational data on climate network participation by city and regional governments. <i>Sci Data</i> 2020, Fig. 1. <a href="https://doi.org/10.1038/s41597-020-00682-0">10.1038/s41597-020-00682-0</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

## Genome-scale plots

*Which few of a million tests matter?*

<a id="pmc10570309"></a>
### Genome scan for Raynaud's phenomenon

<img src="assets/science_figures/genome-scale/pmc10570309_Genome_scan_for_Raynaud_s_phenomenon.jpg" width="620">

`manhattan` · score 9

- **Plotting approach:** Pale alternating chromosomes with saturated colour and diamonds only on significant regions, each named.
- **Why it works:** Muting everything below the threshold makes three findings readable in seconds.
- **Watch out:** Pink and blue blocks carry no meaning of their own, and every third label is dropped on the right.
- **Draw this form:** `manhattan` in the [chart toolkit](filters/CHARTS.md)

<sub>Sylvia Hartmann, Summaira Yasmeen, Benjamin M. Jacobs et al. ADRA2A and IRX1 are putative risk genes for Raynaud’s phenomenon. <i>Nat Commun</i> 2023, Fig. 1. <a href="https://doi.org/10.1038/s41467-023-41876-5">10.1038/s41467-023-41876-5</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc11065275"></a>
### Body-shape genome scan before and after correction

<img src="assets/science_figures/genome-scale/pmc11065275_Body_shape_genome_scan_before_and_after_correction.jpg" width="620">

`mirrored-manhattan` · score 8

- **Plotting approach:** Two scans mirrored around one chromosome axis.
- **Why it works:** Mirroring places before and after at the same position, so vanished peaks are easy to spot.
- **Watch out:** Everything is grey, so changed peaks are not highlighted. Axis text is small.
- **Draw this form:** `manhattan` in the [chart toolkit](filters/CHARTS.md)

<sub>Peiyao Wang, Zhaotong Lin, Haoran Xue et al. Collider bias correction for multiple covariates in GWAS using robust multivariable Mendelian randomization. <i>PLoS Genet</i> 2024, Fig 5. <a href="https://doi.org/10.1371/journal.pgen.1011246">10.1371/journal.pgen.1011246</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc11729954"></a>
### Runx3 target genes

<img src="assets/science_figures/genome-scale/pmc11729954_Runx3_target_genes.jpg" width="463">

`volcano` · score 8

- **Plotting approach:** Volcano plot with grey background genes, two colours for direction and labels coloured by gene group.
- **Why it works:** Threshold lines define the coloured zones and the label colours add the biological grouping.
- **Watch out:** No x-axis title is visible, and five colours plus four label colours strain the key.
- **Draw this form:** `volcano` in the [chart toolkit](filters/CHARTS.md)

<sub>Kira Orlovsky, Elena Appel, Shay Hantisteanu et al. Runx3, Brn3a and Isl1 interplay orchestrates the transcriptional program in the early stages of proprioceptive neuron development. <i>PLoS Genet</i> 2024, Fig 7. <a href="https://doi.org/10.1371/journal.pgen.1011401">10.1371/journal.pgen.1011401</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6639074"></a>
### Protein partners of six Rab proteins

<img src="assets/science_figures/genome-scale/pmc6639074_Protein_partners_of_six_Rab_proteins.jpg" width="528">

`bubble-volcano` · score 8

- **Plotting approach:** Six volcano plots where bubble size adds a third measure and known partners are red or blue.
- **Why it works:** Known partners act as a built-in check: if they rank high, the new grey hits are credible.
- **Watch out:** Many labels overlap, and the y-axis range changes between panels.
- **Draw this form:** `volcano` in the [chart toolkit](filters/CHARTS.md)

<sub>Alison K Gillingham, Jessie Bertram, Farida Begum et al. In vivo identification of GTPase interactors by mitochondrial relocalization and proximity biotinylation. <i>eLife</i> 2019, Figure 4. <a href="https://doi.org/10.7554/eLife.45916">10.7554/eLife.45916</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc7902658"></a>
### Genome scan across 45 traits

<img src="assets/science_figures/genome-scale/pmc7902658_Genome_scan_across_45_traits.jpg" width="620">

`manhattan-broken-axis` · score 7.5

- **Plotting approach:** Two alternating colours with a broken y-axis to fit very strong signals.
- **Why it works:** The break keeps moderate peaks visible beside values above 200.
- **Watch out:** A broken axis hides true proportion. A capped axis with arrows, or a second panel, is more honest.
- **Draw this form:** `manhattan` in the [chart toolkit](filters/CHARTS.md)

<sub>Gaurav Thareja, Yasser Al-Sarraj, Aziz Belkadi et al. Whole genome sequencing in the Middle Eastern Qatari population identifies genetic associations with 45 clinically relevant traits. <i>Nat Commun</i> 2021, Fig. 2. <a href="https://doi.org/10.1038/s41467-021-21381-3">10.1038/s41467-021-21381-3</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

## Embeddings

*Which items are alike?*

<a id="pmc11157742"></a>
### Cancer types under three embedding methods

<img src="assets/science_figures/embeddings/pmc11157742_Cancer_types_under_three_embedding_methods.jpg" width="620">

`method-comparison` · score 8

- **Plotting approach:** PCA and two t-SNE maps in columns and two inputs in rows, each with a silhouette score printed below.
- **Why it works:** The printed score gives a number to a visual claim about separation, which these maps rarely offer.
- **Watch out:** Thirty-two similar colours cannot be matched to the key, so only separation can be judged.
- **Draw this form:** `scatter` in the [chart toolkit](filters/CHARTS.md)

<sub>Feng-ao Wang, Zhenfeng Zhuang, Feng Gao et al. TMO-Net: an explainable pretrained multi-omics model for multi-task learning in oncology. <i>Genome Biol</i> 2024, Fig. 2. <a href="https://doi.org/10.1186/s13059-024-03293-9">10.1186/s13059-024-03293-9</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6520360"></a>
### Two states of tumour cells from one patient

<img src="assets/science_figures/embeddings/pmc6520360_Two_states_of_tumour_cells_from_one_patient.jpg" width="620">

`embedding-with-heatmap` · score 8

- **Plotting approach:** A labelled two-group t-SNE beside a heatmap of the genes that separate them, grouped by pathway.
- **Why it works:** The map shows that the groups exist and the heatmap shows why. Labels sit next to the clusters, so no key is needed.
- **Watch out:** Distances between t-SNE clusters have no fixed meaning, and the axes are unlabelled.

<sub>Yu-Heng Cheng, Yu-Chih Chen, Eric Lin et al. Hydro-Seq enables contamination-free high-throughput single-cell RNA-sequencing for circulating tumor cells. <i>Nat Commun</i> 2019, Fig. 5. <a href="https://doi.org/10.1038/s41467-019-10122-2">10.1038/s41467-019-10122-2</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc12614792"></a>
### Materials arranged by human judgement

<img src="assets/science_figures/embeddings/pmc12614792_Materials_arranged_by_human_judgement.jpg" width="620">

`image-embedding` · score 8

- **Plotting approach:** t-SNE maps whose points are photographs of the samples with coloured borders, beside similarity matrices.
- **Why it works:** With pictures as markers, the reader can judge whether neighbours really look alike.
- **Watch out:** Thumbnails overlap in dense areas, and the fifteen border colours are close.

<sub>Jiri Filip, Filip Dechterenko, Filipp Schmidt et al. Material fingerprinting: predicting human perception of material appearance through psychophysical analysis and neural networks. <i>R Soc Open Sci</i> 2025, Figure 7. <a href="https://doi.org/10.1098/rsos.250513">10.1098/rsos.250513</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

## Fields and phases

*Which state holds under which conditions?*

<a id="pmc10796024"></a>
### Tipping points in a declining ecosystem

<img src="assets/science_figures/fields-and-phases/pmc10796024_Tipping_points_in_a_declining_ecosystem.jpg" width="583">

`conceptual-landscape` · score 9

- **Plotting approach:** Ball-in-valley landscapes stand above a state curve, with dotted lines linking each landscape to its point and icons for species.
- **Why it works:** A familiar physical metaphor explains a sudden shift without equations. Colour follows one state from top to bottom.
- **Watch out:** It is conceptual: depths and distances carry no measured values, so say so.

<sub>Jinchao Lv, Jin Wang, Chunhe Li. Landscape quantifies the intermediate state and transition dynamics in ecological networks. <i>PLoS Comput Biol</i> 2024, Fig 7. <a href="https://doi.org/10.1371/journal.pcbi.1011766">10.1371/journal.pcbi.1011766</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc9519150"></a>
### Katydid ears tuned to bat calls

<img src="assets/science_figures/fields-and-phases/pmc9519150_Katydid_ears_tuned_to_bat_calls.jpg" width="620">

`spectrogram-composite` · score 9

- **Plotting approach:** An ear-gain curve turned on its side to share the frequency axis with four spectrograms, and a dashed line at zero gain.
- **Why it works:** Rotating the curve aligns both datasets on frequency, so the match between hearing and bat calls is visible directly.
- **Watch out:** Time scales differ between panels, and the animal silhouettes need their Latin names.
- **Draw this form:** `field` in the [chart toolkit](filters/CHARTS.md)

<sub>Christian A Pulver, Emine Celiker, Charlie Woodrow et al. Ear pinnae in a neotropical katydid (Orthoptera: Tettigoniidae) function as ultrasound guides for bat detection. <i>eLife</i> 2022, Figure 6. <a href="https://doi.org/10.7554/eLife.77628">10.7554/eLife.77628</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6889157"></a>
### Field-temperature phase diagram of Ce3Bi4Pd3

<img src="assets/science_figures/fields-and-phases/pmc6889157_Field_temperature_phase_diagram_of_Ce3Bi4Pd3.jpg" width="524">

`phase-diagram` · score 8.5

- **Plotting approach:** Measured boundaries with error bars over tinted phase regions, and a second measure on the right axis.
- **Why it works:** Tinted regions name the phases directly, and marker shape and colour tell the measurements apart.
- **Watch out:** The second y-axis has a break and needs the small arrow to decode. A separate panel would be clearer.
- **Draw this form:** `phase` in the [chart toolkit](filters/CHARTS.md)

<sub>Satya K. Kushwaha, Mun K. Chan, Joonbum Park et al. Magnetic field-tuned Fermi liquid in a Kondo insulator. <i>Nat Commun</i> 2019, Fig. 1. <a href="https://doi.org/10.1038/s41467-019-13421-w">10.1038/s41467-019-13421-w</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc11696495"></a>
### Energy curves and phase map of a superconductor

<img src="assets/science_figures/fields-and-phases/pmc11696495_Energy_curves_and_phase_map_of_a_superconductor.jpg" width="620">

`energy-and-phase` · score 8.5

- **Plotting approach:** A family of energy curves coloured by field strength, with the same colours as dots on the phase diagram.
- **Why it works:** The dots show exactly where each curve sits in the phase map. It is an elegant link between two panels.
- **Watch out:** Three insets in one small panel are hard to read at print size.
- **Draw this form:** `phase` in the [chart toolkit](filters/CHARTS.md)

<sub>Lewis Powell, Wenjun Kuang, Gabriel Hawkins-Pottier et al. Multiphase superconductivity in PdBi2. <i>Nat Commun</i> 2025, Fig. 4. <a href="https://doi.org/10.1038/s41467-024-54867-x">10.1038/s41467-024-54867-x</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc5789817"></a>
### Droplet types by size and dopant level

<img src="assets/science_figures/fields-and-phases/pmc5789817_Droplet_types_by_size_and_dopant_level.jpg" width="620">

`phase-diagram` · score 8

- **Plotting approach:** Every observation as a coloured symbol, with three theory curves drawn across as boundaries.
- **Why it works:** Data and theory share one plane, so the reader can judge how well the curves divide the types.
- **Watch out:** Points stack at five fixed x-values, and bright cyan and green are harsh on white.
- **Draw this form:** `phase` in the [chart toolkit](filters/CHARTS.md)

<sub>Jun Yoshioka, Fumito Araoka. Topology-dependent self-structure mediation and efficient energy conversion in heat-flux-driven rotors of cholesteric droplets. <i>Nat Commun</i> 2018, Fig. 2. <a href="https://doi.org/10.1038/s41467-018-02910-z">10.1038/s41467-018-02910-z</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc6170546"></a>
### Microbe resilience regions and response curves

<img src="assets/science_figures/fields-and-phases/pmc6170546_Microbe_resilience_regions_and_response_curves.jpg" width="620">

`region-map` · score 8

- **Plotting approach:** A parameter plane split into coloured regions, next to curves that reuse the same colours and labels.
- **Why it works:** Each region on the left has its matching curve on the right, so the abstract map gains a concrete meaning.
- **Watch out:** Labels crowd near the corner, and the axis numbers are irregular.
- **Draw this form:** `phase` in the [chart toolkit](filters/CHARTS.md)

<sub>Marina Dohi, Akihiko Mougi. A coexistence theory in microbial communities. <i>R Soc Open Sci</i> 2018, Figure 2. <a href="https://doi.org/10.1098/rsos.180476">10.1098/rsos.180476</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc5493917"></a>
### Spectrogram of willow tit calls

<img src="assets/science_figures/fields-and-phases/pmc5493917_Spectrogram_of_willow_tit_calls.jpg" width="620">

`spectrogram` · score 7.5

- **Plotting approach:** Greyscale time-frequency plot with few ticks and no frame.
- **Why it works:** Grey intensity is enough for one field. The bare axes keep the call pattern in focus.
- **Watch out:** No intensity scale is given, so loudness can be compared only roughly.
- **Draw this form:** `field` in the [chart toolkit](filters/CHARTS.md)

<sub>Toshitaka N. Suzuki, Nobuyuki Kutsukake. Foraging intention affects whether willow tits call to attract members of mixed-species flocks. <i>R Soc Open Sci</i> 2017, Figure 1. <a href="https://doi.org/10.1098/rsos.170222">10.1098/rsos.170222</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

## Schematics

*How does it work, and what was done?*

<a id="pmc8553749"></a>
### Spine-image pipeline with human checks

<img src="assets/science_figures/schematics/pmc8553749_Spine_image_pipeline_with_human_checks.jpg" width="620">

`annotated-pipeline` · score 8.5

- **Plotting approach:** A two-row pipeline that alternates images with steps, green for automated and blue for manual.
- **Why it works:** Showing the image after each step proves what it does. Two colours answer who did the work.
- **Watch out:** The second row runs right to left, which breaks reading order.

<sub>Hans Liebl, David Schinz, Anjany Sekuboyina et al. A computed tomography vertebral segmentation dataset with anatomical variations and multi-vendor scanner data. <i>Sci Data</i> 2021, Fig. 2. <a href="https://doi.org/10.1038/s41597-021-01060-0">10.1038/s41597-021-01060-0</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc8354632"></a>
### Brain routes for recognising objects

<img src="assets/science_figures/schematics/pmc8354632_Brain_routes_for_recognising_objects.jpg" width="620">

`summary-model` · score 8.5

- **Plotting approach:** Two tasks in rows and three time windows in columns, with active regions filled green in the same small network.
- **Why it works:** Small multiples of one diagram turn a complex result into a flip-book. Only the change is coloured.
- **Watch out:** Region acronyms need the caption.

<sub>Miles Wischnewski, Marius V Peelen. Causal neural mechanisms of context-based object recognition. <i>eLife</i> 2021, Figure 4. <a href="https://doi.org/10.7554/eLife.69736">10.7554/eLife.69736</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc8553830"></a>
### Workflow for sequencing circular RNA

<img src="assets/science_figures/schematics/pmc8553830_Workflow_for_sequencing_circular_RNA.jpg" width="620">

`swimlane-workflow` · score 8

- **Plotting approach:** A flowchart in four shaded lanes for preparation, assay, alignment and identification.
- **Why it works:** Lanes add the project phase without extra words, and one blue ramp marks progress downward.
- **Watch out:** White bold text on pale blue is faint, and the vertical lane titles are slow to read.
- **Draw this form:** `flowchart` in the [chart toolkit](filters/CHARTS.md)

<sub>Elizabeth Hutchins, Rebecca Reiman, Joseph Winarta et al. Extracellular circular RNA profiles in plasma and urine of healthy, male college athletes. <i>Sci Data</i> 2021, Fig. 1. <a href="https://doi.org/10.1038/s41597-021-01056-w">10.1038/s41597-021-01056-w</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10030018"></a>
### Trial screening flowchart

<img src="assets/science_figures/schematics/pmc10030018_Trial_screening_flowchart.jpg" width="620">

`inclusion-flowchart` · score 7.5

- **Plotting approach:** Boxes with counts at each step, exclusions to the right, and a thicker frame on the final set.
- **Why it works:** The standard layout makes the numbers easy to audit, and the heavy frame marks what is analysed.
- **Watch out:** Plain to look at. Aligning the box widths would make it tidier.
- **Draw this form:** `flowchart` in the [chart toolkit](filters/CHARTS.md)

<sub>Delwen L. Franzen, Benjamin Gregory Carlisle, Maia Salholz-Hillel et al. Institutional dashboards on clinical trial transparency for University Medical Centers: A case study. <i>PLoS Med</i> 2023, Fig 2. <a href="https://doi.org/10.1371/journal.pmed.1004175">10.1371/journal.pmed.1004175</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>

<a id="pmc10170345"></a>
### Plastics by origin and biodegradability

<img src="assets/science_figures/schematics/pmc10170345_Plastics_by_origin_and_biodegradability.jpg" width="620">

`quadrant` · score 7.5

- **Plotting approach:** A two-by-two grid with tinted cells for the plastic families, plus a small nested-circle note.
- **Why it works:** Two yes-or-no questions become two axes, which corrects the common mix-up of bio-based with biodegradable.
- **Watch out:** The dashed link and the circle note add a second idea that competes with the grid.

<sub>Fabiola Sciscione, Helen C. Hailes, Mark Miodownik. The performance and environmental impact of pro-oxidant additive containing plastics in the open unmanaged environment—a review of the evidence. <i>R Soc Open Sci</i> 2023, Figure 1. <a href="https://doi.org/10.1098/rsos.230089">10.1098/rsos.230089</a>. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changes: cropped from the article PDF, saved as JPEG.</sub>
