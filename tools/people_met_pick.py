"""Curated Met object ids (reviewed from titles) -> person. Writes picks.json: [{id, person}]"""
import json, sys
PICK={
"Pythagoras":[198871],"Archimedes":[420639],"Blaise Pascal":[423143],
"Isaac Newton":[198227,199330,420685],"Galileo Galilei":[358902,420663],"Michael Faraday":[420541],"Charles Darwin":[187137],
"Louis Pasteur":[189224,207767,188343],"Andreas Vesalius":[692287],"Antoine Lavoisier":[436106],"Antonie van Leeuwenhoek":[338827],
"Alexander von Humboldt":[228745,356927,437640],"John Herschel":[263166,268302,268827,282064,282065,283097],
"William Harvey":[685728],"Edmond Halley":[230967],"Thomas Edison":[423480,420657],
"Benjamin Franklin":[12858,15056,436236,436238,208578,195531,189180,191303,366819,371976,722439,722445,722451,436109,476,501,720447,423484],
"Leonardo da Vinci":[198614,411913],"Aristotle":[370768,437394],
"Voltaire":[195532,201455,204840,423248,190710,201432,205459],
"Jean-Jacques Rousseau":[190711,422905,423063,423228,639443],
"William Shakespeare":[13140,708308,708317,708337,708343,708350,708351,708361,708365,708367,198613,9815],
"John Milton":[431527,735051,735054,735095,826755,198591,735091],
"Dante Alighieri":[191126,202438,724632,855149],"Petrarch":[202439],"Sophocles":[398619],
"Seneca":[459195,387848,771134],"Cicero":[198615,198623],"Horace":[393737],"Virgil":[393738,720206],"Ovid":[439631],
"Lord Byron":[198242,198604,4892],"Geoffrey Chaucer":[199329],
"Victor Hugo":[204668,231163,286434,393289,239523,364886,812494,363371,187545,210291],
"Honoré de Balzac":[191843,207515],"Charles Dickens":[286063],"Edgar Allan Poe":[370825,336385,423520],
"Oscar Wilde":[283247,285691],"Mark Twain":[10890,423428],"Walt Whitman":[10068],
"Sappho":[11678,387930,268696,282044],"Confucius":[916536],"Mary Shelley":[830891],"Friedrich Schiller":[683216],
"Murasaki Shikibu":[37129,815478],"Li Bai":[44703],
"Gioachino Rossini":[266902,817184,188458,365125],"Niccolò Paganini":[337364,364883,339652],
"Franz Liszt":[207778,711897],"Gustav Mahler":[490027],"Wolfgang Amadeus Mozart":[679333],
}
out=[{"id":i,"person":p} for p,ids in PICK.items() for i in ids]
json.dump(out,open(sys.argv[1],"w")); print(len(out))
