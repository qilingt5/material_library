# Story worlds for infinite-flow narratives

Every asset has a `story_world` (the instance it belongs to) and a `story_role`, in `assets/catalog.csv`, `assets/catalog.json` and `assets/story_tags.jsonl`. The corporate-culture fields are unchanged.

| Role | Meaning |
|---|---|
| character | a person or figure who can appear and speak: portraits, busts, figures |
| creature | a living animal: companion, guide or threat |
| backdrop | a scene or place to set the action in |
| prop | an object, document, artifact, plant detail or item to find or use |
| hazard | dangerous terrain or weather: swamp, desert, cliff, storm |

The tags are assigned by rules (`tools/story_tags.py`) from each image's domain, form, tags and shape, and were only spot-checked. Change them freely.

## Coverage

| World | character | creature | backdrop | prop | hazard | Total |
|---|---|---|---|---|---|---|
| Greek academy (`greek-academy`) | 84 | 0 | 74 | 485 | 0 | 643 |
| Courtroom (`courtroom`) | 27 | 0 | 50 | 31 | 0 | 108 |
| Battlefield (`battlefield`) | 11 | 0 | 110 | 24 | 0 | 145 |
| Mathematics maze (`mathematics-maze`) | 27 | 0 | 20 | 112 | 0 | 159 |
| Laboratory (`laboratory`) | 91 | 0 | 48 | 47 | 0 | 186 |
| Library (`library`) | 123 | 0 | 40 | 80 | 0 | 243 |
| Concert hall (`concert-hall`) | 46 | 0 | 15 | 7 | 0 | 68 |
| Trading floor (`trading-floor`) | 55 | 0 | 29 | 230 | 0 | 314 |
| Street scene (`street-scene`) | 13 | 0 | 97 | 75 | 0 | 185 |
| China through the ages (`china-through-the-ages`) | 4 | 0 | 72 | 77 | 0 | 153 |
| Old China (`old-china`) | 5 | 2 | 53 | 87 | 0 | 147 |
| Winter festival (`winter-festival`) | 9 | 0 | 31 | 41 | 0 | 81 |
| Painted world (`painted-world`) | 68 | 0 | 325 | 78 | 25 | 496 |
| Modern world (`modern-world`) | 5 | 0 | 149 | 46 | 0 | 200 |
| Wilderness (`wilderness`) | 0 | 159 | 125 | 162 | 17 | 463 |

## Greek academy

Ancient Greek objects and sites, the Greek myths set, later works about its thinkers, and portraits of Greek figures.


**character** (top 6 of 84)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_248475_Marble_head_of_Epikouros.jpg`](assets/greek/08_roman_greece/sculpture/met_248475_Marble_head_of_Epikouros.jpg) | Marble head of Epikouros (2nd c. CE, Roman copy of Hellenistic original, Pentelic) | 10 |  |
| [`cma_Orpheus_Albert_Ernest_Carrier_Belleu`](assets/myths/orpheus/cma_Orpheus_Albert_Ernest_Carrier_Belleuse.jpg) | Orpheus (Albert-Ernest Carrier-Belleuse), Albert-Ernest Carrier-Belleuse, early 1860s | 10 |  |
| [`commons_Titian_Sisyphus.jpg`](assets/sisyphus/paintings/commons_Titian_Sisyphus.jpg) | Sisyphus, Titian, 1548-49 | 9.5 |  |
| [`met_248579_Marble_head_of_an_athlete.jpg`](assets/greek/08_roman_greece/sculpture/met_248579_Marble_head_of_an_athlete.jpg) | Marble head of an athlete (ca. 138–192 CE, Roman) | 9 |  |
| [`met_258079_Marble_head_of_a_woman_wearin`](assets/greek/06_classical/sculpture/met_258079_Marble_head_of_a_woman_wearing_diadem_and_veil.jpg) | Marble head of a woman wearing diadem and veil (425–400 BCE) | 9 |  |
| [`met_252887_Marble_head_of_a_philosopher.`](assets/greek/06_classical/portraits_thinkers/met_252887_Marble_head_of_a_philosopher.jpg) | Marble head of a philosopher (Roman copy, 1st–2nd c. CE) | 9 |  |

**backdrop** (top 6 of 74)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_437394_Aristotle_with_a_Bust_of_Home`](assets/greek/09_reception/paintings/met_437394_Aristotle_with_a_Bust_of_Homer.jpg) | Aristotle with a Bust of Homer (Rembrandt, 1653) | 10 |  |
| [`met_Telemachus_and_the_Nymphs_of_Calypso`](assets/myths/odysseus/met_Telemachus_and_the_Nymphs_of_Calypso.jpg) | Telemachus and the Nymphs of Calypso, Angelica Kauffmann, 1782 | 10 |  |
| [`met_436105_The_Death_of_Socrates.jpg`](assets/greek/09_reception/paintings/met_436105_The_Death_of_Socrates.jpg) | The Death of Socrates (Jacques-Louis David, 1787) | 10 |  |
| [`met_River_Landscape_with_Daedalus_and_Ic`](assets/myths/icarus/met_River_Landscape_with_Daedalus_and_Icarus.jpg) | River Landscape with Daedalus and Icarus, Attributed to Simon Novellanus, ca. 1595 | 10 |  |
| [`cma_Oedipus_at_Colonus.jpg`](assets/myths/oedipus/cma_Oedipus_at_Colonus.jpg) | Oedipus at Colonus, Fulchran Jean Harriet, 1798 | 10 |  |
| [`cma_Orpheus_Odilon_Redon.jpg`](assets/myths/orpheus/cma_Orpheus_Odilon_Redon.jpg) | Orpheus (Odilon Redon), Odilon Redon, c. 1903–10 | 10 |  |

**prop** (top 6 of 485)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_Orpheus_returning_from_Hades_without`](assets/myths/orpheus/met_Orpheus_returning_from_Hades_without_Eurydice.jpg) | Orpheus, returning from Hades without Eurydice, Marie Alexandre Lucien Coudray, 1893–99, struck in the 20th century | 10 |  |
| [`met_Papyrus_fragment_with_lines_from_Hom`](assets/myths/odysseus/met_Papyrus_fragment_with_lines_from_Homer_s_Odyssey.jpg) | Papyrus fragment with lines from Homer's Odyssey, Unidentified scribe, Ptolemaic Egypt, ca. 285–250 BCE | 10 |  |
| [`met_Orpheus_charming_the_animals_embroid`](assets/myths/orpheus/met_Orpheus_charming_the_animals_embroidery.jpg) | Orpheus charming the animals (embroidery), Unidentified maker, early 17th century | 10 |  |
| [`met_254502_Bronze_statue_of_Eros_sleepin`](assets/greek/07_hellenistic/bronze/met_254502_Bronze_statue_of_Eros_sleeping.jpg) | Bronze statue of Eros sleeping (3rd–2nd c. BCE) | 10 |  |
| [`met_White_ground_lekythos_Charon_and_the`](assets/myths/charon/met_White_ground_lekythos_Charon_and_the_dead.jpg) | White-ground lekythos: Charon and the dead, Attributed to the Painter of Munich 2335, ca. 430 BCE | 10 |  |
| [`met_Tantalus.jpg`](assets/myths/tantalus/met_Tantalus.jpg) | Tantalus, Giulio Sanuto, ca. 1557–70 | 10 |  |

## Courtroom

Justice figures, law-givers, courts, founding documents.


**character** (top 6 of 27)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_391087_Justice.jpg`](assets/legal/allegory-of-justice/met_391087_Justice.jpg) | Durer, Justice (c. 1499) | 8.5 |  |
| [`met_386161_Justice_from_The_Virtues_Les_`](assets/legal/allegory-of-justice/met_386161_Justice_from_The_Virtues_Les_Vertus.jpg) | Justice, from Les Vertus (1636) | 8 |  |
| [`met_394421_Chief_Justice_John_Marshall.j`](assets/legal/courts-and-judges/met_394421_Chief_Justice_John_Marshall.jpg) | Chief Justice John Marshall (1833 engraving) | 8 |  |
| [`met_837725_Allegory_on_Justice_and_the_P`](assets/legal/allegory-of-justice/met_837725_Allegory_on_Justice_and_the_Pitfalls_of_.jpg) | Allegory on Justice and the Pitfalls of Corruption | 7.5 |  |
| [`met_625296_Le_Gens_de_Justice_Plate_21_V`](assets/legal/courts-and-judges/met_625296_Le_Gens_de_Justice_Plate_21_Voila_le_min.jpg) | Daumier, Les Gens de Justice, Plate 21 | 7.5 |  |
| [`met_423841_Justice_from_the_Cardinal_Vir`](assets/legal/allegory-of-justice/met_423841_Justice_from_the_Cardinal_Virtues.jpg) | Justice, from the Cardinal Virtues | 7.5 |  |

**backdrop** (top 6 of 50)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_410925_Justice_Justicia_from_The_Vir`](assets/legal/allegory-of-justice/met_410925_Justice_Justicia_from_The_Virtues.jpg) | Justice (Justicia) from The Virtues (Bruegel) | 8.5 |  |
| [`met_469878_Roundel_with_Justice.jpg`](assets/legal/allegory-of-justice/met_469878_Roundel_with_Justice.jpg) | Roundel with Justice (c. 1510) | 8.5 |  |
| [`si_saam_ld1_1643381040022_1643381044109_`](assets/legal/allegory-of-justice/si_saam_ld1_1643381040022_1643381044109_1_Sketch_for_Mosaic_Wisconsin_State_Capita.jpg) | Sketch for Mosaic, Wisconsin State Capitol: Justice | 8.5 |  |
| [`met_411246_Fortitude_and_Justice.jpg`](assets/legal/allegory-of-justice/met_411246_Fortitude_and_Justice.jpg) | Fortitude and Justice (Roundel) | 8 |  |
| [`met_337768_Earth_Receiving_the_Code_of_R`](assets/legal/allegory-of-justice/met_337768_Earth_Receiving_the_Code_of_Roman_Law_fr.jpg) | Earth Receiving the Code of Roman Law from Emperors Hadrian and Justinian | 8 |  |
| [`met_399858_Allegory_of_Justice_Sanctity_`](assets/legal/allegory-of-justice/met_399858_Allegory_of_Justice_Sanctity_of_the_Law_.jpg) | Allegory of Justice (Sanctity of the Law): Court Scene | 8 |  |

**prop** (top 6 of 31)

| File | Subject | Score | Note |
|---|---|---|---|
| [`gutenberg_Orestes_and_the_Furies.jpg`](assets/myths/orestes/gutenberg_Orestes_and_the_Furies.jpg) | Orestes and the Furies, After designs by John Flaxman and others, book illustration, late 19th century | 10 |  |
| [`gutenberg_The_Furies_Departing.jpg`](assets/myths/orestes/gutenberg_The_Furies_Departing.jpg) | The Furies Departing, After designs by John Flaxman and others, book illustration, late 19th century | 10 |  |
| [`cma_The_Meeting_of_Orestes_and_Hermione.`](assets/myths/orestes/cma_The_Meeting_of_Orestes_and_Hermione.jpg) | The Meeting of Orestes and Hermione, Anne-Louis Girodet de Roucy-Trioson, c. 1800 | 9 |  |
| [`met_Iphigenia_recognises_Orestes.jpg`](assets/myths/orestes/met_Iphigenia_recognises_Orestes.jpg) | Iphigenia recognises Orestes, Giovanni David, 1776 | 9 |  |
| [`met_436913_Moses.jpg`](assets/legal/law-givers-and-codes/met_436913_Moses.jpg) | Moses (c.1408-10, gold-ground panel) | 8.5 |  |
| [`met_197057_Justice.jpg`](assets/legal/allegory-of-justice/met_197057_Justice.jpg) | Justice (bronze statuette) | 8 |  |

## Battlefield

Battle prints, war photographs, camps, medals and posters.


**character** (top 6 of 11)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_857550_Civil_War_Zouave_Soldier_in_C`](assets/conflict/american-civil-war/met_857550_Civil_War_Zouave_Soldier_in_Charging_Pos.jpg) | Civil War Zouave Soldier in Charging Pose | 8 |  |
| [`met_301943_Union_Cavalry_Officer_Display`](assets/conflict/american-civil-war/met_301943_Union_Cavalry_Officer_Displaying_Sword_H.jpg) | Union Cavalry Officer Displaying Sword (tintype) | 7.5 |  |
| [`si_nmah_ld1_1643398912743_1643398965563_`](assets/conflict/world-war-i/si_nmah_ld1_1643398912743_1643398965563_0_German_Prisoner_Type.jpg) | German Prisoner Type | 7.5 |  |
| [`met_299308_Civil_War_Union_Soldier_with_`](assets/conflict/american-civil-war/met_299308_Civil_War_Union_Soldier_with_Rifle_and_C.jpg) | Union Soldier with Rifle and Canteen (tintype) | 7 |  |
| [`met_301937_Union_Soldiers_Sitting_on_Ben`](assets/conflict/american-civil-war/met_301937_Union_Soldiers_Sitting_on_Bench_Playing_.jpg) | Union Soldiers Sitting on Bench, Playing Cards (tintype) | 6.5 |  |
| [`met_831006_Union_Civil_War_General_Stand`](assets/conflict/american-civil-war/met_831006_Union_Civil_War_General_Standing_in_Stud.jpg) | Union Civil War General (tintype) | 6 |  |

**backdrop** (top 6 of 110)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_336829_Battle_Before_Troy.jpg`](assets/conflict/ancient-and-mythic-battles/met_336829_Battle_Before_Troy.jpg) | Battle Before Troy (engraving) | 9 |  |
| [`met_37948_The_Monkey_Leader_Angada_Steal`](assets/conflict/ancient-and-mythic-battles/met_37948_The_Monkey_Leader_Angada_Steals_Ravana_s.jpg) | Siege of Lanka: Angada Steals Ravana's Crown | 8.5 |  |
| [`met_362044_Battle_of_Lapiths_and_Centaur`](assets/conflict/ancient-and-mythic-battles/met_362044_Battle_of_Lapiths_and_Centaurs.jpg) | Battle of Lapiths and Centaurs (1623 engraving) | 8.5 |  |
| [`met_259609_Military_Telegraphic_Corps_Ar`](assets/conflict/american-civil-war/met_259609_Military_Telegraphic_Corps_Army_of_the_P.jpg) | Military Telegraphic Corps, Army of the Potomac | 8 |  |
| [`met_37947_Rama_Releases_the_Demon_Spies_`](assets/conflict/ancient-and-mythic-battles/met_37947_Rama_Releases_the_Demon_Spies_Shuka_and_.jpg) | Siege of Lanka: Rama Releases the Demon Spies | 8 |  |
| [`met_436890_Battle_Scene.jpg`](assets/conflict/early-modern-warfare/met_436890_Battle_Scene.jpg) | Battle Scene (1671) | 8 |  |

**prop** (top 6 of 24)

| File | Subject | Score | Note |
|---|---|---|---|
| [`cma_Plaque_Depicting_the_Trojan_Horse_fr`](assets/myths/trojan-horse/cma_Plaque_Depicting_the_Trojan_Horse_from_the_Aeneid.jpg) | Plaque Depicting the Trojan Horse from the Aeneid, Master of the Aeneid Series, c. 1530–40 | 10 |  |
| [`met_Dish_depicting_the_Trojan_Horse.jpg`](assets/myths/trojan-horse/met_Dish_depicting_the_Trojan_Horse.jpg) | Dish depicting the Trojan Horse, Unidentified maker, Italian, mid-16th century | 10 |  |
| [`met_Laocoon_and_the_Trojan_Horse.jpg`](assets/myths/trojan-horse/met_Laocoon_and_the_Trojan_Horse.jpg) | Laocoon and the Trojan Horse, Simon Francis Ravenet, the elder, ca. 1753–56 | 9 |  |
| [`met_The_Trojans_pulling_the_wooden_horse`](assets/myths/trojan-horse/met_The_Trojans_pulling_the_wooden_horse_into_the_city.jpg) | The Trojans pulling the wooden horse into the city, Giulio Bonasone, 1545 | 9 |  |
| [`met_The_Fall_of_Troy_Aeneid_Book_II.jpg`](assets/myths/trojan-horse/met_The_Fall_of_Troy_Aeneid_Book_II.jpg) | The Fall of Troy (Aeneid, Book II), Master of the Aeneid, ca. 1530–35 | 9 |  |
| [`met_Marble_relief_fragment_with_scenes_f`](assets/myths/trojan-horse/met_Marble_relief_fragment_with_scenes_from_the_Trojan_War.jpg) | Marble relief fragment with scenes from the Trojan War, Unidentified maker, Roman, 1st half of 1st century CE | 8 |  |

## Mathematics maze

Instruments, calculating machines, geometric models and mathematicians.


**character** (top 6 of 27)

| File | Subject | Score | Note |
|---|---|---|---|
| [`wellcome_V0001798ER_leonhard_euler.jpg`](assets/people/mathematicians/leonhard_euler/wellcome_V0001798ER_leonhard_euler.jpg) | Leonhard Euler, profile (stipple engraving) | 8.5 |  |
| [`met_360639_Gulielmus_Oughtred_Anglus_fro`](assets/mathematics/history-of-mathematics/met_360639_Gulielmus_Oughtred_Anglus_frontispiece_f.jpg) | William Oughtred, frontispiece (portrait) | 8 |  |
| [`wellcome_V0003477_gottfried_leibniz.jpg`](assets/people/mathematicians/gottfried_leibniz/wellcome_V0003477_gottfried_leibniz.jpg) | Gottfried Wilhelm Leibniz (line engraving) | 8 |  |
| [`wellcome_V0000259_charles_babbage.jpg`](assets/people/mathematicians/charles_babbage/wellcome_V0000259_charles_babbage.jpg) | Charles Babbage, late portrait (wood engraving, 1871) | 8 |  |
| [`wellcome_L0016620_joseph_louis_lagrange.`](assets/people/mathematicians/joseph_louis_lagrange/wellcome_L0016620_joseph_louis_lagrange.jpg) | Joseph-Louis Lagrange (Belliard lithograph, 1830) | 8 |  |
| [`si_chndm_009_portrait_of_blaise_pascal_1`](assets/people/mathematicians/blaise_pascal/si_chndm_009_portrait_of_blaise_pascal_1623_1662.jpg) | Blaise Pascal, oval engraving with caption | 8 |  |

**backdrop** (top 6 of 20)

| File | Subject | Score | Note |
|---|---|---|---|
| [`loc_mo0413_Missouri_Botanical_Garden_Cli`](assets/geometry/geodesic-architecture/loc_mo0413_Missouri_Botanical_Garden_Climatron_2345_Tow.jpg) | Missouri Botanical Garden, Climatron, 2345 Tower Grove Avenue, Saint Louis, St. Louis (Independent City), MO | 8.5 |  |
| [`met_353700_Opera_Mathematica_ou_Oeuvres_`](assets/mathematics/history-of-mathematics/met_353700_Opera_Mathematica_ou_Oeuvres_Mathematiqu.jpg) | Opera Mathematica (Perspective plate) | 8 |  |
| [`met_377877_Galileo_and_personifications_`](assets/mathematics/history-of-mathematics/met_377877_Galileo_and_personifications_of_Astronom.jpg) | Galileo and Personifications of Astronomy, Perspective and Geometry | 8 |  |
| [`loc_2018648091_Expo_67_Montreal_Quebec_C`](assets/geometry/geodesic-architecture/loc_2018648091_Expo_67_Montreal_Quebec_Canada.jpg) | Expo '67, Montreal, Quebec, Canada | 8 |  |
| [`loc_2021643394_Ontario_Place_and_Cinesph`](assets/geometry/geodesic-architecture/loc_2021643394_Ontario_Place_and_Cinesphere_Toronto_Canada.jpg) | Ontario Place and Cinesphere, Toronto, Canada]. [Exterior]. [Night view | 8 |  |
| [`met_359981_Garden_of_Mathematical_Scienc`](assets/mathematics/history-of-mathematics/met_359981_Garden_of_Mathematical_Sciences.jpg) | Garden of Mathematical Sciences (17th century) | 7.5 |  |

**prop** (top 6 of 112)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_339008_Perspectiva_Corporum_Regulari`](assets/geometry/historic-prints/met_339008_Perspectiva_Corporum_Regularium.jpg) | Perspectiva Corporum Regularium | 9.5 |  |
| [`si_98853934_1643398889741_1_Geometric_Mo`](assets/geometry/polyhedron-models/si_98853934_1643398889741_1_Geometric_Model_by_A_Harry_Wheeler_Union_of.jpg) | Geometric Model by A. Harry Wheeler, Union of Three Cubes | 9 |  |
| [`si_98853934_1643398889969_0_Geometric_Mo`](assets/geometry/polyhedron-models/si_98853934_1643398889969_0_Geometric_Model_by_A_Harry_Wheeler_Moebius_P.jpg) | Geometric Model by A. Harry Wheeler, Moebius Polyhedron (Polyhedron of Musical Chords) | 9 |  |
| [`si_98853934_1643398889974_0_Geometric_Mo`](assets/geometry/polyhedron-models/si_98853934_1643398889974_0_Geometric_Model_by_A_Harry_Wheeler_One_Sided.jpg) | Geometric Model by A. Harry Wheeler, One-Sided Polyhedron | 9 |  |
| [`si_98853934_1643398890313_0_Geometric_Mo`](assets/geometry/polyhedron-models/si_98853934_1643398890313_0_Geometric_Model_by_A_Harry_Wheeler_Five_Inte.jpg) | Geometric Model by A. Harry Wheeler, Five Intersecting Regular Octahedra Inscriptible in a Regular Dodecahedron | 9 |  |
| [`si_98853934_1643398889449_0_Model_of_a_R`](assets/geometry/surface-models/si_98853934_1643398889449_0_Model_of_a_Riemann_Surface_by_Richard_P_Bake.jpg) | Model of a Riemann Surface by Richard P. Baker, Baker #405w | 9 |  |

## Laboratory

Scientists and their apparatus.


**character** (top 6 of 91)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_437640_baron_alexander_von_humboldt_`](assets/people/scientists/alexander_von_humboldt/met_437640_baron_alexander_von_humboldt_1769_1859.jpg) | Alexander von Humboldt seated before a Andean volcano | 9 |  |
| [`met_436106_antoine_laurent_lavoisier_174`](assets/people/scientists/antoine_lavoisier/met_436106_antoine_laurent_lavoisier_1743_1794_and_marie_anne.jpg) | Antoine and Marie-Anne Lavoisier, David double portrait | 9 |  |
| [`met_283097_sir_john_herschel.jpg`](assets/people/scientists/john_herschel/met_283097_sir_john_herschel.jpg) | Sir John Herschel, three-quarter study | 9 |  |
| [`met_The_face_of_an_old_man_photographed_`](assets/perspectives/minds-and-measurement/met_The_face_of_an_old_man_photographed_in_repose_figure_3.jpg) | The face of an old man photographed in repose (figure 3), Guillaume-Benjamin-Amand Duchenne de Boulogne, 1854-56, printed 1862 | 9 |  |
| [`met_282064_sir_john_herschel.jpg`](assets/people/scientists/john_herschel/met_282064_sir_john_herschel.jpg) | Sir John Herschel, warm-toned albumen print | 9 |  |
| [`met_Mental_concentration_figure_15.jpg`](assets/perspectives/minds-and-measurement/met_Mental_concentration_figure_15.jpg) | Mental concentration (figure 15), Guillaume-Benjamin-Amand Duchenne de Boulogne, 1854-56, printed 1862 | 9 |  |

**backdrop** (top 6 of 48)

| File | Subject | Score | Note |
|---|---|---|---|
| [`loc_2019636785_Dept_of_Agriculture_Compu`](assets/ai/computer-rooms/loc_2019636785_Dept_of_Agriculture_Computer_Room.jpg) | Dept. of Agriculture Computer Room | 8.5 |  |
| [`loc_2023631866_Computer_room_at_the_U_S_`](assets/ai/computer-rooms/loc_2023631866_Computer_room_at_the_U_S_News_World_Report_M.jpg) | Computer room at the U.S. News & World Report Magazine offices | 8.5 |  |
| [`si_saam_Woman_lifting_and_carrying_a_chi`](assets/perspectives/minds-and-measurement/si_saam_Woman_lifting_and_carrying_a_child_from_Animal_Locomotion.jpg) | Woman lifting and carrying a child, from Animal Locomotion, Eadweard Muybridge, ca. 1887 | 8 |  |
| [`si_saam_Woman_descending_a_stairway_and_`](assets/perspectives/minds-and-measurement/si_saam_Woman_descending_a_stairway_and_turning_from_Animal_Locomoti.jpg) | Woman descending a stairway and turning, from Animal Locomotion, Eadweard Muybridge, ca. 1887 | 8 |  |
| [`wellcome_p2qsq2eq_alchemist_s_laboratory`](assets/scenes/laboratory/wellcome_p2qsq2eq_alchemist_s_laboratory_oil_painting.jpg) | Alchemist's laboratory (oil painting) | 8 |  |
| [`wellcome_y3gxpwfd_design_for_a_general_c`](assets/scenes/laboratory/wellcome_y3gxpwfd_design_for_a_general_chemical_laboratory_1822.jpg) | Design for a general chemical laboratory, 1822 | 8 |  |

**prop** (top 6 of 47)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_A_Hypocrite_and_a_Slanderer.jpg`](assets/perspectives/minds-and-measurement/met_A_Hypocrite_and_a_Slanderer.jpg) | A Hypocrite and a Slanderer, Franz Xaver Messerschmidt, ca. 1770-83 | 10 |  |
| [`met_Attention_Le_Brun_Travested_or_Caric`](assets/perspectives/minds-and-measurement/met_Attention_Le_Brun_Travested_or_Caricatures_of_the_Passions.jpg) | Attention (Le Brun Travested, or Caricatures of the Passions), Thomas Rowlandson, 1800 | 10 |  |
| [`met_Melencolia_I.jpg`](assets/perspectives/minds-and-measurement/met_Melencolia_I.jpg) | Melencolia I, Albrecht Dürer, 1514 | 10 |  |
| [`met_The_Sleep_of_Reason_Produces_Monster`](assets/perspectives/minds-and-measurement/met_The_Sleep_of_Reason_Produces_Monsters_Los_Caprichos_plate_43.jpg) | The Sleep of Reason Produces Monsters (Los Caprichos, plate 43), Francisco de Goya, 1799 | 10 |  |
| [`met_Anger_La_Col_re_from_Characters_of_t`](assets/perspectives/minds-and-measurement/met_Anger_La_Col_re_from_Characters_of_the_Passions.jpg) | Anger (La Colère), from Characters of the Passions, Sébastien Le Clerc the Younger, after Charles Le Brun, 1695-1720 | 10 |  |
| [`loc_The_psychograph_a_phrenology_machine`](assets/perspectives/minds-and-measurement/loc_The_psychograph_a_phrenology_machine_at_an_industrial_exhibi.jpg) | The psychograph, a phrenology machine, at an industrial exhibition, Harris & Ewing, 1931 | 10 |  |

## Library

Writers and poets, and the perspectives set: early workshops, offices, safety posters, thinkers and reformers.


**character** (top 6 of 123)

| File | Subject | Score | Note |
|---|---|---|---|
| [`si_npg_Henry_Ford_before_his_factory.jpg`](assets/perspectives/thinkers-and-reformers/si_npg_Henry_Ford_before_his_factory.jpg) | Henry Ford before his factory, Samuel Johnson Woolf, 1935 | 10 |  |
| [`si_npg_Frances_Perkins_Secretary_of_Labo`](assets/perspectives/thinkers-and-reformers/si_npg_Frances_Perkins_Secretary_of_Labor.jpg) | Frances Perkins, Secretary of Labor, Samuel Johnson Woolf, 1933 | 10 |  |
| [`si_npg_Charlotte_Perkins_Gilman_author_o`](assets/perspectives/thinkers-and-reformers/si_npg_Charlotte_Perkins_Gilman_author_of_Women_and_Economics.jpg) | Charlotte Perkins Gilman, author of Women and Economics, Ellen Day Hale, before 1880 | 10 |  |
| [`si_npg_John_Dewey_philosopher_and_psycho`](assets/perspectives/thinkers-and-reformers/si_npg_John_Dewey_philosopher_and_psychologist.jpg) | John Dewey, philosopher and psychologist, Samuel Johnson Woolf, 1932 | 10 |  |
| [`si_npg_William_James_psychologist_and_ph`](assets/perspectives/thinkers-and-reformers/si_npg_William_James_psychologist_and_philosopher.jpg) | William James, psychologist and philosopher, Pach Brothers Studio, ca. 1880 | 10 |  |
| [`loc_Karl_Marx.jpg`](assets/perspectives/thinkers-and-reformers/loc_Karl_Marx.jpg) | Karl Marx, Unidentified engraver, 19th century | 10 |  |

**backdrop** (top 6 of 40)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_The_Factory_Village.jpg`](assets/perspectives/factories-and-offices/met_The_Factory_Village.jpg) | The Factory Village, Julian Alden Weir, 1897 | 10 |  |
| [`met_Factory_interior.jpg`](assets/perspectives/factories-and-offices/met_Factory_interior.jpg) | Factory interior, Louis Lafon, ca. 1880 | 10 |  |
| [`loc_Assembly_line_at_the_Ford_Motor_Comp`](assets/perspectives/factories-and-offices/loc_Assembly_line_at_the_Ford_Motor_Company_s_Highland_Park_plan.jpg) | Assembly line at the Ford Motor Company's Highland Park plant, Unidentified photographer, ca. 1913 | 10 |  |
| [`loc_A_little_spinner_in_the_Mollahan_Mil`](assets/perspectives/factories-and-offices/loc_A_little_spinner_in_the_Mollahan_Mills_Newberry_South_Caroli.jpg) | A little spinner in the Mollahan Mills, Newberry, South Carolina, Lewis Hine, 1908 | 10 |  |
| [`met_French_Machinery_Paris_Universal_Exh`](assets/perspectives/factories-and-offices/met_French_Machinery_Paris_Universal_Exhibition.jpg) | French Machinery, Paris Universal Exhibition, Charles Thurston Thompson, 1855 | 9 |  |
| [`met_Man_with_a_Magnifying_Glass.jpg`](assets/detective/tools-and-objects/met_Man_with_a_Magnifying_Glass.jpg) | Man with a Magnifying Glass, Rembrandt, early 1660s | 9 |  |

**prop** (top 6 of 80)

| File | Subject | Score | Note |
|---|---|---|---|
| [`si_nmaahc_Time_clock_from_the_R_H_Boyd_P`](assets/perspectives/factories-and-offices/si_nmaahc_Time_clock_from_the_R_H_Boyd_Publishing_Corporation.jpg) | Time clock from the R. H. Boyd Publishing Corporation, International Time Recording Company, ca. 1912 | 10 |  |
| [`met_The_Fellow_Prentices_at_their_Looms_`](assets/perspectives/work-before-the-factory/met_The_Fellow_Prentices_at_their_Looms_Industry_and_Idleness_pl.jpg) | The Fellow 'Prentices at their Looms (Industry and Idleness, plate 1), William Hogarth, 1747 | 10 |  |
| [`met_Bronze_statuette_of_an_artisan_with_`](assets/perspectives/work-before-the-factory/met_Bronze_statuette_of_an_artisan_with_silver_eyes.jpg) | Bronze statuette of an artisan with silver eyes, Unidentified maker, Greek, ca. mid-1st century BCE | 10 |  |
| [`met_Adam_Smith_political_economist_medal`](assets/perspectives/thinkers-and-reformers/met_Adam_Smith_political_economist_medal.jpg) | Adam Smith, political economist: medal, François-Joseph-Hubert Ponscarme, 1876 | 10 |  |
| [`loc_Safety_comes_first.jpg`](assets/perspectives/safety-and-work-posters/loc_Safety_comes_first.jpg) | Safety comes first, Allan Nase, 1936-37 | 10 |  |
| [`loc_Addie_Card_12_years_spinner_in_a_Ver`](assets/perspectives/factories-and-offices/loc_Addie_Card_12_years_spinner_in_a_Vermont_cotton_mill.jpg) | Addie Card, 12 years, spinner in a Vermont cotton mill, Lewis Hine, 1910 | 10 |  |

## Concert hall

Composers and musicians.


**character** (top 6 of 46)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_490027_gustav_mahler.jpg`](assets/people/musicians/gustav_mahler/met_490027_gustav_mahler.jpg) | Gustav Mahler by Rodin, bronze head | 9 |  |
| [`si_npg_064_louis_armstrong.jpg`](assets/people/musicians/louis_armstrong/si_npg_064_louis_armstrong.jpg) | Louis Armstrong playing the trumpet, 1947 colour photograph | 9 |  |
| [`loc_00652636_louis_armstrong_head_and_sh`](assets/people/musicians/louis_armstrong/loc_00652636_louis_armstrong_head_and_shoulders_portrait_facing.jpg) | Louis Armstrong, front-facing 1953 portrait | 9 |  |
| [`loc_2016872659_johannes_brahms.jpg`](assets/people/musicians/johannes_brahms/loc_2016872659_johannes_brahms.jpg) | Johannes Brahms, bearded close portrait | 9 |  |
| [`loc_97518323_louis_armstrong_head_and_sh`](assets/people/musicians/louis_armstrong/loc_97518323_louis_armstrong_head_and_shoulders_portrait_facing.jpg) | Louis Armstrong playing the trumpet, 1953 | 9 |  |
| [`loc_2004671945_johann_sebastian_bach_168`](assets/people/musicians/johann_sebastian_bach/loc_2004671945_johann_sebastian_bach_1685_1750.jpg) | Johann Sebastian Bach, Haussmann-type portrait with score | 9 |  |

**backdrop** (top 6 of 15)

| File | Subject | Score | Note |
|---|---|---|---|
| [`loc_2016819260_detroit_opera_house_audit`](assets/scenes/concert-hall/loc_2016819260_detroit_opera_house_auditorium.jpg) | Detroit Opera House auditorium | 8 |  |
| [`loc_2002708424_vienna_opera_house_grand_`](assets/scenes/concert-hall/loc_2002708424_vienna_opera_house_grand_staircase.jpg) | Vienna Opera House grand staircase | 8 |  |
| [`loc_2018700188_landmark_theatre_stage_cu`](assets/scenes/concert-hall/loc_2018700188_landmark_theatre_stage_curtain_syracuse.jpg) | Landmark Theatre stage curtain, Syracuse | 8 |  |
| [`loc_2021756619_capitol_theatre_stage_wit`](assets/scenes/concert-hall/loc_2021756619_capitol_theatre_stage_with_magenta_curtains.jpg) | Capitol Theatre stage with magenta curtains | 8 |  |
| [`loc_2023696972_eureka_opera_house_stage_`](assets/scenes/concert-hall/loc_2023696972_eureka_opera_house_stage_nevada.jpg) | Eureka Opera House stage, Nevada | 8 |  |
| [`cma_167563_a_salon_concert_laura_deveria`](assets/scenes/concert-hall/cma_167563_a_salon_concert_laura_deveria_singing.jpg) | A salon concert: Laura Deveria singing | 7.5 |  |

**prop** (top 6 of 7)

| File | Subject | Score | Note |
|---|---|---|---|
| [`loc_Sherlock_Holmes_farewell_appearances`](assets/detective/holmes-and-doyle/loc_Sherlock_Holmes_farewell_appearances_of_William_Gillette_192.jpg) | Sherlock Holmes: farewell appearances of William Gillette, 1929-1932, Frederic Dorr Steele, 1929 | 10 |  |
| [`loc_William_Gillette_in_Sherlock_Holmes_`](assets/detective/holmes-and-doyle/loc_William_Gillette_in_Sherlock_Holmes_the_lamp_and_the_armed_c.jpg) | William Gillette in Sherlock Holmes: the lamp and the armed chair, Metropolitan Printing Co., New York, 1900 | 10 |  |
| [`loc_William_Gillette_in_Sherlock_Holmes_`](assets/detective/holmes-and-doyle/loc_William_Gillette_in_Sherlock_Holmes_Holmes_in_cape_and_boots.jpg) | William Gillette in Sherlock Holmes: Holmes in cape and boots, Metropolitan Printing Co., New York, 1900 | 9.5 |  |
| [`loc_William_Gillette_in_Sherlock_Holmes_`](assets/detective/holmes-and-doyle/loc_William_Gillette_in_Sherlock_Holmes_three_in_evening_dress.jpg) | William Gillette in Sherlock Holmes: three in evening dress, Metropolitan Printing Co., New York, 1900 | 9 |  |
| [`loc_William_Gillette_in_Sherlock_Holmes_`](assets/detective/holmes-and-doyle/loc_William_Gillette_in_Sherlock_Holmes_the_embrace.jpg) | William Gillette in Sherlock Holmes: the embrace, Strobridge & Co. Lith., Cincinnati and New York, 1900 | 9 |  |
| [`met_188458_gioachino_rossini_1792_1868_i`](assets/people/musicians/gioachino_rossini/met_188458_gioachino_rossini_1792_1868_italian_composer.jpg) | Gioachino Rossini, silver-grey profile medal | 7 |  |

## Trading floor

Money, banks, exchanges, insurance and the people who ran them.


**character** (top 6 of 55)

| File | Subject | Score | Note |
|---|---|---|---|
| [`si_npg_99787339_1_Alexander_Hamilton.jpg`](assets/finance/treasury-secretaries/si_npg_99787339_1_Alexander_Hamilton.jpg) | Alexander Hamilton | 9 |  |
| [`si_npg_99759125_1_Nelson_Wilmarth_Aldric`](assets/finance/financiers-and-merchants/si_npg_99759125_1_Nelson_Wilmarth_Aldrich.jpg) | Nelson Wilmarth Aldrich | 9 |  |
| [`si_npg_99786360_1_John_Sherman.jpg`](assets/finance/treasury-secretaries/si_npg_99786360_1_John_Sherman.jpg) | John Sherman | 8.5 |  |
| [`si_npg_99794576_0_Albert_Gallatin.jpg`](assets/finance/treasury-secretaries/si_npg_99794576_0_Albert_Gallatin.jpg) | Albert Gallatin | 8.5 |  |
| [`si_npg_99767201_0_William_Morris_Meredit`](assets/finance/treasury-secretaries/si_npg_99767201_0_William_Morris_Meredith.jpg) | William Morris Meredith | 8.5 |  |
| [`si_npg_99762105_0_William_Pitt_Fessenden`](assets/finance/treasury-secretaries/si_npg_99762105_0_William_Pitt_Fessenden.jpg) | William Pitt Fessenden | 8.5 |  |

**backdrop** (top 6 of 29)

| File | Subject | Score | Note |
|---|---|---|---|
| [`si_chndm_99920882_1_Christ_Driving_the_M`](assets/finance/trade-and-industry/si_chndm_99920882_1_Christ_Driving_the_Money_Changers_from_the_T.jpg) | Christ Driving the Money-Changers from the Temple | 9 |  |
| [`si_npg_99773176_0_Kings_of_Wall_Street.j`](assets/finance/markets-and-exchanges/si_npg_99773176_0_Kings_of_Wall_Street.jpg) | Kings of Wall Street | 9 |  |
| [`si_chndm_99933267_0_The_Great_Hall_Bank_`](assets/finance/banking-and-saving/si_chndm_99933267_0_The_Great_Hall_Bank_of_England_from_Ackerman.jpg) | The Great Hall, Bank of England, from "Ackermann's Repository" | 9 |  |
| [`si_chndm_99933305_1_The_Mint_from_Ackerm`](assets/finance/banking-and-saving/si_chndm_99933305_1_The_Mint_from_Ackermann_s_Repository.jpg) | The Mint, from "Ackermann's Repository" | 9 |  |
| [`si_chndm_99933265_1_Christie_s_Auction_R`](assets/finance/markets-and-exchanges/si_chndm_99933265_1_Christie_s_Auction_Room.jpg) | Christie's Auction Room | 9 |  |
| [`si_saam_81046679_0_Tontine_Building_Wall`](assets/finance/markets-and-exchanges/si_saam_81046679_0_Tontine_Building_Wall_Street_N_Y_1797.jpg) | Tontine Building, Wall Street, N.Y., 1797 | 9 |  |

**prop** (top 6 of 230)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_Portraits_at_the_Stock_Exchange.jpg`](assets/perspectives/markets-and-money/met_Portraits_at_the_Stock_Exchange.jpg) | Portraits at the Stock Exchange, Edgar Degas, ca. 1878-79 | 10 |  |
| [`met_The_South_Sea_Scheme.jpg`](assets/perspectives/markets-and-money/met_The_South_Sea_Scheme.jpg) | The South Sea Scheme, William Hogarth, 1722 | 10 |  |
| [`met_Big_Fish_Eat_Little_Fish.jpg`](assets/perspectives/markets-and-money/met_Big_Fish_Eat_Little_Fish.jpg) | Big Fish Eat Little Fish, Pieter van der Heyden, after Pieter Bruegel the Elder, 1557 | 10 |  |
| [`met_The_Battle_about_Money.jpg`](assets/perspectives/markets-and-money/met_The_Battle_about_Money.jpg) | The Battle about Money, Pieter van der Heyden, after Pieter Bruegel the Elder, after 1570 | 10 |  |
| [`loc_Migrant_Mother_destitute_pea_pickers`](assets/perspectives/markets-and-money/loc_Migrant_Mother_destitute_pea_pickers_in_California.jpg) | Migrant Mother: destitute pea pickers in California, Dorothea Lange, 1936 | 10 |  |
| [`loc_The_Bubblers_Mirrour_or_England_s_Fo`](assets/perspectives/markets-and-money/loc_The_Bubblers_Mirrour_or_England_s_Folly.jpg) | The Bubblers Mirrour, or England's Folly, Unidentified printmaker, 1720 | 10 |  |

## Street scene

Hip-hop culture (graffiti and murals, DJ gear, event flyers, fashion) and the detective set: foggy streets, hansom cabs, night scenes and portraits of detectives and rogues.


**character** (top 6 of 13)

| File | Subject | Score | Note |
|---|---|---|---|
| [`si_npg_Robert_Le_Roy_Parker_Butch_Cassid`](assets/detective/detectives-and-rogues/si_npg_Robert_Le_Roy_Parker_Butch_Cassidy.jpg) | Robert Le Roy Parker (Butch Cassidy), Unidentified photographer, 1894 | 9 |  |
| [`loc_William_A_Pinkerton_with_railroad_sp`](assets/detective/detectives-and-rogues/loc_William_A_Pinkerton_with_railroad_special_agents_Pat_Connell.jpg) | William A. Pinkerton with railroad special agents Pat Connell and Sam Finley, Unidentified photographer, ca. 1880 | 9 |  |
| [`si_npg_Laura_Bullion.jpg`](assets/detective/detectives-and-rogues/si_npg_Laura_Bullion.jpg) | Laura Bullion, Unidentified photographer, c. 1901 | 8.5 |  |
| [`si_npg_Enoch_Crosby.jpg`](assets/detective/detectives-and-rogues/si_npg_Enoch_Crosby.jpg) | Enoch Crosby, Samuel Lovett Waldo and William Jewett, 1830 | 8.5 |  |
| [`met_Rogues_a_Study_of_Characters_album_p`](assets/detective/detectives-and-rogues/met_Rogues_a_Study_of_Characters_album_page.jpg) | Rogues, a Study of Characters (album page), Samuel G. Szabó, ca. 1859 | 8.5 |  |
| [`si_npg_Max_Shinburn.jpg`](assets/detective/detectives-and-rogues/si_npg_Max_Shinburn.jpg) | Max Shinburn, Richie Studio, c. 1894 | 8.5 |  |

**backdrop** (top 6 of 97)

| File | Subject | Score | Note |
|---|---|---|---|
| [`si_saam_Rack_Picture_for_William_Malcolm`](assets/detective/night-and-clues/si_saam_Rack_Picture_for_William_Malcolm_Bunn.jpg) | Rack Picture for William Malcolm Bunn, John F. Peto, 1882 | 9.5 |  |
| [`si_saam_Bright_Light_at_Russell_s_Corner`](assets/detective/night-and-clues/si_saam_Bright_Light_at_Russell_s_Corners.jpg) | Bright Light at Russell's Corners, George Ault, 1946 | 9.5 |  |
| [`met_The_Spy_Zambur_Brings_Mahiya_to_the_`](assets/detective/detectives-and-rogues/met_The_Spy_Zambur_Brings_Mahiya_to_the_City_of_Tawariq_folio_fr.jpg) | The Spy Zambur Brings Mahiya to the City of Tawariq, folio from a Hamzanama, Kesav Das, ca. 1570 | 9 |  |
| [`met_Hansom_Cab_4129.jpg`](assets/detective/london-streets/met_Hansom_Cab_4129.jpg) | Hansom Cab #4129, Brewster & Co., New York, 1891 | 9 |  |
| [`loc_2020720711_geometric_portrait_of_a_g`](assets/hiphop/street-art/loc_2020720711_geometric_portrait_of_a_girl_wynwood.jpg) | Geometric portrait of a girl, Wynwood | 9 |  |
| [`loc_2020720621_red_and_teal_mirrored_fac`](assets/hiphop/street-art/loc_2020720621_red_and_teal_mirrored_faces_mural.jpg) | Red and teal mirrored faces mural | 9 |  |

**prop** (top 6 of 75)

| File | Subject | Score | Note |
|---|---|---|---|
| [`si_npg_Abraham_Lincoln_John_McClernand_a`](assets/detective/detectives-and-rogues/si_npg_Abraham_Lincoln_John_McClernand_and_Allan_Pinkerton.jpg) | Abraham Lincoln, John McClernand, and Allan Pinkerton, Alexander Gardner, 1862 (printed c. 1890) | 9 |  |
| [`cma_Thames_Police.jpg`](assets/detective/london-streets/cma_Thames_Police.jpg) | Thames Police, James McNeill Whistler, 1859 | 9 |  |
| [`si_npg_Allan_Pinkerton.jpg`](assets/detective/detectives-and-rogues/si_npg_Allan_Pinkerton.jpg) | Allan Pinkerton, Alexander Gardner, September 1862 | 9 |  |
| [`met_Bow_Street_Office.jpg`](assets/detective/london-streets/met_Bow_Street_Office.jpg) | Bow Street Office, Thomas Rowlandson, March 1, 1808 | 9 |  |
| [`si_chndm_Model_of_a_Hansom_Carriage.jpg`](assets/detective/london-streets/si_chndm_Model_of_a_Hansom_Carriage.jpg) | Model of a Hansom Carriage, Unidentified maker, 1860-90 | 9 |  |
| [`si_98738600_1643398748652_0_j_dilla_s_mp`](assets/hiphop/sound-and-gear/si_98738600_1643398748652_0_j_dilla_s_mpc_3000_sampler.jpg) | J Dilla's MPC 3000 sampler | 9 |  |

## China through the ages

The set after Qian Mu's Outline of National History: bronzes, stone classics, cave temples, the Tang capital, Song scholars, canals and the Qing court, in eight periods.


**character** (top 4 of 4)

| File | Subject | Score | Note |
|---|---|---|---|
| [`cma_The_Qianlong_Emperor.jpg`](assets/guoshi/qing/cma_The_Qianlong_Emperor.jpg) | The Qianlong Emperor, Giuseppe Castiglione, and others, 1736–70s | 10 |  |
| [`cma_The_Qianlong_Empress.jpg`](assets/guoshi/qing/cma_The_Qianlong_Empress.jpg) | The Qianlong Empress, Giuseppe Castiglione, and others, 1736–70s | 10 |  |
| [`met_Portrait_of_Huang_Jianyuan.jpg`](assets/guoshi/qing/met_Portrait_of_Huang_Jianyuan.jpg) | Portrait of Huang Jianyuan, Landscape by Ding Shangyong, late 19th century | 9 |  |
| [`cma_Portrait_of_An_Qi.jpg`](assets/guoshi/qing/cma_Portrait_of_An_Qi.jpg) | Portrait of An Qi, Wang Hui, Tu Luo, Yang Jin, 1715 | 9 |  |

**backdrop** (top 6 of 72)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_Forts_Zeelandia_and_Provintia_and_th`](assets/guoshi/qing/met_Forts_Zeelandia_and_Provintia_and_the_City_of_Tainan.jpg) | Forts Zeelandia and Provintia and the City of Tainan, Unidentified maker, China, 19th century | 10 |  |
| [`met_Horsemen_in_a_Village_from_the_Kangx`](assets/guoshi/qing/met_Horsemen_in_a_Village_from_the_Kangxi_Emperor_s_Southern_Ins.jpg) | Horsemen in a Village, from the Kangxi Emperor's Southern Inspection Tour, Wang Hui, datable to 1698 | 10 |  |
| [`met_The_Emperor_at_the_Riverbank_from_th`](assets/guoshi/qing/met_The_Emperor_at_the_Riverbank_from_the_Qianlong_Emperor_s_Sou.jpg) | The Emperor at the Riverbank, from the Qianlong Emperor's Southern Inspection Tour, Xu Yang, dated 1770 | 10 |  |
| [`met_Remonstrating_with_the_Emperor.jpg`](assets/guoshi/yuan-ming/met_Remonstrating_with_the_Emperor.jpg) | Remonstrating with the Emperor, Liu Jun, late 15th–early 16th century | 10 |  |
| [`met_The_River_Mouths_from_a_Map_of_the_G`](assets/guoshi/qing/met_The_River_Mouths_from_a_Map_of_the_Grand_Canal.jpg) | The River Mouths, from a Map of the Grand Canal, Unidentified maker, China, late 18th or early 19th century | 10 |  |
| [`met_The_Yellow_Pavilion.jpg`](assets/guoshi/yuan-ming/met_The_Yellow_Pavilion.jpg) | The Yellow Pavilion, Xia Yong, ca.  1350 | 10 |  |

**prop** (top 6 of 77)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_Horse_and_Rider.jpg`](assets/guoshi/sui-tang/met_Horse_and_Rider.jpg) | Horse and Rider, Unidentified maker, China, early 8th century | 10 |  |
| [`met_Rank_Badge_with_a_Crane.jpg`](assets/guoshi/qing/met_Rank_Badge_with_a_Crane.jpg) | Rank Badge with a Crane, Unidentified maker, China, Qing dynasty (1644–1911), Kangxi period (1662–1722) | 10 |  |
| [`met_Rectangular_Cauldron_Fangding.jpg`](assets/guoshi/antiquity/met_Rectangular_Cauldron_Fangding.jpg) | Rectangular Cauldron (Fangding), Unidentified maker, China, 12th–11th century BCE | 10 |  |
| [`met_Ritual_Object_Cong.jpg`](assets/guoshi/antiquity/met_Ritual_Object_Cong.jpg) | Ritual Object (Cong), Unidentified maker, China, ca. 2400 BCE | 10 |  |
| [`met_Imperial_Decree_on_Gold_Plates.jpg`](assets/guoshi/qing/met_Imperial_Decree_on_Gold_Plates.jpg) | Imperial Decree on Gold Plates, Unidentified maker, China, dated 1806 | 10 |  |
| [`met_Male_Palace_Attendant.jpg`](assets/guoshi/six-dynasties/met_Male_Palace_Attendant.jpg) | Male Palace Attendant, Unidentified maker, China, early 6th century | 10 |  |

## Old China

The pre-modern China set: rice fields, looms, markets, courtyards, teahouses, studies, festivals and rivers, from the Han to the late Qing.


**character** (top 5 of 5)

| File | Subject | Score | Note |
|---|---|---|---|
| [`cma_Portrait_of_an_Official.jpg`](assets/china/people/cma_Portrait_of_an_Official.jpg) | Portrait of an Official, Unidentified maker, China, 1600s–1700s | 10 |  |
| [`cma_Madam_Han_Neefang.jpg`](assets/china/people/cma_Madam_Han_Neefang.jpg) | Madam Han Neefang, Unidentified maker, China, 1368–1644 | 10 |  |
| [`cma_Ancestor_Group_Portrait.jpg`](assets/china/people/cma_Ancestor_Group_Portrait.jpg) | Ancestor Group Portrait, Unidentified maker, China, 1796–1820 | 10 |  |
| [`met_Two_Women_Standing_Beside_a_Table_Ho`](assets/china/people/met_Two_Women_Standing_Beside_a_Table_Hong_Kong.jpg) | Two Women Standing Beside a Table, Hong Kong, Pun-Lun, 1860s–70s | 10 |  |
| [`met_Boy_with_water_buffalo.jpg`](assets/china/farming/met_Boy_with_water_buffalo.jpg) | Boy with water buffalo, Unidentified maker, China, 18th century | 9 |  |

**creature** (top 2 of 2)

| File | Subject | Score | Note |
|---|---|---|---|
| [`cma_Dog_lying_down.jpg`](assets/china/dwellings/cma_Dog_lying_down.jpg) | Dog lying down, Unidentified maker, China, 25–220 CE | 9 |  |
| [`met_Figure_of_a_Dog.jpg`](assets/china/dwellings/met_Figure_of_a_Dog.jpg) | Figure of a Dog, Unidentified maker, China, Eastern Han dynasty (25–220) | 9 |  |

**backdrop** (top 6 of 53)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_Dragon_boat_festival_performance.jpg`](assets/china/festivals-and-children/met_Dragon_boat_festival_performance.jpg) | Dragon-boat festival performance, Unidentified maker, China, late 18th to early 19th century | 10 |  |
| [`met_Drinking_in_the_Bamboo_Garden_on_the`](assets/china/festivals-and-children/met_Drinking_in_the_Bamboo_Garden_on_the_Lantern_Festival.jpg) | Drinking in the Bamboo Garden on the Lantern Festival, Luo Ping, 1773 | 10 |  |
| [`cma_Listening_to_the_Qin.jpg`](assets/china/study/cma_Listening_to_the_Qin.jpg) | Listening to the Qin, Liu Songnian, 1150–after 1225 | 10 |  |
| [`cma_The_Knickknack_Peddler.jpg`](assets/china/market/cma_The_Knickknack_Peddler.jpg) | The Knickknack Peddler, Li Song, 1212 | 10 |  |
| [`cma_A_Scholar_at_a_Table.jpg`](assets/china/study/cma_A_Scholar_at_a_Table.jpg) | A Scholar at a Table, Hua Yan, 1745 | 10 |  |
| [`cma_Boy_Tending_a_Water_Buffalo.jpg`](assets/china/farming/cma_Boy_Tending_a_Water_Buffalo.jpg) | Boy Tending a Water Buffalo, Hua Yan, 1745 | 10 |  |

**prop** (top 6 of 87)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_Stove_with_a_stepped_chimney.jpg`](assets/china/household/met_Stove_with_a_stepped_chimney.jpg) | Stove with a stepped chimney, Unidentified maker, China, 1st–early 3rd century | 10 |  |
| [`met_House_with_Courtyard.jpg`](assets/china/dwellings/met_House_with_Courtyard.jpg) | House with Courtyard, Unidentified maker, China, 1st–early 3rd century | 10 |  |
| [`met_Central_Watchtower.jpg`](assets/china/dwellings/met_Central_Watchtower.jpg) | Central Watchtower, Unidentified maker, China, 1st–early 3rd century | 10 |  |
| [`met_Multistoried_Watchtower_with_Front_C`](assets/china/dwellings/met_Multistoried_Watchtower_with_Front_Court.jpg) | Multistoried Watchtower with Front Court, Unidentified maker, China, ca. 1st–early 3rd century | 10 |  |
| [`met_Pigsty.jpg`](assets/china/dwellings/met_Pigsty.jpg) | Pigsty, Unidentified maker, China, 1st–early 3rd century | 10 |  |
| [`met_Pillow_with_boy_on_hobbyhorse.jpg`](assets/china/household/met_Pillow_with_boy_on_hobbyhorse.jpg) | Pillow with boy on hobbyhorse, Zhang family workshop, 12th–13th century | 10 |  |

## Winter festival

Christmas artworks: nativity scenes, Santa, cards, winter landscapes and celebrations.


**character** (top 6 of 9)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_471939_Saint_Nicholas.jpg`](assets/christmas/santa-and-folklore/met_471939_Saint_Nicholas.jpg) | Saint Nicholas | 9 |  |
| [`si_81040022_1643381057468_0_St_Nicholas.`](assets/christmas/santa-and-folklore/si_81040022_1643381057468_0_St_Nicholas.jpg) | St. Nicholas | 9 |  |
| [`cma_146982_Figure_from_a_Cr_che_Youthful`](assets/christmas/nativity-art/cma_146982_Figure_from_a_Cr_che_Youthful_Magus.jpg) | Figure from a Crèche: Youthful Magus | 8.5 |  |
| [`si_99887910_1643399970919_0_Santa_Claus.`](assets/christmas/santa-and-folklore/si_99887910_1643399970919_0_Santa_Claus.jpg) | Santa Claus | 8.5 |  |
| [`met_393182_Santa_Claus_and_His_Presents_`](assets/christmas/santa-and-folklore/met_393182_Santa_Claus_and_His_Presents_from_Harper_s_W.jpg) | Santa Claus and His Presents (from "Harper's Weekly," Vol. II) | 8 |  |
| [`cma_146999_Figure_from_a_Cr_che_Attendan`](assets/christmas/nativity-art/cma_146999_Figure_from_a_Cr_che_Attendant_of_the_Magi.jpg) | Figure from a Crèche: Attendant of the Magi | 8 |  |

**backdrop** (top 6 of 31)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_339890_Central_Park_Winter_The_Skati`](assets/christmas/winter-scenes/met_339890_Central_Park_Winter_The_Skating_Pond.jpg) | Central Park, Winter – The Skating Pond | 9.5 |  |
| [`met_11258_Christmas_Time_The_Blodgett_Fa`](assets/christmas/family-and-celebration/met_11258_Christmas_Time_The_Blodgett_Family.jpg) | Christmas-Time, The Blodgett Family | 9 |  |
| [`met_436826_Winter_Landscape_Holland.jpg`](assets/christmas/winter-scenes/met_436826_Winter_Landscape_Holland.jpg) | Winter Landscape, Holland | 9 |  |
| [`met_773107_The_Farmer_s_Home_Winter.jpg`](assets/christmas/winter-scenes/met_773107_The_Farmer_s_Home_Winter.jpg) | The Farmer's Home -- Winter | 9 |  |
| [`met_349271_Skating_in_Central_Park_New_Y`](assets/christmas/winter-scenes/met_349271_Skating_in_Central_Park_New_York.jpg) | Skating in Central Park, New York | 9 |  |
| [`met_435633_Skating_at_Sloten_near_Amster`](assets/christmas/winter-scenes/met_435633_Skating_at_Sloten_near_Amsterdam.jpg) | Skating at Sloten, near Amsterdam | 9 |  |

**prop** (top 6 of 41)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_713073_Adoration_of_the_Magi.jpg`](assets/christmas/nativity-art/met_713073_Adoration_of_the_Magi.jpg) | Adoration of the Magi | 9 |  |
| [`cma_97171_Adoration_of_the_Shepherds.jpg`](assets/christmas/nativity-art/cma_97171_Adoration_of_the_Shepherds.jpg) | Adoration of the Shepherds | 9 |  |
| [`met_437212_The_Adoration_of_the_Magi.jpg`](assets/christmas/nativity-art/met_437212_The_Adoration_of_the_Magi.jpg) | The Adoration of the Magi | 9 |  |
| [`met_459133_The_Adoration_of_the_Magi.jpg`](assets/christmas/nativity-art/met_459133_The_Adoration_of_the_Magi.jpg) | The Adoration of the Magi | 9 |  |
| [`met_680839_St_Nicholas_Christmas_Number.`](assets/christmas/cards-and-posters/met_680839_St_Nicholas_Christmas_Number.jpg) | St. Nicholas, Christmas Number | 9 |  |
| [`met_437231_The_Adoration_of_the_Shepherd`](assets/christmas/nativity-art/met_437231_The_Adoration_of_the_Shepherds.jpg) | The Adoration of the Shepherds | 9 |  |

## Painted world

Paintings, prints and drawings to step into.


**character** (top 6 of 68)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_437879_Study_of_a_Young_Woman.jpg`](assets/art/old-masters/met_437879_Study_of_a_Young_Woman.jpg) | Vermeer, Study of a Young Woman | 9 |  |
| [`met_437984_La_Berceuse_Woman_Rocking_a_C`](assets/art/post-impressionism/met_437984_La_Berceuse_Woman_Rocking_a_Cradle_Augustine_Alix_Pellicot_Roulin_1851.jpg) | Van Gogh, La Berceuse (Madame Roulin) | 9 |  |
| [`met_436529_L_Arl_sienne_Madame_Joseph_Mi`](assets/art/post-impressionism/met_436529_L_Arl_sienne_Madame_Joseph_Michel_Ginoux_Marie_Julien_1848_1911.jpg) | Van Gogh, L'Arlésienne (Madame Ginoux) | 9 |  |
| [`met_436532_Self_Portrait_with_a_Straw_Ha`](assets/art/post-impressionism/met_436532_Self_Portrait_with_a_Straw_Hat_obverse_The_Potato_Peeler.jpg) | Van Gogh, Self-Portrait with a Straw Hat | 9 |  |
| [`met_435875_Madame_C_zanne_Hortense_Fique`](assets/art/post-impressionism/met_435875_Madame_C_zanne_Hortense_Fiquet_1850_1922_in_the_Conservatory.jpg) | Cézanne, Madame Cézanne in the Conservatory | 8.5 |  |
| [`met_438009_The_Pink_Dress_Albertie_Margu`](assets/art/impressionism/met_438009_The_Pink_Dress_Albertie_Marguerite_Carr_later_Madame_Ferdinand_Henri_H.jpg) | Morisot, The Pink Dress | 8.5 |  |

**backdrop** (top 6 of 325)

| File | Subject | Score | Note |
|---|---|---|---|
| [`commons_Van_Gogh_The_Starry_Night.jpg`](assets/art/post-impressionism/commons_Van_Gogh_The_Starry_Night.jpg) | Van Gogh, The Starry Night | 10 |  |
| [`met_437881_Young_Woman_with_a_Water_Pitc`](assets/art/old-masters/met_437881_Young_Woman_with_a_Water_Pitcher.jpg) | Vermeer, Young Woman with a Water Pitcher | 9.5 |  |
| [`met_438417_Two_Men_Contemplating_the_Moo`](assets/art/romanticism/met_438417_Two_Men_Contemplating_the_Moon.jpg) | Friedrich, Two Men Contemplating the Moon | 9.5 |  |
| [`met_436535_Wheat_Field_with_Cypresses.jp`](assets/art/post-impressionism/met_436535_Wheat_Field_with_Cypresses.jpg) | Van Gogh, Wheat Field with Cypresses | 9.5 |  |
| [`met_435868_The_Card_Players.jpg`](assets/art/post-impressionism/met_435868_The_Card_Players.jpg) | Cézanne, The Card Players | 9.5 |  |
| [`met_435809_The_Harvesters.jpg`](assets/art/old-masters/met_435809_The_Harvesters.jpg) | Bruegel, The Harvesters | 9.5 |  |

**prop** (top 6 of 78)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_436528_Irises.jpg`](assets/art/post-impressionism/met_436528_Irises.jpg) | Van Gogh, Irises (Met) | 9.5 |  |
| [`met_437429_Still_Life_with_Peaches.jpg`](assets/art/impressionism/met_437429_Still_Life_with_Peaches.jpg) | Renoir, Still Life with Peaches | 9 |  |
| [`met_436530_Oleanders.jpg`](assets/art/post-impressionism/met_436530_Oleanders.jpg) | Van Gogh, Oleanders | 9 |  |
| [`met_437382_Vase_of_Flowers_Pink_Backgrou`](assets/art/symbolism/met_437382_Vase_of_Flowers_Pink_Background.jpg) | Redon, Vase of Flowers (Pink Background) | 9 |  |
| [`met_437428_Still_Life_with_Peaches_and_G`](assets/art/impressionism/met_437428_Still_Life_with_Peaches_and_Grapes.jpg) | Renoir, Still Life with Peaches and Grapes | 8.5 |  |
| [`met_436946_The_Brioche.jpg`](assets/art/impressionism/met_436946_The_Brioche.jpg) | Manet, The Brioche | 8.5 |  |

**hazard** (top 6 of 25)

| File | Subject | Score | Note |
|---|---|---|---|
| [`met_39799_Under_the_Wave_off_Kanagawa_Ka`](assets/art/ukiyo-e/met_39799_Under_the_Wave_off_Kanagawa_Kanagawa_oki_nami_ura_or_The_Great_Wave_fr.jpg) | Hokusai, The Great Wave (Under the Wave off Kanagawa), highlight impression | 10 |  |
| [`met_11130_Northeaster.jpg`](assets/art/american-landscape-and-realism/met_11130_Northeaster.jpg) | Homer, Northeaster | 9.5 |  |
| [`met_36492_Storm_below_Mount_Fuji_Sanka_n`](assets/art/ukiyo-e/met_36492_Storm_below_Mount_Fuji_Sanka_no_haku_u_from_the_series_Thirty_six_View.jpg) | Hokusai, Storm below Mount Fuji | 9.5 |  |
| [`met_36461_Sudden_Shower_over_Shin_hashi_`](assets/art/ukiyo-e/met_36461_Sudden_Shower_over_Shin_hashi_Bridge_and_Atake_hashi_Atake_no_y_dachi_.jpg) | Hiroshige, Sudden Shower over Shin-Ōhashi Bridge and Atake | 9.5 |  |
| [`met_36493_Ejiri_in_Suruga_Province_Sunsh`](assets/art/ukiyo-e/met_36493_Ejiri_in_Suruga_Province_Sunsh_Ejiri_from_the_series_Thirty_six_Views_.jpg) | Hokusai, Ejiri in Suruga Province (windy field) | 9 |  |
| [`met_10497_View_from_Mount_Holyoke_Northa`](assets/art/american-landscape-and-realism/met_10497_View_from_Mount_Holyoke_Northampton_Massachusetts_after_a_Thunderstorm.jpg) | Cole, The Oxbow (View from Mount Holyoke after a Thunderstorm) | 9 |  |

## Modern world

Photographs of our own time: streets, buildings, rooms, workshops, ships, trains, power and food.


**character** (top 5 of 5)

| File | Subject | Score | Note |
|---|---|---|---|
| [`combine-in-a-wheat-field-wyoming_33304.j`](assets/photo/people-at-work/combine-in-a-wheat-field-wyoming_33304.jpg) | Combine in a wheat field, Wyoming | 9.5 |  |
| [`blacksmith-at-the-anvil-alabama_05914.jp`](assets/photo/people-at-work/blacksmith-at-the-anvil-alabama_05914.jpg) | Blacksmith at the anvil, Alabama | 9.5 |  |
| [`field-hands-picking-greens-texas_26865.j`](assets/photo/people-at-work/field-hands-picking-greens-texas_26865.jpg) | Field hands picking greens, Texas | 9 |  |
| [`plasterers-restoring-a-niche_13206.jpg`](assets/photo/people-at-work/plasterers-restoring-a-niche_13206.jpg) | Plasterers restoring a niche | 9 |  |
| [`workers-cleaning-cheese-vats-wisconsin_4`](assets/photo/people-at-work/workers-cleaning-cheese-vats-wisconsin_40573.jpg) | Workers cleaning cheese vats, Wisconsin | 8.5 |  |

**backdrop** (top 6 of 149)

| File | Subject | Score | Note |
|---|---|---|---|
| [`dusk-traffic-and-skyline-atlanta_47111.j`](assets/photo/cities/dusk-traffic-and-skyline-atlanta_47111.jpg) | Dusk traffic and skyline, Atlanta | 9.5 |  |
| [`turbines-clouds-and-hay-bales-iowa_39770`](assets/photo/industry-and-energy/turbines-clouds-and-hay-bales-iowa_39770.jpg) | Turbines, clouds and hay bales, Iowa | 9.5 |  |
| [`iron-spiral-stair-in-a-law-library-iowa_`](assets/photo/interiors/iron-spiral-stair-in-a-law-library-iowa_39676.jpg) | Iron spiral stair in a law library, Iowa | 9.5 |  |
| [`law-library-balconies-iowa-state-capitol`](assets/photo/interiors/law-library-balconies-iowa-state-capitol_39677.jpg) | Law library balconies, Iowa State Capitol | 9.5 |  |
| [`open-highway-into-the-hills-wyoming_3849`](assets/photo/transport/open-highway-into-the-hills-wyoming_38490.jpg) | Open highway into the hills, Wyoming | 9.5 |  |
| [`angular-titanium-museum-at-night-denver_`](assets/photo/architecture/angular-titanium-museum-at-night-denver_48766.jpg) | Angular titanium museum at night, Denver | 9.5 |  |

**prop** (top 6 of 46)

| File | Subject | Score | Note |
|---|---|---|---|
| [`shaker-ladder-back-chair-new-hampshire_4`](assets/photo/objects/shaker-ladder-back-chair-new-hampshire_48212.jpg) | Shaker ladder-back chair, New Hampshire | 9.5 |  |
| [`wine-cellar-corridor-california_23713.jp`](assets/photo/food-and-drink/wine-cellar-corridor-california_23713.jpg) | Wine cellar corridor, California | 9.5 |  |
| [`tooled-leather-saddle-with-silver-texas_`](assets/photo/objects/tooled-leather-saddle-with-silver-texas_27183.jpg) | Tooled leather saddle with silver, Texas | 9.5 |  |
| [`worn-saddles-and-coiled-rope-texas_27542`](assets/photo/objects/worn-saddles-and-coiled-rope-texas_27542.jpg) | Worn saddles and coiled rope, Texas | 9.5 |  |
| [`rows-of-young-swiss-cheese-rounds-wiscon`](assets/photo/food-and-drink/rows-of-young-swiss-cheese-rounds-wisconsin_14173.jpg) | Rows of young Swiss cheese rounds, Wisconsin | 9.5 |  |
| [`chrome-bird-on-an-old-car-illinois_04406`](assets/photo/objects/chrome-bird-on-an-old-car-illinois_04406.jpg) | Chrome bird on an old car, Illinois | 9.5 |  |

## Wilderness

Plants, landscapes, skies and animals.


**creature** (top 6 of 159)

| File | Subject | Score | Note |
|---|---|---|---|
| [`cc0_Butorides_striata_striata_in_Petr_po`](assets/animals/birds/cc0_Butorides_striata_striata_in_Petr_polis_Rio_de_Janeiro_Brazil_08.jpg) | Striated heron (Butorides striata) on a stone ledge, Petrópolis | 9 |  |
| [`cc0_Struthio_camelus_captive_in_Jardim_Z`](assets/animals/birds/cc0_Struthio_camelus_captive_in_Jardim_Zool_gico_de_Curitiba.jpg) | Common ostrich (Struthio camelus) head portrait, Curitiba | 9 |  |
| [`cc0_Gypaetus_barbatus_in_Alpenzoo_Innsbr`](assets/animals/birds/cc0_Gypaetus_barbatus_in_Alpenzoo_Innsbruck.jpg) | Bearded vulture / lammergeier (Gypaetus barbatus), Innsbruck | 9 |  |
| [`Argynnis_adippe_auf_Centaurea_jacea_01.j`](assets/plants/flowers/Argynnis_adippe_auf_Centaurea_jacea_01.jpg) | High brown fritillary (Argynnis adippe) on brown knapweed | 9 |  |
| [`cc0_Velvet_purple_coronet_Boissonneaua_j`](assets/animals/birds/cc0_Velvet_purple_coronet_Boissonneaua_jardini.jpg) | Velvet-purple coronet (Boissonneaua jardini) on a red ginger flower | 9 |  |
| [`cc0_Snowy_egret_in_T_rcoles_River.jpg`](assets/animals/birds/cc0_Snowy_egret_in_T_rcoles_River.jpg) | Snowy egret (Egretta thula) wading, Tárcoles River | 9 |  |

**backdrop** (top 6 of 125)

| File | Subject | Score | Note |
|---|---|---|---|
| [`sunbeam-in-a-slot-canyon-arizona_17626.j`](assets/photo/landscapes/sunbeam-in-a-slot-canyon-arizona_17626.jpg) | Sunbeam in a slot canyon, Arizona | 10 |  |
| [`sand-ripples-to-the-horizon-colorado_484`](assets/photo/landscapes/sand-ripples-to-the-horizon-colorado_48444.jpg) | Sand ripples to the horizon, Colorado | 9.5 |  |
| [`winter-light-on-cypress-trees-mississipp`](assets/photo/landscapes/winter-light-on-cypress-trees-mississippi_47009.jpg) | Winter light on cypress trees, Mississippi | 9.5 |  |
| [`dunes-under-a-dark-storm-shelf-colorado_`](assets/photo/skies-and-weather/dunes-under-a-dark-storm-shelf-colorado_37583.jpg) | Dunes under a dark storm shelf, Colorado | 9.5 |  |
| [`pastel-sunset-on-a-lake-new-hampshire_48`](assets/photo/skies-and-weather/pastel-sunset-on-a-lake-new-hampshire_48294.jpg) | Pastel sunset on a lake, New Hampshire | 9.5 |  |
| [`prairie-track-at-sunset-colorado_33677.j`](assets/photo/skies-and-weather/prairie-track-at-sunset-colorado_33677.jpg) | Prairie track at sunset, Colorado | 9.5 |  |

**prop** (top 6 of 162)

| File | Subject | Score | Note |
|---|---|---|---|
| [`Kokardenblume_Gaillardia_aristata_stack2`](assets/plants/other_plants/Kokardenblume_Gaillardia_aristata_stack28_20190721_RM_7210879.jpg) | Blanket flower bud opening (Gaillardia aristata) | 9 |  |
| [`Citrus_flower_2019_06_13_09_54_06_C_PSD.`](assets/plants/other_plants/Citrus_flower_2019_06_13_09_54_06_C_PSD.jpg) | Lemon tree flower and bud (Citrus limon) | 9 |  |
| [`Clematis_Parisienne_2019_05_29_09_20_43_`](assets/plants/other_plants/Clematis_Parisienne_2019_05_29_09_20_43_C.jpg) | Clematis 'Parisienne' flower interior | 9 |  |
| [`Mohnbl_te_2019_05_30_11_00_41_C.jpg`](assets/plants/other_plants/Mohnbl_te_2019_05_30_11_00_41_C.jpg) | Common poppy interior (Papaver rhoeas) | 9 |  |
| [`K_chenschelle_mit_Wassertropfen_2019_04_`](assets/plants/other_plants/K_chenschelle_mit_Wassertropfen_2019_04_05_20_41_46_C_PSD.jpg) | Pasque flower (Pulsatilla) with water droplets | 9 |  |
| [`Sunflower_in_Zaryadye_Park_Moscow_July_2`](assets/plants/flowers/Sunflower_in_Zaryadye_Park_Moscow_July_2026.jpg) | Teddy-bear sunflower (Helianthus annuus), Moscow | 9 |  |

**hazard** (top 6 of 17)

| File | Subject | Score | Note |
|---|---|---|---|
| [`Dead_Vlei_Sossusvlei_Namibia_2018_08_06_`](assets/plants/trees/Dead_Vlei_Sossusvlei_Namibia_2018_08_06_DD_086.jpg) | Dead camel thorn tree, Dead Vlei, Namibia (2) | 9 |  |
| [`Dead_Vlei_Sossusvlei_Namibia_2018_08_06_`](assets/plants/trees/Dead_Vlei_Sossusvlei_Namibia_2018_08_06_DD_085.jpg) | Dead camel thorn tree, Dead Vlei, Namibia (1) | 9 |  |
| [`cc0_Snow_covered_swamp_by_Hill_Road_Char`](assets/plants/hazard_terrain/cc0_Snow_covered_swamp_by_Hill_Road_Charlton_MA_2025_01_20.jpg) | Snow-covered swamp by Hill Road, Charlton, Massachusetts | 8 |  |
| [`Bergtocht_van_Vens_naar_Bettex_in_Valle_`](assets/plants/trees/Bergtocht_van_Vens_naar_Bettex_in_Valle_d_Aosta_Itali_Bomen_langs_bergpad_in_dichte_mist_0_18cec.jpg) | Twisted larch trunk in fog, Valle d'Aosta | 8 |  |
| [`Dead_Vlei_Tree_central.jpg`](assets/plants/trees/Dead_Vlei_Tree_central.jpg) | Dead Vlei central tree with clouds | 8 |  |
| [`cc0_Three_Sisters_Swamp_2020.jpg`](assets/plants/hazard_terrain/cc0_Three_Sisters_Swamp_2020.jpg) | Three Sisters Swamp, bald cypress and still dark water | 8 |  |
