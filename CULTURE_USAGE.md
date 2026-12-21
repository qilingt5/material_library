# Corporate-culture usage guide

These images are stock material for **corporate-culture visuals** shown in static or animated sequences (for example a login screen). Every asset carries metadata saying **where in the corporate culture it can be applied**; see `assets/catalog.csv` columns `culture_values`, `applications`, `scenarios`, `history_phase`, `login_screen_fit`, `orientation`, `aspect_ratio`, `animation_fit`, `terrain_hazard`, `culture_note` (also in `assets/culture_tags.jsonl`).

The tags are rule-generated from each image's class, subject, features and tags (`tools/culture_tags.py`) and spot-checked by viewing; they are suggestions for designers, not approved brand guidance.

## Scenarios

| Scenario | Meaning | Assets |
|---|---|---|
| `corporate-culture` | Default: values, history, onboarding, recognition, internal communications | 879 |
| `risk-management;market-conditions` | Depicts hazardous terrain (mire, swamp, desert, precipitous cliff in fog, dangerous wetland wildlife): use for risk-management and market-condition scenes, such as risk dashboards, volatility reports and scenario planning | 17 |

## Culture values and where they apply

| Value | Typical applications | Assets |
|---|---|---|
| `wisdom-and-learning` | login-screen, learning-and-development-portal, onboarding-welcome, values-page | 107 |
| `integrity-and-ethics` | code-of-conduct-page, ethics-training, values-page | 13 |
| `dialogue-and-collaboration` | team-collaboration-page, town-hall-opener, workshop-slides | 5 |
| `leadership-and-vision` | leadership-message, annual-report-cover, keynote-opener | 101 |
| `craftsmanship-and-quality` | quality-and-product-page, brand-story, careers-page | 386 |
| `heritage-and-tradition` | about-us-history-timeline, anniversary-materials, brand-story | 504 |
| `trust-and-stability` | security-and-compliance-page, investor-relations-page, governance-slides | 139 |
| `excellence-and-achievement` | awards-and-recognition, sales-kickoff, milestone-celebration | 96 |
| `growth-and-renewal` | onboarding-welcome, new-year-message, sustainability-report, wellbeing-page | 171 |
| `resilience-and-endurance` | business-continuity-comms, change-management-sequence, long-service-recognition | 78 |
| `teamwork-and-community` | team-banner, internal-newsletter, volunteering-page | 91 |
| `transformation-and-change` | change-management-sequence, transformation-programme-intro | 11 |
| `creativity-and-arts` | innovation-lab-events, culture-and-events-page, employee-engagement-campaign | 206 |
| `innovation-and-curiosity` | innovation-programme, research-and-development-page, learning-and-development-portal | 75 |
| `trade-and-value` | finance-and-value-slides, market-overview-slides, procurement-and-partnership-page | 33 |
| `freedom-and-ambition` | careers-page, vision-statement-sequence, keynote-opener | 47 |
| `risk-awareness-and-resilience` | risk-management-dashboard, scenario-planning-slides, crisis-simulation-training, market-volatility-report | 17 |
| `sustainability-and-nature` | sustainability-report, esg-page, wellbeing-page | 390 |

## Login-screen visuals: ancient Greek humanistic portraits

`login_screen_fit = primary` marks a humanistic portrait, bust, herm or philosopher scene scoring 7 or more and at least 1200 px on its long edge; `candidate` is a smaller or weaker match. `orientation`/`aspect_ratio` tell which layout fits: portrait images suit a side panel or centred card, landscape images a full-bleed background or slow pan (Ken Burns). Roman-period items outside the Greek theme are excluded.

| Score | Orientation | Subject | Values | File |
|---|---|---|---|---|
| 10 | square (0.95) | Aristotle with a Bust of Homer (Rembrandt, 1653) | heritage-and-tradition, wisdom-and-learning, innovation-and-curiosity | [`met_437394_Aristotle_with_a_Bust_of_Homer.jpg`](assets/greek/09_reception/paintings/met_437394_Aristotle_with_a_Bust_of_Homer.jpg) |
| 10 | portrait (0.75) | Marble head of Epikouros (2nd c. CE, Roman copy of Hellenistic original, Pentelic) | heritage-and-tradition, wisdom-and-learning, leadership-and-vision | [`met_248475_Marble_head_of_Epikouros.jpg`](assets/greek/08_roman_greece/sculpture/met_248475_Marble_head_of_Epikouros.jpg) |
| 10 | landscape (1.5) | The Death of Socrates (Jacques-Louis David, 1787) | heritage-and-tradition, wisdom-and-learning, integrity-and-ethics | [`met_436105_The_Death_of_Socrates.jpg`](assets/greek/09_reception/paintings/met_436105_The_Death_of_Socrates.jpg) |
| 9 | portrait (0.81) | Marble head of an athlete (ca. 138–192 CE, Roman) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_248579_Marble_head_of_an_athlete.jpg`](assets/greek/08_roman_greece/sculpture/met_248579_Marble_head_of_an_athlete.jpg) |
| 9 | square (1.0) | Marble head of a woman wearing diadem and veil (425–400 BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_258079_Marble_head_of_a_woman_wearing_diadem`](assets/greek/06_classical/sculpture/met_258079_Marble_head_of_a_woman_wearing_diadem_and_veil.jpg) |
| 9 | landscape (1.31) | The School of Athens, after Raphael's fresco (engraving, ca. 1781) | heritage-and-tradition, wisdom-and-learning, dialogue-and-collaboration | [`met_716834_The_School_of_Athens_after_the_fresco`](assets/greek/09_reception/prints_drawings/met_716834_The_School_of_Athens_after_the_fresco_by_Raphael_in_the_Stanza_della_S.jpg) |
| 9 | portrait (0.75) | Marble head of a philosopher (Roman copy, 1st–2nd c. CE) | heritage-and-tradition, wisdom-and-learning | [`met_252887_Marble_head_of_a_philosopher.jpg`](assets/greek/06_classical/portraits_thinkers/met_252887_Marble_head_of_a_philosopher.jpg) |
| 9 | portrait (0.75) | Marble head of a Greek general in Corinthian helmet (Roman copy, 1st–2nd c. CE) | heritage-and-tradition, wisdom-and-learning, leadership-and-vision | [`met_251493_Marble_head_of_a_Greek_general.jpg`](assets/greek/06_classical/portraits_thinkers/met_251493_Marble_head_of_a_Greek_general.jpg) |
| 9 | portrait (0.83) | Marble head from a herm (late 5th c. BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_255016_Marble_head_from_a_herm.jpg`](assets/greek/06_classical/sculpture/met_255016_Marble_head_from_a_herm.jpg) |
| 9 | portrait (0.86) | Marble head of a bearded man from a herm, Attic (c.450–425 BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_255420_Marble_head_of_a_bearded_man_from_a_h`](assets/greek/06_classical/sculpture/met_255420_Marble_head_of_a_bearded_man_from_a_herm.jpg) |
| 8 | square (1.0) | Terracotta head of a woman (3rd c. BCE, Attic) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_255612_Terracotta_head_of_a_woman.jpg`](assets/greek/07_hellenistic/terracotta/met_255612_Terracotta_head_of_a_woman.jpg) |
| 8 | square (1.0) | Marble female herm (1st c. CE, Roman, Hellenistic style) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_254498_Marble_female_herm.jpg`](assets/greek/08_roman_greece/sculpture/met_254498_Marble_female_herm.jpg) |
| 8 | square (1.0) | Marble head of Herakles (1st–2nd c. CE, Roman) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_250678_Marble_head_of_Herakles.jpg`](assets/greek/08_roman_greece/sculpture/met_250678_Marble_head_of_Herakles.jpg) |
| 8 | square (0.94) | Carnelian gem with a portrait of Socrates (Roman, 1st c. BCE–CE) | heritage-and-tradition, wisdom-and-learning, integrity-and-ethics | [`met_244952_Carnelian_engraved_gem_with_a_portrai`](assets/greek/06_classical/portraits_thinkers/met_244952_Carnelian_engraved_gem_with_a_portrait_of_Sokrates.jpg) |
| 8 | portrait (0.79) | Terracotta head of Dionysos (1st c. BCE, Greek or Roman) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_248106_Terracotta_head_of_Dionysos.jpg`](assets/greek/07_hellenistic/portraits_thinkers/met_248106_Terracotta_head_of_Dionysos.jpg) |
| 8 | landscape (1.16) | The Death of Socrates (etching, 1790) | heritage-and-tradition, wisdom-and-learning, integrity-and-ethics | [`met_700444_The_Death_of_Socrates.jpg`](assets/greek/09_reception/prints_drawings/met_700444_The_Death_of_Socrates.jpg) |
| 8 | landscape (1.33) | Head of a youth from a marble grave stele, Attic (c.525 BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_254479_Head_of_a_youth_from_a_marble_stele_g`](assets/greek/05_archaic/sculpture/met_254479_Head_of_a_youth_from_a_marble_stele_grave_marker.jpg) |
| 8 | portrait (0.75) | Marble head of Athena (ca. 27 BCE–68 CE, Roman, archaizing) | heritage-and-tradition, wisdom-and-learning, leadership-and-vision | [`met_248642_Marble_head_of_Athena.jpg`](assets/greek/08_roman_greece/sculpture/met_248642_Marble_head_of_Athena.jpg) |
| 8 | portrait (0.75) | Marble head of Herakles (1st c. CE, Roman, Parian?) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_252932_Marble_head_of_Herakles.jpg`](assets/greek/08_roman_greece/sculpture/met_252932_Marble_head_of_Herakles.jpg) |
| 8 | portrait (0.77) | Marble head of a youth, Greek (c.490 BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_250744_Marble_head_of_a_youth.jpg`](assets/greek/05_archaic/sculpture/met_250744_Marble_head_of_a_youth.jpg) |
| 8 | portrait (0.75) | The Group, from Raphael's 'The School of Athens' (engraving, 1523) | heritage-and-tradition, dialogue-and-collaboration, wisdom-and-learning | [`met_342969_The_Group_from_Raphael_s_The_School_o`](assets/greek/09_reception/prints_drawings/met_342969_The_Group_from_Raphael_s_The_School_of_Athens.jpg) |
| 8 | portrait (0.74) | Diogenes seated before his barrel (chiaroscuro woodcut, Italian Renaissance) | heritage-and-tradition, wisdom-and-learning, integrity-and-ethics | [`met_354611_Diogenes_seated_before_his_barrel_rea`](assets/greek/09_reception/prints_drawings/met_354611_Diogenes_seated_before_his_barrel_reading_from_a_book_a_plucked_hen_st.jpg) |
| 8 | landscape (1.45) | Plato's Symposium: Socrates and his companions seated around a table (engraving, 1648) | heritage-and-tradition, wisdom-and-learning, integrity-and-ethics | [`met_399895_Plato_s_symposium_Socrates_and_his_co`](assets/greek/09_reception/prints_drawings/met_399895_Plato_s_symposium_Socrates_and_his_companions_seated_around_a_table_di.jpg) |
| 8 | square (0.98) | Bronze head of a youth, Greek (c.480–470 BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_251481_Bronze_head_of_a_youth.jpg`](assets/greek/06_classical/bronze/met_251481_Bronze_head_of_a_youth.jpg) |
| 8 | square (0.87) | Marble head of Zeus Ammon (ca. 120–160 CE, Roman) | heritage-and-tradition, wisdom-and-learning, leadership-and-vision | [`met_257864_Marble_head_of_Zeus_Ammon.jpg`](assets/greek/08_roman_greece/sculpture/met_257864_Marble_head_of_Zeus_Ammon.jpg) |
| 8 | portrait (0.84) | Marble head of a god, probably Dionysos (1st–2nd c. CE, Roman) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_251347_Marble_head_of_a_god_probably_Dionyso`](assets/greek/08_roman_greece/sculpture/met_251347_Marble_head_of_a_god_probably_Dionysos.jpg) |
| 8 | portrait (0.82) | Marble herm head of a bearded deity (Dionysos?), Attic (c.450 BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_256121_Marble_herm_head_of_a_bearded_deity.j`](assets/greek/06_classical/sculpture/met_256121_Marble_herm_head_of_a_bearded_deity.jpg) |
| 8 | landscape (1.33) | Limestone head of Apollo (Cypriot) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_242389_Limestone_head_of_Apollo.jpg`](assets/greek/07_hellenistic/portraits_thinkers/met_242389_Limestone_head_of_Apollo.jpg) |
| 8 | portrait (0.7) | The bust of Plato in a niche (etching and engraving, ca. 1620) | heritage-and-tradition, wisdom-and-learning, innovation-and-curiosity | [`met_387849_The_bust_of_Plato_in_a_niche.jpg`](assets/greek/09_reception/prints_drawings/met_387849_The_bust_of_Plato_in_a_niche.jpg) |
| 8 | portrait (0.75) | Terracotta head of a woman (late 4th c. BCE, Boeotian) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_330008_Terracotta_head.jpg`](assets/greek/07_hellenistic/portraits_thinkers/met_330008_Terracotta_head.jpg) |
| 7 | square (1.0) | Terracotta relief bust of a woman, East Greek (c.400 BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_249087_Terracotta_relief_with_bust_of_a_woma`](assets/greek/06_classical/terracotta/met_249087_Terracotta_relief_with_bust_of_a_woman.jpg) |
| 7 | square (1.0) | Terracotta relief bust of a woman, East Greek (2nd half 5th c. BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_252637_Terracotta_relief_bust_of_a_woman.jpg`](assets/greek/06_classical/terracotta/met_252637_Terracotta_relief_bust_of_a_woman.jpg) |
| 7 | square (1.0) | Terracotta head of a man (3rd–2nd c. BCE, South Italian) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_248397_Terracotta_head_of_a_man.jpg`](assets/greek/07_hellenistic/terracotta/met_248397_Terracotta_head_of_a_man.jpg) |
| 7 | square (1.0) | Marble head of Athena, the so-called Athena Medici (ca. 138–192 CE, Roman) | heritage-and-tradition, wisdom-and-learning, leadership-and-vision | [`met_258077_Marble_head_of_Athena_The_so_called_A`](assets/greek/08_roman_greece/sculpture/met_258077_Marble_head_of_Athena_The_so_called_Athena_Medici.jpg) |
| 7 | portrait (0.78) | Socrates looking in a mirror (17th-c. mezzotint) | heritage-and-tradition, wisdom-and-learning, integrity-and-ethics | [`met_338979_Socrates_Looking_in_a_Mirror.jpg`](assets/greek/09_reception/prints_drawings/met_338979_Socrates_Looking_in_a_Mirror.jpg) |
| 7 | portrait (0.68) | 'Alexander Visits the Sage Plato in his Mountain Cave' (Persian manuscript folio, 1597–98) | heritage-and-tradition, wisdom-and-learning, innovation-and-curiosity | [`met_446564_Alexander_Visits_the_Sage_Plato_in_hi`](assets/greek/09_reception/prints_drawings/met_446564_Alexander_Visits_the_Sage_Plato_in_his_Mountain_Cave_Folio_from_a_Kham.jpg) |
| 7 | portrait (0.72) | Aristotle, from 'Speculum Romanae Magnificentiae' (engraving, 1553) | heritage-and-tradition, wisdom-and-learning, innovation-and-curiosity | [`met_370768_Aristotle_from_Speculum_Romanae_Magni`](assets/greek/09_reception/prints_drawings/met_370768_Aristotle_from_Speculum_Romanae_Magnificentiae.jpg) |
| 7 | square (0.99) | Bronze herm (1st–2nd c. CE, Roman) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_246691_Bronze_herm.jpg`](assets/greek/08_roman_greece/bronze/met_246691_Bronze_herm.jpg) |
| 7 | square (0.99) | Bronze herm (1st–2nd c. CE, Roman) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_250735_Bronze_herm.jpg`](assets/greek/08_roman_greece/bronze/met_250735_Bronze_herm.jpg) |
| 7 | portrait (0.78) | Faience appliqué with a bust of Dionysos (3rd–1st c. BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_257518_Faience_appliqu_with_a_bust_of_Dionys`](assets/greek/07_hellenistic/portraits_thinkers/met_257518_Faience_appliqu_with_a_bust_of_Dionysos.jpg) |
| 7 | landscape (1.53) | The Death of Socrates (pen and ink drawing, ca. 1782) | heritage-and-tradition, wisdom-and-learning, integrity-and-ethics | [`met_426600_The_Death_of_Socrates.jpg`](assets/greek/09_reception/prints_drawings/met_426600_The_Death_of_Socrates.jpg) |
| 7 | portrait (0.69) | Wood roundel with a bust of Dionysos (2nd c. BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_256902_Wood_roundel_with_a_bust_of_Dionysos.`](assets/greek/07_hellenistic/other/met_256902_Wood_roundel_with_a_bust_of_Dionysos.jpg) |
| 7 | portrait (0.68) | Marble head of a woman (ca. 2nd c. BCE, from Egypt) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_330010_Marble_head_of_a_woman.jpg`](assets/greek/07_hellenistic/sculpture/met_330010_Marble_head_of_a_woman.jpg) |

**Candidates** (smaller or weaker): Terracotta portrait head of a philosopher?; Henning with a cast of the Parthenon frieze; Limestone grave stele of Sogenes, son of Sokrates; Twenty portraits of classical thinkers; Sixteen portraits of classical poets and thinkers; Dangerous plants lithograph with Socratic poisoning scene; Trompe-l'oeil quodlibet with portraits and antique heads; Old bearded man and youth in Greek-style clothing; Death of Socrates; Socrates quote graffiti on wooden desk


`secondary` (123 assets): human-figure statues and statuettes (kouroi, Tanagra figures, athletes) that work as supporting login or banner art; filter `login_screen_fit=secondary` in the CSV.


## Risk-management and market-condition scenes (hazardous terrain)

| Score | Terrain hazard | Subject | Suggested use | File |
|---|---|---|---|---|
| 9 | arid-desert | Dead camel thorn tree, Dead Vlei, Namibia (1) | risk dashboard, volatility report, scenario planning | [`Dead_Vlei_Sossusvlei_Namibia_2018_08_06_DD_085.j`](assets/plants/trees/Dead_Vlei_Sossusvlei_Namibia_2018_08_06_DD_085.jpg) |
| 9 | arid-desert | Dead camel thorn tree, Dead Vlei, Namibia (2) | risk dashboard, volatility report, scenario planning | [`Dead_Vlei_Sossusvlei_Namibia_2018_08_06_DD_086.j`](assets/plants/trees/Dead_Vlei_Sossusvlei_Namibia_2018_08_06_DD_086.jpg) |
| 8 | swamp | Snow-covered swamp by Hill Road, Charlton, Massachusetts | risk dashboard, volatility report, scenario planning | [`cc0_Snow_covered_swamp_by_Hill_Road_Charlton_MA_`](assets/plants/hazard_terrain/cc0_Snow_covered_swamp_by_Hill_Road_Charlton_MA_2025_01_20.jpg) |
| 8 | swamp | Three Sisters Swamp, bald cypress and still dark water | risk dashboard, volatility report, scenario planning | [`cc0_Three_Sisters_Swamp_2020.jpg`](assets/plants/hazard_terrain/cc0_Three_Sisters_Swamp_2020.jpg) |
| 8 | swamp | Tupelo/bald cypress swamp, McGehee Arkansas | risk dashboard, volatility report, scenario planning | [`cc0_Tupelo_swamp_in_Wiley_A_McGehee_Park_in_McGe`](assets/plants/hazard_terrain/cc0_Tupelo_swamp_in_Wiley_A_McGehee_Park_in_McGehee_AR.jpg) |
| 8 | arid-desert | Dead Vlei central tree with clouds | risk dashboard, volatility report, scenario planning | [`Dead_Vlei_Tree_central.jpg`](assets/plants/trees/Dead_Vlei_Tree_central.jpg) |
| 8 | precipitous-cliff-in-fog | Twisted larch trunk in fog, Valle d'Aosta | risk dashboard, volatility report, scenario planning | [`Bergtocht_van_Vens_naar_Bettex_in_Valle_d_Aosta_`](assets/plants/trees/Bergtocht_van_Vens_naar_Bettex_in_Valle_d_Aosta_Itali_Bomen_langs_bergpad_in_dichte_mist_0_18cec.jpg) |
| 7 | wetland-wildlife | Crocodile with open jaws at the water's edge | risk dashboard, volatility report, scenario planning | [`gbif_5938086063_Crocodylus_acutus.jpg`](assets/animals/reptiles/gbif_5938086063_Crocodylus_acutus.jpg) |
| 7 | swamp | Taupō Swamp, New Zealand | risk dashboard, volatility report, scenario planning | [`cc0_Taup_Swamp_2026.jpg`](assets/plants/hazard_terrain/cc0_Taup_Swamp_2026.jpg) |
| 7 | arid-desert | Acacia tree in Ein Khadra desert oasis, Sinai | risk dashboard, volatility report, scenario planning | [`Acacia_in_Ein_Khadra_Desert_Oasis_00_87.jpg`](assets/plants/trees/Acacia_in_Ein_Khadra_Desert_Oasis_00_87.jpg) |
| 7 | precipitous-cliff-in-fog | Larch above a cliff in dense mist, Valle d'Aosta | risk dashboard, volatility report, scenario planning | [`Bergtocht_van_Vens_naar_Bettex_in_Valle_d_Aosta_`](assets/plants/trees/Bergtocht_van_Vens_naar_Bettex_in_Valle_d_Aosta_Itali_Bomen_langs_bergpad_in_dichte_mist_0.jpg) |
| 7 | precipitous-cliff-in-fog | Pine trunk with burl in mist, Valle d'Aosta | risk dashboard, volatility report, scenario planning | [`Bergtocht_van_Vens_naar_Bettex_in_Valle_d_Aosta_`](assets/plants/trees/Bergtocht_van_Vens_naar_Bettex_in_Valle_d_Aosta_Itali_012.jpg) |
| 6 | swamp | Flooded bare-tree swamp, Big Swamp, Henrico | risk dashboard, volatility report, scenario planning | [`cc0_Big_Swamp_Henrico.jpg`](assets/plants/hazard_terrain/cc0_Big_Swamp_Henrico.jpg) |
| 6 | swamp | Seven Devils Swamp Natural Area | risk dashboard, volatility report, scenario planning | [`cc0_Seven_Devils_Swamp_Natural_Area_005.jpg`](assets/plants/hazard_terrain/cc0_Seven_Devils_Swamp_Natural_Area_005.jpg) |
| 5 | swamp | Swamp and pandanus trees, EcoPark Ancol | risk dashboard, volatility report, scenario planning | [`cc0_EcoPark_Ancol_swamp_and_trees.jpg`](assets/plants/hazard_terrain/cc0_EcoPark_Ancol_swamp_and_trees.jpg) |
| 5 | swamp | Green swamp pond with pandanus, EcoPark Ancol (tall crop) | risk dashboard, volatility report, scenario planning | [`cc0_Green_swamp.jpg`](assets/plants/hazard_terrain/cc0_Green_swamp.jpg) |
| 4 | swamp | Long Swamp watercourse | risk dashboard, volatility report, scenario planning | [`cc0_Long_Swamp_watercourse.jpg`](assets/plants/hazard_terrain/cc0_Long_Swamp_watercourse.jpg) |

Images of a true swamp, mire or bog: **9**. Some images show marsh plants (for example a marsh geranium or marsh cinquefoil) but not the terrain; these are tagged as ordinary culture assets, not hazards. Add swamp/mire scenes when sourced.


## Company-history narrative (Greek chronology)

The Greek set follows a founding-to-legacy arc that maps to a corporate-history sequence (`history_phase`):

| Greek period | `history_phase` | Use as |
|---|---|---|
| 01_neolithic_early_bronze | `origins-and-foundations` | founding era |
| 02_minoan | `origins-and-foundations` | first organised enterprise |
| 03_mycenaean | `origins-and-foundations` | consolidation of power and standards |
| 04_geometric_dark_age | `rebuilding-and-structure` | rebuilding after disruption |
| 05_archaic | `emergence-and-institutions` | institutions, rules and early markets |
| 06_classical | `peak-and-achievement` | golden age and signature achievements |
| 07_hellenistic | `expansion-and-reach` | global expansion and cultural exchange |
| 08_roman_greece | `legacy-and-continuity` | legacy, adoption and continuity |
| 09_reception | `legacy-and-continuity` | later influence of the founding ideas |

## Top assets per value


**wisdom-and-learning**: Aristotle with a Bust of Homer (10); Marble head of Epikouros (10); The Death of Socrates (10); Marble head of an athlete (9); Bowl on a high openwork stand, Attic (9); Bronze man and centaur, Greek (9)


**integrity-and-ethics**: The Death of Socrates (10); Carnelian gem with a portrait of Socrates (8); The Death of Socrates (8); Diogenes seated before his barrel (8); Plato's Symposium: Socrates and his companions s (8); Socrates looking in a mirror (7)


**dialogue-and-collaboration**: The School of Athens, after Raphael's fresco (9); Kylix with symposium tondo, Attic red-figure (9); Terracotta group of women seated around a well h (9); The Group, from Raphael's 'The School of Athens' (8); Plato's Symposium: Socrates and his companions s (8)


**leadership-and-vision**: Marble head of Epikouros (10); The Parthenon (10); Bearded vulture / lammergeier (9); Krater with octopus, Mycenaean (9); Glass alabastron perfume bottle (9); Gold stater of Alexander the Great (9)


**craftsmanship-and-quality**: Bronze statue of Eros sleeping (10); Marble statue of a kouros (10); Marble head of an athlete (9); Bridge-spouted jar, Kamares ware (9); Krater with octopus, Mycenaean (9); Neck-amphora with horseman, Chalcidian (9)


**heritage-and-tradition**: Aristotle with a Bust of Homer (10); Bronze statue of Eros sleeping (10); Marble head of Epikouros (10); Marble statue of a kouros (10); The Death of Socrates (10); The Parthenon (10)


**trust-and-stability**: The Parthenon (10); Rime-frosted pines in Brakelund, Sweden (9); Rain tree trunk over the Mekong at golden hour (9); Lemon tree flower and bud (9); Misty morning trees, Welte, Dülmen (9); Squat lekythos with figure, Attic red-figure (9)


**excellence-and-achievement**: Marble head of an athlete (9); Rain tree trunk over the Mekong at golden hour (9); Teddy-bear sunflower (9); Terracotta statuette of a draped woman (9); Terracotta statuette of a nude woman (9); Beech avenue in autumn light, Börnste (9)


**growth-and-renewal**: Blanket flower bud opening (9); Lemon tree flower and bud (9); Clematis 'Parisienne' flower interior (9); Common poppy interior (9); Pasque flower (9); Teddy-bear sunflower (9)


**resilience-and-endurance**: Dead camel thorn tree, Dead Vlei, Namibia (9); Dead camel thorn tree, Dead Vlei, Namibia (9); Rime-frosted pines in Brakelund, Sweden (9); Bearded vulture / lammergeier (9); Allium rothii flower head (9); Golden oak in November backlight, Bonfeld (8)


**teamwork-and-community**: Lemon tree flower and bud (9); Teddy-bear sunflower (9); Misty morning trees, Welte, Dülmen (9); Psykter with hoplites, Attic (9); Snowy egret (9); Dry beech leaves after drizzle (9)


**transformation-and-change**: High brown fritillary (9); Black-veined white (9); Autumn leaf butterfly (8); Ringlet butterfly (8); Berger's clouded yellow (8); Alpine clouded yellow (8)


**creativity-and-arts**: Marble statue of a kouros (10); The Death of Socrates (10); The Parthenon (10); Rain tree trunk over the Mekong at golden hour (9); Common poppy interior (9); High brown fritillary (9)


**innovation-and-curiosity**: Aristotle with a Bust of Homer (10); The Death of Socrates (10); Bowl on a high openwork stand, Attic (9); Bronze man and centaur, Greek (9); Bronze horse, Corinthian (9); Terracotta kernos for multiple offerings, Cyclad (9)


**trade-and-value**: Gold stater of Alexander the Great (9); Bowl on a high openwork stand, Attic (9); Calyx-krater, Attic red-figure (9); Red-figure calyx-krater (9); Gold oktadrachm of Ptolemy II Philadelphos (9); Silver tetradrachm of Philip II of Macedon (9)


**freedom-and-ambition**: Misty morning trees, Welte, Dülmen (9); Violet-crowned hummingbird / Eugenes spectabilis (9); Grey heron (9); Whooper swans (9); Honey bee (9); Pear tree in snowy field at dusk, Beilstein (8)


**risk-awareness-and-resilience**: Dead camel thorn tree, Dead Vlei, Namibia (9); Dead camel thorn tree, Dead Vlei, Namibia (9); Snow-covered swamp by Hill Road, Charlton, Massa (8); Twisted larch trunk in fog, Valle d'Aosta (8); Dead Vlei central tree with clouds (8); Three Sisters Swamp, bald cypress and still dark (8)


**sustainability-and-nature**: Common ostrich (9); Striated heron (9); Dead camel thorn tree, Dead Vlei, Namibia (9); Dead camel thorn tree, Dead Vlei, Namibia (9); Rime-frosted pines in Brakelund, Sweden (9); Bearded vulture / lammergeier (9)

