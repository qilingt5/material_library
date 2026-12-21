"""Probe the Met Open Access collection for named people: counts and sample titles (all departments, public-domain images only).
usage: people_probe.py out.json"""
import json, sys, re
import met
PEOPLE={
 "mathematicians":["Euclid","Archimedes","Pythagoras","Hypatia","Fibonacci","Luca Pacioli","Descartes","Pascal","Fermat","Leibniz","Euler","Gauss","Laplace","Lagrange","Ada Lovelace","Babbage","Riemann","Cantor","Poincare","Hilbert","Turing","Noether","Napier","Cardano","Khwarizmi"],
 "scientists":["Isaac Newton","Galileo","Kepler","Copernicus","Tycho Brahe","Leonardo da Vinci","Vesalius","Harvey","Boyle","Hooke","Leeuwenhoek","Linnaeus","Lavoisier","Priestley","Benjamin Franklin","Faraday","Maxwell","Darwin","Pasteur","Humboldt","Mendel","Marie Curie","Einstein","Tesla","Edison","Bell","Galvani","Volta","Herschel","Halley","Descartes","Avicenna","Hippocrates","Ptolemy","Aristotle","Lister","Koch","Mendeleev","Planck","Bohr","Hawking","Rutherford","Humphry Davy","Joule","Kelvin"],
 "writers":["Homer","Sappho","Aeschylus","Sophocles","Euripides","Aristophanes","Virgil","Ovid","Horace","Cicero","Seneca","Dante","Petrarch","Boccaccio","Chaucer","Shakespeare","Cervantes","Milton","Moliere","Racine","Voltaire","Rousseau","Goethe","Schiller","Byron","Shelley","Keats","Wordsworth","Jane Austen","Dickens","Victor Hugo","Balzac","Tolstoy","Dostoevsky","Pushkin","Walt Whitman","Mark Twain","Emily Dickinson","Edgar Allan Poe","Oscar Wilde","Thomas Hardy","Charlotte Bronte","Tagore","Confucius","Li Bai","Du Fu","Omar Khayyam","Rumi","Hafez","Basho","Murasaki Shikibu","Lu Xun","Cao Xueqin"],
 "musicians":["Bach","Handel","Vivaldi","Monteverdi","Palestrina","Haydn","Mozart","Beethoven","Schubert","Schumann","Chopin","Liszt","Paganini","Mendelssohn","Brahms","Wagner","Verdi","Rossini","Berlioz","Tchaikovsky","Mussorgsky","Dvorak","Grieg","Debussy","Ravel","Stravinsky","Mahler","Puccini","Bizet","Strauss","Clara Schumann","Orpheus","Louis Armstrong","Duke Ellington","Scott Joplin","Paul Robeson"],
}
out={}
for field,names in PEOPLE.items():
    for n in names:
        try: ids=met.search(n,dept=None) if False else None
        except Exception: ids=None
        ids=[];off=0
        r=met.get(met.BASE+"/search",{"q":n,"title":"true","hasImages":"true","isPublicDomain":"true"})
        ids=(r.json().get("objectIDs") or []) if r else []
        out[n]={"field":field,"total":len(ids),"ids":ids[:400]}
        print(f"{field[:5]} {n:22s} {len(ids)}",flush=True)
json.dump(out,open(sys.argv[1],"w"))
