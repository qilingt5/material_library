# Corporate-culture usage guide

These images are stock material for **corporate-culture visuals** shown in static or animated sequences (for example a login screen). Every asset carries metadata saying **where in the corporate culture it can be applied**; see `assets/catalog.csv` columns `culture_values`, `applications`, `scenarios`, `history_phase`, `login_screen_fit`, `orientation`, `aspect_ratio`, `animation_fit`, `terrain_hazard`, `culture_note` (also in `assets/culture_tags.jsonl`).

The tags are rule-generated from each image's class, subject, features and tags (`tools/culture_tags.py`) and spot-checked by viewing; they are suggestions for designers, not approved brand guidance.

## Scenarios

| Scenario | Meaning | Assets |
|---|---|---|
| `corporate-culture` | Default: values, history, onboarding, recognition, internal communications | 1139 |
| `risk-management;market-conditions` | Depicts hazardous terrain (mire, swamp, desert, precipitous cliff in fog, dangerous wetland wildlife): use for risk-management and market-condition scenes, such as risk dashboards, volatility reports and scenario planning | 17 |

## Culture values and where they apply

| Value | Typical applications | Assets |
|---|---|---|
| `wisdom-and-learning` | login-screen, learning-and-development-portal, onboarding-welcome, values-page | 367 |
| `integrity-and-ethics` | code-of-conduct-page, ethics-training, values-page | 18 |
| `dialogue-and-collaboration` | team-collaboration-page, town-hall-opener, workshop-slides | 131 |
| `leadership-and-vision` | leadership-message, annual-report-cover, keynote-opener | 147 |
| `craftsmanship-and-quality` | quality-and-product-page, brand-story, careers-page | 490 |
| `heritage-and-tradition` | about-us-history-timeline, anniversary-materials, brand-story | 523 |
| `trust-and-stability` | security-and-compliance-page, investor-relations-page, governance-slides | 150 |
| `excellence-and-achievement` | awards-and-recognition, sales-kickoff, milestone-celebration | 166 |
| `growth-and-renewal` | onboarding-welcome, new-year-message, sustainability-report, wellbeing-page | 171 |
| `resilience-and-endurance` | business-continuity-comms, change-management-sequence, long-service-recognition | 159 |
| `teamwork-and-community` | team-banner, internal-newsletter, volunteering-page | 139 |
| `transformation-and-change` | change-management-sequence, transformation-programme-intro | 21 |
| `creativity-and-arts` | innovation-lab-events, culture-and-events-page, employee-engagement-campaign | 374 |
| `innovation-and-curiosity` | innovation-programme, research-and-development-page, learning-and-development-portal | 167 |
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
| 9 | square (0.87) | Alexander von Humboldt seated before a Andean volcano | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_437640_baron_alexander_von_humboldt_1769_185`](assets/people/scientists/alexander_von_humboldt/met_437640_baron_alexander_von_humboldt_1769_1859.jpg) |
| 9 | landscape (1.31) | The School of Athens, after Raphael's fresco (engraving, ca. 1781) | heritage-and-tradition, wisdom-and-learning, dialogue-and-collaboration | [`met_716834_The_School_of_Athens_after_the_fresco`](assets/greek/09_reception/prints_drawings/met_716834_The_School_of_Athens_after_the_fresco_by_Raphael_in_the_Stanza_della_S.jpg) |
| 9 | portrait (0.76) | Antoine and Marie-Anne Lavoisier, David double portrait | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_436106_antoine_laurent_lavoisier_1743_1794_a`](assets/people/scientists/antoine_lavoisier/met_436106_antoine_laurent_lavoisier_1743_1794_and_marie_anne.jpg) |
| 9 | portrait (0.75) | Marble head of a philosopher (Roman copy, 1st–2nd c. CE) | heritage-and-tradition, wisdom-and-learning | [`met_252887_Marble_head_of_a_philosopher.jpg`](assets/greek/06_classical/portraits_thinkers/met_252887_Marble_head_of_a_philosopher.jpg) |
| 9 | portrait (0.74) | Victor Hugo by Rodin, bronze bust | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_204668_victor_hugo.jpg`](assets/people/writers/victor_hugo/met_204668_victor_hugo.jpg) |
| 9 | portrait (0.75) | Marble head of a Greek general in Corinthian helmet (Roman copy, 1st–2nd c. CE) | heritage-and-tradition, wisdom-and-learning, leadership-and-vision | [`met_251493_Marble_head_of_a_Greek_general.jpg`](assets/greek/06_classical/portraits_thinkers/met_251493_Marble_head_of_a_Greek_general.jpg) |
| 9 | portrait (0.78) | Sir John Herschel, three-quarter study | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_283097_sir_john_herschel.jpg`](assets/people/scientists/john_herschel/met_283097_sir_john_herschel.jpg) |
| 9 | portrait (0.77) | Sir John Herschel, warm-toned albumen print | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_282064_sir_john_herschel.jpg`](assets/people/scientists/john_herschel/met_282064_sir_john_herschel.jpg) |
| 9 | portrait (0.83) | Marble head from a herm (late 5th c. BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_255016_Marble_head_from_a_herm.jpg`](assets/greek/06_classical/sculpture/met_255016_Marble_head_from_a_herm.jpg) |
| 9 | portrait (0.76) | William Shakespeare, Droeshout-type engraving | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_708317_william_shakespeare.jpg`](assets/people/writers/william_shakespeare/met_708317_william_shakespeare.jpg) |
| 9 | portrait (0.8) | Sir John Herschel by Julia Margaret Cameron, carbon print | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_263166_sir_john_herschel.jpg`](assets/people/scientists/john_herschel/met_263166_sir_john_herschel.jpg) |
| 9 | portrait (0.79) | Sir John Herschel, Cameron carbon print, grey tone | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_268827_sir_john_herschel.jpg`](assets/people/scientists/john_herschel/met_268827_sir_john_herschel.jpg) |
| 9 | portrait (0.59) | Oscar Wilde, fur-collared portrait by Sarony | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_285691_oscar_wilde.jpg`](assets/people/writers/oscar_wilde/met_285691_oscar_wilde.jpg) |
| 9 | portrait (0.79) | Walt Whitman, oil portrait with white beard | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_10068_walt_whitman.jpg`](assets/people/writers/walt_whitman/met_10068_walt_whitman.jpg) |
| 9 | portrait (0.86) | Marble head of a bearded man from a herm, Attic (c.450–425 BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_255420_Marble_head_of_a_bearded_man_from_a_h`](assets/greek/06_classical/sculpture/met_255420_Marble_head_of_a_bearded_man_from_a_herm.jpg) |
| 9 | portrait (0.76) | Gustav Mahler by Rodin, bronze head | wisdom-and-learning, creativity-and-arts, teamwork-and-community | [`met_490027_gustav_mahler.jpg`](assets/people/musicians/gustav_mahler/met_490027_gustav_mahler.jpg) |
| 9 | portrait (0.81) | Benjamin Franklin by Duplessis, red fur-collared coat | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_436238_benjamin_franklin_1706_1790.jpg`](assets/people/scientists/benjamin_franklin/met_436238_benjamin_franklin_1706_1790.jpg) |
| 9 | portrait (0.78) | Benjamin Franklin, Houdon marble bust | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_208578_benjamin_franklin_1706_1790.jpg`](assets/people/scientists/benjamin_franklin/met_208578_benjamin_franklin_1706_1790.jpg) |
| 9 | portrait (0.75) | Archimedes thoughtful, Domenico Fetti painting | wisdom-and-learning, innovation-and-curiosity, trust-and-stability | [`commons_Domenico_Fetti_Archimedes_1620.jpg`](assets/people/mathematicians/archimedes/commons_Domenico_Fetti_Archimedes_1620.jpg) |
| 9 | square (0.92) | Albert Einstein, bold chalk-style portrait | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`si_npg_065_albert_einstein.jpg`](assets/people/scientists/albert_einstein/si_npg_065_albert_einstein.jpg) |
| 9 | portrait (0.85) | Alexander von Humboldt, oil portrait 1855 | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`si_npg_083_alexander_von_humboldt.jpg`](assets/people/scientists/alexander_von_humboldt/si_npg_083_alexander_von_humboldt.jpg) |
| 9 | portrait (0.65) | Voltaire, marble head against blue | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_205459_voltaire_fran_ois_marie_arouet_1694_1`](assets/people/writers/voltaire/met_205459_voltaire_fran_ois_marie_arouet_1694_1778.jpg) |
| 9 | landscape (1.29) | Walt Whitman in Camden, wide chair study (Eakins school) | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`si_hmsg_033_walt_whitman_in_camden_n_j.jpg`](assets/people/writers/walt_whitman/si_hmsg_033_walt_whitman_in_camden_n_j.jpg) |
| 9 | landscape (1.35) | Louis Armstrong playing the trumpet, 1947 colour photograph | wisdom-and-learning, creativity-and-arts, teamwork-and-community | [`si_npg_064_louis_armstrong.jpg`](assets/people/musicians/louis_armstrong/si_npg_064_louis_armstrong.jpg) |
| 9 | portrait (0.75) | Edgar Allan Poe, photogravure portrait | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`si_npg_078_edgar_allan_poe.jpg`](assets/people/writers/edgar_allan_poe/si_npg_078_edgar_allan_poe.jpg) |
| 9 | portrait (0.72) | Walt Whitman, strong profile portrait | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`si_hmsg_037_walt_whitman_in_camden_n_j.jpg`](assets/people/writers/walt_whitman/si_hmsg_037_walt_whitman_in_camden_n_j.jpg) |
| 8 | portrait (0.75) | Benjamin Franklin by Duplessis in ornate gilt frame | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_436236_benjamin_franklin_1706_1790.jpg`](assets/people/scientists/benjamin_franklin/met_436236_benjamin_franklin_1706_1790.jpg) |
| 8 | portrait (0.74) | Euclid, Italian Baroque painting | wisdom-and-learning, innovation-and-curiosity, trust-and-stability | [`commons_Italian_Euclid_Google_Art_Project.jpg`](assets/people/mathematicians/euclid/commons_Italian_Euclid_Google_Art_Project.jpg) |
| 8 | square (1.0) | Terracotta head of a woman (3rd c. BCE, Attic) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_255612_Terracotta_head_of_a_woman.jpg`](assets/greek/07_hellenistic/terracotta/met_255612_Terracotta_head_of_a_woman.jpg) |
| 8 | square (1.0) | Marble female herm (1st c. CE, Roman, Hellenistic style) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_254498_Marble_female_herm.jpg`](assets/greek/08_roman_greece/sculpture/met_254498_Marble_female_herm.jpg) |
| 8 | square (1.0) | Marble head of Herakles (1st–2nd c. CE, Roman) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_250678_Marble_head_of_Herakles.jpg`](assets/greek/08_roman_greece/sculpture/met_250678_Marble_head_of_Herakles.jpg) |
| 8 | square (0.94) | Carnelian gem with a portrait of Socrates (Roman, 1st c. BCE–CE) | heritage-and-tradition, wisdom-and-learning, integrity-and-ethics | [`met_244952_Carnelian_engraved_gem_with_a_portrai`](assets/greek/06_classical/portraits_thinkers/met_244952_Carnelian_engraved_gem_with_a_portrait_of_Sokrates.jpg) |
| 8 | portrait (0.82) | Head of Balzac, Rodin bronze | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_207515_head_of_balzac.jpg`](assets/people/writers/honor_de_balzac/met_207515_head_of_balzac.jpg) |
| 8 | portrait (0.79) | Terracotta head of Dionysos (1st c. BCE, Greek or Roman) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_248106_Terracotta_head_of_Dionysos.jpg`](assets/greek/07_hellenistic/portraits_thinkers/met_248106_Terracotta_head_of_Dionysos.jpg) |
| 8 | portrait (0.79) | Gioachino Rossini, terracotta bust | wisdom-and-learning, creativity-and-arts, teamwork-and-community | [`met_817184_gioachino_rossini_1792_1868.jpg`](assets/people/musicians/gioachino_rossini/met_817184_gioachino_rossini_1792_1868.jpg) |
| 8 | landscape (1.16) | The Death of Socrates (etching, 1790) | heritage-and-tradition, wisdom-and-learning, integrity-and-ethics | [`met_700444_The_Death_of_Socrates.jpg`](assets/greek/09_reception/prints_drawings/met_700444_The_Death_of_Socrates.jpg) |
| 8 | landscape (1.33) | Head of a youth from a marble grave stele, Attic (c.525 BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_254479_Head_of_a_youth_from_a_marble_stele_g`](assets/greek/05_archaic/sculpture/met_254479_Head_of_a_youth_from_a_marble_stele_grave_marker.jpg) |
| 8 | portrait (0.75) | Marble head of Athena (ca. 27 BCE–68 CE, Roman, archaizing) | heritage-and-tradition, wisdom-and-learning, leadership-and-vision | [`met_248642_Marble_head_of_Athena.jpg`](assets/greek/08_roman_greece/sculpture/met_248642_Marble_head_of_Athena.jpg) |
| 8 | portrait (0.75) | Marble head of Herakles (1st c. CE, Roman, Parian?) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_252932_Marble_head_of_Herakles.jpg`](assets/greek/08_roman_greece/sculpture/met_252932_Marble_head_of_Herakles.jpg) |
| 8 | portrait (0.69) | Pythagoras, marble herm bust | wisdom-and-learning, innovation-and-curiosity, trust-and-stability | [`commons_Pythagoras_in_the_Roman_Forum_Colosseum.`](assets/people/mathematicians/pythagoras/commons_Pythagoras_in_the_Roman_Forum_Colosseum.jpg) |
| 8 | portrait (0.86) | Benjamin Franklin, hand-coloured aquatint | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_722451_benjamin_franklin.jpg`](assets/people/scientists/benjamin_franklin/met_722451_benjamin_franklin.jpg) |
| 8 | portrait (0.77) | Marble head of a youth, Greek (c.490 BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_250744_Marble_head_of_a_youth.jpg`](assets/greek/05_archaic/sculpture/met_250744_Marble_head_of_a_youth.jpg) |
| 8 | portrait (0.82) | Benjamin Franklin, oval mezzotint with inscription | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_371976_benjamin_franklin.jpg`](assets/people/scientists/benjamin_franklin/met_371976_benjamin_franklin.jpg) |
| 8 | portrait (0.7) | Mary Shelley, marble bust | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_830891_mary_shelley_1797_1851.jpg`](assets/people/writers/mary_shelley/met_830891_mary_shelley_1797_1851.jpg) |
| 8 | portrait (0.75) | The Group, from Raphael's 'The School of Athens' (engraving, 1523) | heritage-and-tradition, dialogue-and-collaboration, wisdom-and-learning | [`met_342969_The_Group_from_Raphael_s_The_School_o`](assets/greek/09_reception/prints_drawings/met_342969_The_Group_from_Raphael_s_The_School_of_Athens.jpg) |
| 8 | portrait (0.76) | Gioacchino Rossini by Nadar, 1856 | wisdom-and-learning, creativity-and-arts, teamwork-and-community | [`met_266902_gioacchino_rossini.jpg`](assets/people/musicians/gioachino_rossini/met_266902_gioacchino_rossini.jpg) |
| 8 | portrait (0.74) | Diogenes seated before his barrel (chiaroscuro woodcut, Italian Renaissance) | heritage-and-tradition, wisdom-and-learning, integrity-and-ethics | [`met_354611_Diogenes_seated_before_his_barrel_rea`](assets/greek/09_reception/prints_drawings/met_354611_Diogenes_seated_before_his_barrel_reading_from_a_book_a_plucked_hen_st.jpg) |
| 8 | portrait (0.68) | Bust of 'Pseudo-Seneca', Rubens red-chalk-and-ink drawing | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_459195_bust_of_pseudo_seneca.jpg`](assets/people/writers/seneca/met_459195_bust_of_pseudo_seneca.jpg) |
| 8 | portrait (0.67) | Benjamin Franklin, framed gold miniature | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_15056_benjamin_franklin.jpg`](assets/people/scientists/benjamin_franklin/met_15056_benjamin_franklin.jpg) |
| 8 | portrait (0.79) | Edgar Allan Poe, Manet etching in a circle | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_336385_portrait_of_edgar_allan_poe.jpg`](assets/people/writers/edgar_allan_poe/met_336385_portrait_of_edgar_allan_poe.jpg) |
| 8 | portrait (0.72) | Andreas Vesalius, anatomist, woodcut half-length | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_692287_portrait_of_andreas_vesalius_half_len`](assets/people/scientists/andreas_vesalius/met_692287_portrait_of_andreas_vesalius_half_length_in_profil.jpg) |
| 8 | landscape (1.64) | Ovid among the Scythians, Delacroix | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_439631_ovid_among_the_scythians.jpg`](assets/people/writers/ovid/met_439631_ovid_among_the_scythians.jpg) |
| 8 | landscape (1.45) | Plato's Symposium: Socrates and his companions seated around a table (engraving, 1648) | heritage-and-tradition, wisdom-and-learning, integrity-and-ethics | [`met_399895_Plato_s_symposium_Socrates_and_his_co`](assets/greek/09_reception/prints_drawings/met_399895_Plato_s_symposium_Socrates_and_his_companions_seated_around_a_table_di.jpg) |
| 8 | portrait (0.68) | William Shakespeare, oval engraving with crest and verse | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_708308_william_shakespeare.jpg`](assets/people/writers/william_shakespeare/met_708308_william_shakespeare.jpg) |
| 8 | portrait (0.65) | William Shakespeare, oval engraving with musical trophies | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_708367_william_shakespeare.jpg`](assets/people/writers/william_shakespeare/met_708367_william_shakespeare.jpg) |
| 8 | portrait (0.7) | Benjamin Franklin seated, engraving with Latin motto | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_720447_portrait_of_benjamin_franklin.jpg`](assets/people/scientists/benjamin_franklin/met_720447_portrait_of_benjamin_franklin.jpg) |
| 8 | portrait (0.63) | Seneca bust in a stonework niche, engraved | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_771134_the_bust_of_seneca_in_a_stonework_nic`](assets/people/writers/seneca/met_771134_the_bust_of_seneca_in_a_stonework_niche.jpg) |
| 8 | portrait (0.76) | Dante Alighieri, engraved portrait with allegories | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_724632_portrait_of_dante_alighieri.jpg`](assets/people/writers/dante_alighieri/met_724632_portrait_of_dante_alighieri.jpg) |
| 8 | square (0.91) | Benjamin Franklin ivory miniature in ebony frame | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_436109_benjamin_franklin_1706_1790_after_a_p`](assets/people/scientists/benjamin_franklin/met_436109_benjamin_franklin_1706_1790_after_a_painting_by_gr.jpg) |
| 8 | portrait (0.75) | John Milton aged 62, Faithorne engraving | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_826755_john_milton.jpg`](assets/people/writers/john_milton/met_826755_john_milton.jpg) |
| 8 | portrait (0.76) | Galileo Galilei in an ornamental cartouche | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_358902_portrait_of_galileo_galilei_set_withi`](assets/people/scientists/galileo_galilei/met_358902_portrait_of_galileo_galilei_set_within_an_elaborat.jpg) |
| 8 | portrait (0.56) | Sir Isaac Newton, cigarette-card chromolithograph | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_420685_sir_isaac_newton_printer_s_sample_for`](assets/people/scientists/isaac_newton/met_420685_sir_isaac_newton_printer_s_sample_for_the_world_s_.jpg) |
| 8 | portrait (0.57) | Galileo, cigarette-card chromolithograph | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_420663_galileo_galilei_printer_s_sample_for_`](assets/people/scientists/galileo_galilei/met_420663_galileo_galilei_printer_s_sample_for_the_world_s_i.jpg) |
| 8 | square (0.98) | Bronze head of a youth, Greek (c.480–470 BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_251481_Bronze_head_of_a_youth.jpg`](assets/greek/06_classical/bronze/met_251481_Bronze_head_of_a_youth.jpg) |
| 8 | square (0.87) | Marble head of Zeus Ammon (ca. 120–160 CE, Roman) | heritage-and-tradition, wisdom-and-learning, leadership-and-vision | [`met_257864_Marble_head_of_Zeus_Ammon.jpg`](assets/greek/08_roman_greece/sculpture/met_257864_Marble_head_of_Zeus_Ammon.jpg) |
| 8 | portrait (0.84) | Marble head of a god, probably Dionysos (1st–2nd c. CE, Roman) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_251347_Marble_head_of_a_god_probably_Dionyso`](assets/greek/08_roman_greece/sculpture/met_251347_Marble_head_of_a_god_probably_Dionysos.jpg) |
| 8 | portrait (0.82) | Marble herm head of a bearded deity (Dionysos?), Attic (c.450 BCE) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_256121_Marble_herm_head_of_a_bearded_deity.j`](assets/greek/06_classical/sculpture/met_256121_Marble_herm_head_of_a_bearded_deity.jpg) |
| 8 | landscape (1.33) | Limestone head of Apollo (Cypriot) | heritage-and-tradition, wisdom-and-learning, craftsmanship-and-quality | [`met_242389_Limestone_head_of_Apollo.jpg`](assets/greek/07_hellenistic/portraits_thinkers/met_242389_Limestone_head_of_Apollo.jpg) |
| 8 | portrait (0.78) | John Milton, oval engraving after Faithorne | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_735051_john_milton.jpg`](assets/people/writers/john_milton/met_735051_john_milton.jpg) |
| 8 | portrait (0.7) | Voltaire, marble bust with open collar | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_195532_voltaire.jpg`](assets/people/writers/voltaire/met_195532_voltaire.jpg) |
| 8 | portrait (0.75) | Jean-Jacques Rousseau, bust | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_190711_jean_jacques_rousseau_1712_1778.jpg`](assets/people/writers/jean_jacques_rousseau/met_190711_jean_jacques_rousseau_1712_1778.jpg) |
| 8 | portrait (0.69) | Charles Darwin, painted-plaster bust | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`met_187137_charles_darwin.jpg`](assets/people/scientists/charles_darwin/met_187137_charles_darwin.jpg) |
| 8 | portrait (0.73) | Voltaire, Houdon bronze bust | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_190710_voltaire_marie_fran_ois_arouet_1694_1`](assets/people/writers/voltaire/met_190710_voltaire_marie_fran_ois_arouet_1694_1778.jpg) |
| 8 | square (0.96) | Mark Twain, Nicholson woodcut 1902 | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`si_npg_053_samuel_clemens.jpg`](assets/people/writers/mark_twain/si_npg_053_samuel_clemens.jpg) |
| 8 | portrait (0.72) | Sophocles, engraved herm portrait | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_398619_sophocles.jpg`](assets/people/writers/sophocles/met_398619_sophocles.jpg) |
| 8 | portrait (0.7) | The bust of Plato in a niche (etching and engraving, ca. 1620) | heritage-and-tradition, wisdom-and-learning, innovation-and-curiosity | [`met_387849_The_bust_of_Plato_in_a_niche.jpg`](assets/greek/09_reception/prints_drawings/met_387849_The_bust_of_Plato_in_a_niche.jpg) |
| 8 | portrait (0.82) | Ludwig van Beethoven, oil portrait 1875 | wisdom-and-learning, creativity-and-arts, teamwork-and-community | [`si_saam_088_ludwig_van_beethoven.jpg`](assets/people/musicians/ludwig_van_beethoven/si_saam_088_ludwig_van_beethoven.jpg) |
| 8 | portrait (0.83) | Alexander Graham Bell, marble bust 1922 | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`si_npg_085_alexander_graham_bell.jpg`](assets/people/scientists/alexander_graham_bell/si_npg_085_alexander_graham_bell.jpg) |
| 8 | portrait (0.84) | Alexander Graham Bell, profile oil portrait 1919 | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`si_npg_069_alexander_graham_bell.jpg`](assets/people/scientists/alexander_graham_bell/si_npg_069_alexander_graham_bell.jpg) |
| 8 | landscape (1.23) | Thomas Edison among his phonograph apparatus, 1890 oil portrait | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`si_npg_055_thomas_alva_edison.jpg`](assets/people/scientists/thomas_edison/si_npg_055_thomas_alva_edison.jpg) |
| 8 | portrait (0.83) | Lord Byron resting his head on his hand, lithograph | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`si_nmah_042_lord_byron.jpg`](assets/people/writers/lord_byron/si_nmah_042_lord_byron.jpg) |
| 8 | portrait (0.77) | Alexander Graham Bell, white-bearded portrait c. 1900 | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`si_npg_058_alexander_graham_bell.jpg`](assets/people/scientists/alexander_graham_bell/si_npg_058_alexander_graham_bell.jpg) |
| 8 | portrait (0.77) | Edgar Allan Poe, oval lithograph 1857 | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`si_npg_076_edgar_allan_poe.jpg`](assets/people/writers/edgar_allan_poe/si_npg_076_edgar_allan_poe.jpg) |
| 8 | portrait (0.74) | Seneca bust in a niche, Rubens-school engraving | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`met_387848_the_bust_of_seneca_in_a_niche.jpg`](assets/people/writers/seneca/met_387848_the_bust_of_seneca_in_a_niche.jpg) |
| 8 | portrait (0.74) | Galileo Galilei, engraved portrait with caption | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`si_chndm_018_portrait_of_galileo_galilei_1562_16`](assets/people/scientists/galileo_galilei/si_chndm_018_portrait_of_galileo_galilei_1562_1642.jpg) |
| 8 | portrait (0.68) | Blaise Pascal, oval engraving with caption | wisdom-and-learning, innovation-and-curiosity, trust-and-stability | [`si_chndm_009_portrait_of_blaise_pascal_1623_1662`](assets/people/mathematicians/blaise_pascal/si_chndm_009_portrait_of_blaise_pascal_1623_1662.jpg) |
| 8 | portrait (0.68) | Alexander Graham Bell, c. 1895 studio portrait | wisdom-and-learning, innovation-and-curiosity, resilience-and-endurance | [`si_npg_079_alexander_graham_bell.jpg`](assets/people/scientists/alexander_graham_bell/si_npg_079_alexander_graham_bell.jpg) |
| 8 | portrait (0.67) | Charles Dickens as a young man, marble bust 1842 | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`si_saam_103_charles_dickens.jpg`](assets/people/writers/charles_dickens/si_saam_103_charles_dickens.jpg) |
| 8 | portrait (0.66) | Lord Byron, marble bust 1823 | wisdom-and-learning, creativity-and-arts, dialogue-and-collaboration | [`si_saam_104_lord_byron.jpg`](assets/people/writers/lord_byron/si_saam_104_lord_byron.jpg) |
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

**Candidates** (smaller or weaker): Terracotta portrait head of a philosopher?; Henning with a cast of the Parthenon frieze; Limestone grave stele of Sogenes, son of Sokrates; Twenty portraits of classical thinkers; Sixteen portraits of classical poets and thinkers; Dangerous plants lithograph with Socratic poisoning scene; Trompe-l'oeil quodlibet with portraits and antique heads; Old bearded man and youth in Greek-style clothing; Death of Socrates; Socrates quote graffiti on wooden desk; Al-Khwarizmi, monument bust in Madrid; Charles Babbage, oval wood engraving 1871; René Descartes, engraved portrait; Archimedes, tobacco-card chromolithograph; Blaise Pascal, oval engraving; Joseph-Louis Lagrange, head-and-shoulders engraving; Ludwig van Beethoven, 1892 bust photograph; Igor Stravinsky, 1925 pen caricature; Johannes Brahms, bearded close portrait; Louis Armstrong, front-facing 1953 portrait; Louis Armstrong playing the trumpet, 1953; Claude Debussy, window-side portrait; Frédéric Chopin, head-and-shoulders portrait; Franz Liszt, 1884 cabinet card; Franz Schubert, spectacled portrait; Franz Schubert, Detroit Publishing postcard; Giacomo Puccini, arms crossed, c. 1908; Gustav Mahler seated, c. 1909; Igor Stravinsky at the piano with score; Ludwig van Beethoven, photograph of a painting; Claude Debussy, early photograph with name caption; Claude Debussy, seated half-length in dark clothing; Felix Mendelssohn, Detroit Publishing postcard; Frédéric Chopin in profile, Detroit Publishing postcard; Franz Liszt in profile, Detroit Publishing postcard; Giacomo Puccini, c. 1907 portrait; Igor Stravinsky, hand-on-chin portrait c. 1937; J.S. Bach, Detroit Publishing postcard; Joseph Haydn, Detroit Publishing postcard; Robert Schumann, Detroit Publishing postcard; Franz Liszt at the piano, rear view; Giacomo Puccini, bowler hat and overcoat; Johann Sebastian Bach, Haussmann-type portrait with score; Ludwig van Beethoven, c. 1870 oval chromolithograph; Richard Wagner, sepia mezzotint portrait; Felix Mendelssohn-Bartholdy, photomechanical print; Giuseppe Verdi, photomechanical print with signature; Louis Armstrong with cornet, c. 1928 print; Leopold Mozart with Wolfgang and Nannerl, engraving; Louis Pasteur, plaster bust; Louis Pasteur, small bronze head on socle; Franklin parian-porcelain bust; Benjamin Franklin, wax profile relief in a black frame; Albert Einstein, Liebermann sketch; Benjamin Franklin, oval portrait after Greuze; Joseph Priestley, pencil-style portrait; Antonie van Leeuwenhoek, microscopist, pen drawing; Charles Darwin, c. 1870 sepia photograph; Sir Ernest Rutherford, studio portrait; Marie Skłodowska Curie, seated profile; Niels Bohr, young physicist; Nikola Tesla, c. 1890 negative portrait; Albert Einstein, 1921 studio photograph; Ernest Rutherford, portrait 1908; Marie Curie, standing portrait; Michael Faraday, daguerreotype; Thomas Edison reading a newspaper, 1929; Sir John Herschel, mounted albumen print with handwritten note; Sir John Herschel, small print on mount; Max Planck at his desk; William Harvey, carte-de-visite albumen print; Charles Darwin, 1890 etching; Edmond Halley, 1749 oval engraving; Leonardo da Vinci, engraved portrait with Latin caption; Nikola Tesla, engraved portrait; Alexander von Humboldt, lithograph bust portrait; Franklin cigarette card with lightning bolts; Benjamin Franklin, small oval engraving on a plinth; Joseph Priestley, c. 1794 engraving; Leonardo da Vinci, caricature-series portrait; Michael Faraday, stipple engraving; Thomas A. Edison, cigarette-card portrait; Thomas Alva Edison with lightning and bulb; Thomas Edison with apparatus, 1891 wood engraving; Antoine Lavoisier, engraved caption sheet; Benjamin Franklin seated, engraving; Dante Alighieri, plaster bust with laurel; Balzac, Rodin terracotta head; Sappho, marble relief tondo; Sappho, Vinnie Ream marble statue; Victor Hugo, bronze bust with name plate; Seated Voltaire, tinted plaster statuette; Lord Byron, parian bust; Voltaire, ceramic bust on ornate base; William Shakespeare, bronze standing statuette; William Shakespeare, parian porcelain bust; Edgar Allan Poe, silhouette cut-paper; Friedrich Schiller, colour print of a painted portrait; Confucius, Japanese hanging-scroll portrait; Mark Twain, oil portrait; Murasaki Shikibu writing the Tale of Genji at Ishiyama-dera; Shakespeare Reading, William Page oil painting; Walt Whitman in Camden, close seated portrait; Leo Tolstoy, 1897 seated photograph; Oscar Wilde, later portrait negative; Oscar Wilde seated in a fur coat, c. 1882; Walt Whitman in Camden, fur-wrap study; Walt Whitman in profile, Camden; Charles Dickens, seated albumen portrait; Charles Dickens, seated glass-plate negative; Mark Twain walking in white suit, 1906; Oscar Wilde seated by Sarony, 1882; Sappho, Julia Margaret Cameron profile; Victor Hugo in profile, 1852 salted paper print; Shakespeare Reading, photograph of a statuette-pose; Mark Twain; Mark Twain in white at the billiard table; Rabindranath Tagore standing, 1916; Goethe, print after Stieler's 1828 painting; Edgar Allan Poe, cigarette card with raven; Emily Dickinson, head-and-shoulders lithograph; Friedrich von Schiller, engraved portrait; Honoré de Balzac, oval ornamental engraving; Rousseau, oval engraving with label; Jean-Jacques Rousseau, colour aquatint; The young Goethe, woodcut-style profile; John Milton, three-quarter stipple engraving; John Milton aged 21, framed with busts and verse; John Milton as a youth, laurel wreath frame; Leo Tolstoy, 1905 steel-engraved portrait; Lord Byron, engraved portrait c. 1840; Miguel de Cervantes, engraved portrait; Molière, portrait engraving; Sappho, 1802 stipple engraving; Victor Hugo, Daumier caricature lithograph; Victor Hugo in a Gothic frame, etching; Victor Hugo, Rodin etching 1885; William Shakespeare, steel engraving with signature; William Shakespeare, Chandos-type mezzotint; John Milton, engraved monument frontispiece; Mark Twain, cigarette card; Matsuo Bashō, ukiyo-e print; Murasaki Shikibu at her desk, woodblock parody; William Shakespeare, pictogram-style etching


`secondary` (129 assets): human-figure statues and statuettes (kouroi, Tanagra figures, athletes) that work as supporting login or banner art; filter `login_screen_fit=secondary` in the CSV.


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


## Historical figures: mathematicians, scientists, writers, musicians

Portraits in `assets/people/` follow the same metadata. Each field maps to default values (`PEOPLE_FIELD` in `tools/culture_tags.py`) and each era to a company-history phase, so a sequence can walk from antiquity to the modern day:

| Field | Default culture values | Typical use |
|---|---|---|
| mathematicians | innovation-and-curiosity, trust-and-stability (+ wisdom-and-learning) | trust, rigour and first-principles messaging; analytics and finance slides |
| scientists | innovation-and-curiosity, resilience-and-endurance (+ wisdom-and-learning) | innovation programme, R&D page, learning portal, resilience stories |
| writers | creativity-and-arts, dialogue-and-collaboration (+ wisdom-and-learning) | storytelling, brand voice, culture and events pages, values pages |
| musicians | creativity-and-arts, teamwork-and-community, excellence-and-achievement (+ wisdom-and-learning) | events, team and community pages, recognition, celebration sequences |

| Era | `history_phase` | Use as |
|---|---|---|
| antiquity | `origins-and-foundations` | founders' ideas and first principles |
| medieval | `rebuilding-and-structure` | preserving and rebuilding knowledge |
| renaissance-early-modern | `emergence-and-institutions` | rebirth of learning, new institutions and methods |
| enlightenment-romantic | `peak-and-achievement` | age of reason, invention and creative breakthrough |
| industrial-modern | `expansion-and-reach` | industrial scale, science for everyone |
| twentieth-century | `legacy-and-continuity` | modern era and living legacy |

`login_screen_fit = primary` people portraits: **65** (clear portrait, score 7.5 or more, 1200 px or larger). Top ones:

| Score | Person | Class | Orientation | File |
|---|---|---|---|---|
| 9 | Alexander von Humboldt | portrait-painting | square | [`met_437640_baron_alexander_von_humboldt_1769_185`](assets/people/scientists/alexander_von_humboldt/met_437640_baron_alexander_von_humboldt_1769_1859.jpg) |
| 9 | Antoine Lavoisier | portrait-painting | portrait | [`met_436106_antoine_laurent_lavoisier_1743_1794_a`](assets/people/scientists/antoine_lavoisier/met_436106_antoine_laurent_lavoisier_1743_1794_and_marie_anne.jpg) |
| 9 | Victor Hugo | portrait-bust | portrait | [`met_204668_victor_hugo.jpg`](assets/people/writers/victor_hugo/met_204668_victor_hugo.jpg) |
| 9 | John Herschel | portrait-photograph | portrait | [`met_283097_sir_john_herschel.jpg`](assets/people/scientists/john_herschel/met_283097_sir_john_herschel.jpg) |
| 9 | John Herschel | portrait-photograph | portrait | [`met_282064_sir_john_herschel.jpg`](assets/people/scientists/john_herschel/met_282064_sir_john_herschel.jpg) |
| 9 | William Shakespeare | portrait-print | portrait | [`met_708317_william_shakespeare.jpg`](assets/people/writers/william_shakespeare/met_708317_william_shakespeare.jpg) |
| 9 | John Herschel | portrait-photograph | portrait | [`met_263166_sir_john_herschel.jpg`](assets/people/scientists/john_herschel/met_263166_sir_john_herschel.jpg) |
| 9 | John Herschel | portrait-photograph | portrait | [`met_268827_sir_john_herschel.jpg`](assets/people/scientists/john_herschel/met_268827_sir_john_herschel.jpg) |
| 9 | Oscar Wilde | portrait-photograph | portrait | [`met_285691_oscar_wilde.jpg`](assets/people/writers/oscar_wilde/met_285691_oscar_wilde.jpg) |
| 9 | Walt Whitman | portrait-painting | portrait | [`met_10068_walt_whitman.jpg`](assets/people/writers/walt_whitman/met_10068_walt_whitman.jpg) |
| 9 | Gustav Mahler | portrait-bust | portrait | [`met_490027_gustav_mahler.jpg`](assets/people/musicians/gustav_mahler/met_490027_gustav_mahler.jpg) |
| 9 | Benjamin Franklin | portrait-painting | portrait | [`met_436238_benjamin_franklin_1706_1790.jpg`](assets/people/scientists/benjamin_franklin/met_436238_benjamin_franklin_1706_1790.jpg) |
| 9 | Benjamin Franklin | portrait-bust | portrait | [`met_208578_benjamin_franklin_1706_1790.jpg`](assets/people/scientists/benjamin_franklin/met_208578_benjamin_franklin_1706_1790.jpg) |
| 9 | Archimedes | portrait-painting | portrait | [`commons_Domenico_Fetti_Archimedes_1620.jpg`](assets/people/mathematicians/archimedes/commons_Domenico_Fetti_Archimedes_1620.jpg) |
| 9 | Albert Einstein | portrait-print | square | [`si_npg_065_albert_einstein.jpg`](assets/people/scientists/albert_einstein/si_npg_065_albert_einstein.jpg) |
| 9 | Alexander von Humboldt | portrait-painting | portrait | [`si_npg_083_alexander_von_humboldt.jpg`](assets/people/scientists/alexander_von_humboldt/si_npg_083_alexander_von_humboldt.jpg) |
| 9 | Voltaire | portrait-bust | portrait | [`met_205459_voltaire_fran_ois_marie_arouet_1694_1`](assets/people/writers/voltaire/met_205459_voltaire_fran_ois_marie_arouet_1694_1778.jpg) |
| 9 | Walt Whitman | portrait-photograph | landscape | [`si_hmsg_033_walt_whitman_in_camden_n_j.jpg`](assets/people/writers/walt_whitman/si_hmsg_033_walt_whitman_in_camden_n_j.jpg) |
| 9 | Louis Armstrong | portrait-photograph | landscape | [`si_npg_064_louis_armstrong.jpg`](assets/people/musicians/louis_armstrong/si_npg_064_louis_armstrong.jpg) |
| 9 | Edgar Allan Poe | portrait-print | portrait | [`si_npg_078_edgar_allan_poe.jpg`](assets/people/writers/edgar_allan_poe/si_npg_078_edgar_allan_poe.jpg) |
| 9 | Walt Whitman | portrait-photograph | portrait | [`si_hmsg_037_walt_whitman_in_camden_n_j.jpg`](assets/people/writers/walt_whitman/si_hmsg_037_walt_whitman_in_camden_n_j.jpg) |
| 8 | Benjamin Franklin | portrait-painting | portrait | [`met_436236_benjamin_franklin_1706_1790.jpg`](assets/people/scientists/benjamin_franklin/met_436236_benjamin_franklin_1706_1790.jpg) |
| 8 | Euclid | portrait-painting | portrait | [`commons_Italian_Euclid_Google_Art_Project.jpg`](assets/people/mathematicians/euclid/commons_Italian_Euclid_Google_Art_Project.jpg) |
| 8 | Honoré de Balzac | portrait-bust | portrait | [`met_207515_head_of_balzac.jpg`](assets/people/writers/honor_de_balzac/met_207515_head_of_balzac.jpg) |
| 8 | Gioachino Rossini | portrait-bust | portrait | [`met_817184_gioachino_rossini_1792_1868.jpg`](assets/people/musicians/gioachino_rossini/met_817184_gioachino_rossini_1792_1868.jpg) |
| 8 | Pythagoras | portrait-bust | portrait | [`commons_Pythagoras_in_the_Roman_Forum_Colosseum.`](assets/people/mathematicians/pythagoras/commons_Pythagoras_in_the_Roman_Forum_Colosseum.jpg) |
| 8 | Benjamin Franklin | portrait-print | portrait | [`met_722451_benjamin_franklin.jpg`](assets/people/scientists/benjamin_franklin/met_722451_benjamin_franklin.jpg) |
| 8 | Benjamin Franklin | portrait-print | portrait | [`met_371976_benjamin_franklin.jpg`](assets/people/scientists/benjamin_franklin/met_371976_benjamin_franklin.jpg) |
| 8 | Mary Shelley | portrait-bust | portrait | [`met_830891_mary_shelley_1797_1851.jpg`](assets/people/writers/mary_shelley/met_830891_mary_shelley_1797_1851.jpg) |
| 8 | Gioachino Rossini | portrait-photograph | portrait | [`met_266902_gioacchino_rossini.jpg`](assets/people/musicians/gioachino_rossini/met_266902_gioacchino_rossini.jpg) |

Full list per person: `PEOPLE_GALLERY.md`.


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


**integrity-and-ethics**: The Death of Socrates (10); Carnelian gem with a portrait of Socrates (8); The Death of Socrates (8); Diogenes seated before his barrel (8); Bust of 'Pseudo-Seneca', Rubens red-chalk-and-in (8); Ovid among the Scythians, Delacroix (8)


**dialogue-and-collaboration**: The School of Athens, after Raphael's fresco (9); Antoine and Marie-Anne Lavoisier, David double p (9); Victor Hugo by Rodin, bronze bust (9); Kylix with symposium tondo, Attic red-figure (9); William Shakespeare, Droeshout-type engraving (9); Oscar Wilde, fur-collared portrait by Sarony (9)


**leadership-and-vision**: Marble head of Epikouros (10); The Parthenon (10); Bearded vulture / lammergeier (9); Krater with octopus, Mycenaean (9); Glass alabastron perfume bottle (9); Gold stater of Alexander the Great (9)


**craftsmanship-and-quality**: Bronze statue of Eros sleeping (10); Marble statue of a kouros (10); Marble head of an athlete (9); Bridge-spouted jar, Kamares ware (9); Krater with octopus, Mycenaean (9); Neck-amphora with horseman, Chalcidian (9)


**heritage-and-tradition**: Aristotle with a Bust of Homer (10); Bronze statue of Eros sleeping (10); Marble head of Epikouros (10); Marble statue of a kouros (10); The Death of Socrates (10); The Parthenon (10)


**trust-and-stability**: The Parthenon (10); Rime-frosted pines in Brakelund, Sweden (9); Rain tree trunk over the Mekong at golden hour (9); Lemon tree flower and bud (9); Misty morning trees, Welte, Dülmen (9); Squat lekythos with figure, Attic red-figure (9)


**excellence-and-achievement**: Marble head of an athlete (9); Rain tree trunk over the Mekong at golden hour (9); Teddy-bear sunflower (9); Terracotta statuette of a draped woman (9); Terracotta statuette of a nude woman (9); Beech avenue in autumn light, Börnste (9)


**growth-and-renewal**: Blanket flower bud opening (9); Lemon tree flower and bud (9); Clematis 'Parisienne' flower interior (9); Common poppy interior (9); Pasque flower (9); Teddy-bear sunflower (9)


**resilience-and-endurance**: Dead camel thorn tree, Dead Vlei, Namibia (9); Dead camel thorn tree, Dead Vlei, Namibia (9); Rime-frosted pines in Brakelund, Sweden (9); Bearded vulture / lammergeier (9); Alexander von Humboldt seated before a Andean vo (9); Antoine and Marie-Anne Lavoisier, David double p (9)


**teamwork-and-community**: Lemon tree flower and bud (9); Teddy-bear sunflower (9); Misty morning trees, Welte, Dülmen (9); Psykter with hoplites, Attic (9); Snowy egret (9); Dry beech leaves after drizzle (9)


**transformation-and-change**: High brown fritillary (9); Black-veined white (9); Autumn leaf butterfly (8); Ringlet butterfly (8); Berger's clouded yellow (8); Benjamin Franklin seated, engraving with Latin m (8)


**creativity-and-arts**: Marble statue of a kouros (10); The Death of Socrates (10); The Parthenon (10); Rain tree trunk over the Mekong at golden hour (9); Common poppy interior (9); High brown fritillary (9)


**innovation-and-curiosity**: Aristotle with a Bust of Homer (10); The Death of Socrates (10); Bowl on a high openwork stand, Attic (9); Bronze man and centaur, Greek (9); Bronze horse, Corinthian (9); Terracotta kernos for multiple offerings, Cyclad (9)


**trade-and-value**: Gold stater of Alexander the Great (9); Bowl on a high openwork stand, Attic (9); Calyx-krater, Attic red-figure (9); Red-figure calyx-krater (9); Gold oktadrachm of Ptolemy II Philadelphos (9); Silver tetradrachm of Philip II of Macedon (9)


**freedom-and-ambition**: Misty morning trees, Welte, Dülmen (9); Violet-crowned hummingbird / Eugenes spectabilis (9); Grey heron (9); Whooper swans (9); Honey bee (9); Pear tree in snowy field at dusk, Beilstein (8)


**risk-awareness-and-resilience**: Dead camel thorn tree, Dead Vlei, Namibia (9); Dead camel thorn tree, Dead Vlei, Namibia (9); Snow-covered swamp by Hill Road, Charlton, Massa (8); Twisted larch trunk in fog, Valle d'Aosta (8); Dead Vlei central tree with clouds (8); Three Sisters Swamp, bald cypress and still dark (8)


**sustainability-and-nature**: Common ostrich (9); Striated heron (9); Dead camel thorn tree, Dead Vlei, Namibia (9); Dead camel thorn tree, Dead Vlei, Namibia (9); Rime-frosted pines in Brakelund, Sweden (9); Bearded vulture / lammergeier (9)

