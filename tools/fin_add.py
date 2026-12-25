"""Add the reviewed economics and finance images to assets/finance/. usage: fin_add.py stagedir"""
import json, sys, os, re, hashlib, shutil
from PIL import Image
A="/home/user/material_library/assets"; D=sys.argv[1]; I=json.load(open(D+"/index.json"))
# stage number | score | theme/form | features | extra tags | optional title override
PICKS="""
227|9|coins-and-bullion/object|Seven early American coins laid out on white, with the gold Brasher doubloon at right|coin,gold,group|Early American coins with the Brasher Doubloon
163|8.5|coins-and-bullion/object|Copper cent with a bust of Washington, on white|coin,copper
165|8.5|coins-and-bullion/object|Liberty with flowing hair on an early US cent, on black|coin,liberty
166|8.5|coins-and-bullion/object|Gold dollar with Liberty head ringed by stars|coin,gold,liberty
168|7.5|coins-and-bullion/object|Silver dollar with Liberty head on white|coin,silver,liberty
170|8.5|coins-and-bullion/object|Gold gulden with royal profile portrait|coin,gold
171|8.5|coins-and-bullion/object|Late medieval gold gulden with a standing figure|coin,gold,medieval
172|9|coins-and-bullion/object|Gold Chinese coin with central characters inside a dotted ring|coin,gold,china
174|8.5|coins-and-bullion/object|Rhine-gold ducat with profile of Ludwig I|coin,gold
175|8.5|coins-and-bullion/object|Byzantine gold solidus with two facing imperial busts|coin,gold,byzantine
176|8.5|coins-and-bullion/object|Byzantine gold solidus with helmeted imperial bust|coin,gold,byzantine
177|8|coins-and-bullion/object|Small Byzantine gold solidus on dark blue|coin,gold,byzantine
183|8.5|coins-and-bullion/object|Mormon gold coin with the all-seeing eye|coin,gold,private-mint
212|7.5|coins-and-bullion/object|Mormon gold five dollars with a reclining lion|coin,gold,private-mint
190|8.5|coins-and-bullion/object|Bronze two-cent piece with shield, on black|coin,bronze
197|9|coins-and-bullion/object|Seated Liberty quarter with arrows, on black|coin,silver,liberty
203|7.5|coins-and-bullion/object|Pattern five-cent piece with Liberty head|coin,pattern,liberty
214|9|coins-and-bullion/object|Toned gold five dollars with capped Liberty|coin,gold,liberty
215|9|coins-and-bullion/object|Gold five dollars with Liberty head ringed by stars, on black|coin,gold,liberty
216|8|coins-and-bullion/object|Fifty-dollar gold piece with eagle|coin,gold,eagle
217|8|coins-and-bullion/object|Small stamped gold ingot by Moffat & Co.|ingot,gold,scan-target
192|7.5|coins-and-bullion/object|Rectangular gold bar with a presentation inscription|gold,bar
307|8|coins-and-bullion/object|Worn Spanish silver dollar with royal profile, on black|coin,silver,trade-coin
105|8.5|coins-and-bullion/object|Japanese copper one-sen coin on black|coin,copper,japan
106|8|coins-and-bullion/object|Japanese copper two-sen coin on black|coin,copper,japan
137|8|coins-and-bullion/object|Worn Indian Head penny|coin,copper
164|7.5|coins-and-bullion/object|Liberian copper cent with palm tree and ship|coin,copper,liberia,scan-target
229|8.5|coins-and-bullion/object|Silver Castorland piece with veiled, crowned head|medal,silver
447|9|coins-and-bullion/painting|Profile of Lincoln against gold ground, linked with the design of the cent|lincoln,penny,gold-ground
249|9|early-and-commodity-money/object|Two green-patinated bronze knife-shaped coins with ring handles|knife-money,china,bronze
318|8.5|early-and-commodity-money/object|Single bronze knife coin with ring handle|knife-money,china,bronze
158|8|early-and-commodity-money/object|String of cowrie shells once used as currency|cowrie,shell
126|8.5|early-and-commodity-money/object|Lidded basket covered with cowrie shells|cowrie,shell,basket
140|8.5|early-and-commodity-money/object|Group of tall twisted iron currency rods with flared ends|kissi,iron,west-africa
127|8.5|early-and-commodity-money/object|Green-patinated horseshoe-shaped manilla|manilla,west-africa,slave-trade-history,sensitive-content
133|8|early-and-commodity-money/object|Heavy bronze manilla with flat ends|manilla,west-africa,slave-trade-history,sensitive-content
136|8|early-and-commodity-money/object|Reddish worn manilla on grey|manilla,west-africa,slave-trade-history,sensitive-content
118|8.5|early-and-commodity-money/object|Copper penny token with crowned head and plumes, 'I serve'|token,barbados,slave-trade-history,sensitive-content
244|9|early-and-commodity-money/object|Clamshell written as 50-cent scrip by a pharmacy during the 1933 bank holiday|scrip,shell,great-depression,bank-holiday|Emergency money: clamshell scrip
255|8.5|early-and-commodity-money/object|Copper token satirising Andrew Jackson rising from a strongbox|token,hard-times,satire
276|8|early-and-commodity-money/object|Dark token with running boar, 'Perish credit, perish commerce'|token,hard-times,satire,bank-war
161|7.5|early-and-commodity-money/object|Aluminium token good for one quart of milk|token,trade-token
411|8|early-and-commodity-money/object|Brass advertising token of a daguerreotype gallery|token,advertising
412|8|early-and-commodity-money/object|Copper token with eagle and shield|token,eagle
532|8|early-and-commodity-money/ephemera|Printed 50-cent postage-stamp envelope used as small change|stamp-money,civil-war
504|7.5|early-and-commodity-money/object|Brass tag of the Bank of St. Helena|tag,bank
198|9|paper-money/note|Swedish printed bank note of 1666, among Europe's earliest paper money|bank-note,sweden,signatures
196|8.5|paper-money/note|Massachusetts bill of 1690, handwritten and printed with seal|colonial,bill
181|8.5|paper-money/note|Continental half dollar with sundial emblem|continental,sundial
182|9|paper-money/note|Continental one-sixth dollar with thirteen linked rings|continental,unity
199|8|paper-money/note|Continental thirty-dollar bill on a turquoise ground|continental
200|7|paper-money/note|Continental four-dollar bill with emblem|continental,scan-target
201|6.5|paper-money/note|Small Pennsylvania four-pence note|colonial,scan-target
205|8|paper-money/note|Ohio bank note with a building vignette, on black|state-bank,vignette
206|8.5|paper-money/note|Kirtland Safety Society five-dollar note, on black|state-bank,vignette
207|8|paper-money/note|Unissued Georgia five-dollar note with engraved vignettes|state-bank,vignette
178|7.5|paper-money/note|Georgia Savings Bank one-dollar note with red overprint|state-bank,vignette
101|8.5|paper-money/note|Allegany County Bank five-dollar note with colour overprint|state-bank,vignette,coal
98|7|paper-money/note|Mississippi one-dollar note with steam train|civil-war,railroad
99|7|paper-money/note|Parish of Concordia one-dollar note in green|civil-war,local-note
102|8.5|paper-money/note|Haitian 25-centimes note with portrait|haiti,portrait-note
186|9|paper-money/note|1863 hundred-dollar legal tender note with large eagle|greenback,eagle
187|8.5|paper-money/note|1880 hundred-dollar note with Lincoln and red seal|greenback,lincoln
185|7.5|paper-money/note|Counterfeit hundred-dollar note modelled on the 1880 issue|counterfeit,fraud
193|8|paper-money/note|Federal Reserve Bank twenty-dollar note of Kansas City|federal-reserve
476|8.5|paper-money/note|Green ten-cent postage currency with Washington|fractional-currency
480|8|paper-money/note|Twenty-five-cent postage currency with five Jefferson heads|fractional-currency
10|8.5|bank-note-art/print|Engraved proof of the Treasury building|treasury,proof,architecture
8|8.5|bank-note-art/print|Engraved proof of the Capitol|proof,architecture
9|8.5|bank-note-art/print|Engraved proof of the Library of Congress|proof,architecture
11|8.5|bank-note-art/print|Engraved proof of the White House between bare trees|proof,architecture
44|8.5|bank-note-art/print|Engraved bank-note proof of the landing of Columbus in an oval frame|proof,landing-scene
5|8.5|bank-note-art/drawing|Lunette with winged figure above two seated workers|allegory,labour,shirlaw
30|9|bank-note-art/drawing|Three allegorical women with sickle and locomotive|allegory,agriculture,industry,shirlaw
4|7.5|bank-note-art/drawing|Standing worker and seated figure amid machinery, wash|labour,shirlaw
6|8.5|bank-note-art/drawing|Two seated figures with garland and ships behind|allegory,shipping,shirlaw
7|8|bank-note-art/drawing|Two reclining figures representing commerce|allegory,commerce,shirlaw
29|8|bank-note-art/drawing|Two allegorical figures, one with hammer and anvil|allegory,industry,nudity,shirlaw
2|8|bank-note-art/drawing|Three clustered allegorical women in grey wash|allegory,shirlaw
25|7.5|bank-note-art/drawing|Pencil group for a Commerce motif|allegory,commerce,sketch,shirlaw
26|7.5|bank-note-art/drawing|Pencil sketch of Commerce with a second figure|allegory,commerce,sketch,shirlaw
34|7|bank-note-art/drawing|Pencil sketch of a flying figure for Electricity|allegory,electricity,sketch,shirlaw
55|8.5|bank-note-art/drawing|Reclining group before a panel with laurel branches|allegory,laurel,nudity,shirlaw
56|7.5|bank-note-art/drawing|Oil study of a seated figure with bird of prey above|allegory,eagle,shirlaw
52|7|bank-note-art/drawing|Pencil sketch of a winged torch-bearer|allegory,torch,nudity,shirlaw
31|8|bank-note-art/drawing|Frieze-like early design with eagle in a central wreath|eagle,neoclassical
293|6.5|bank-note-art/object|Three dark plates, patent model for bank-note printing|printing,patent-model
291|6.5|bank-note-art/object|Wooden patent model of a note and draft printing apparatus|printing,patent-model
74|9|banking-and-saving/interior-print|Crowded hall of the Bank of England, hand-coloured aquatint|bank-of-england,london,ackermann,interior
76|9|banking-and-saving/interior-print|Workers striking coin in the Royal Mint, hand-coloured aquatint|mint,london,ackermann,labour,interior
41|8|banking-and-saving/drawing|Elevation of the iron gates of the Paris Mint|mint,paris,architecture
563|7|banking-and-saving/print|Panorama of a hillside city with the new mint building|mint,cityscape
32|8.5|banking-and-saving/drawing|Watercolour elevation of the Bankers Trust entrance with clock|bank,architecture,new-york
61|7.5|banking-and-saving/drawing|Elevation of a narrow bank and office tower|bank,architecture,new-york
14|7|banking-and-saving/print|Small satirical etching of customers at a bank table|satire,bank
21|8.5|banking-and-saving/object|Silver coin bank with swan finial|money-box,silver
22|8|banking-and-saving/object|Engraved silver case with slots for named coins|coin-holder,silver
237|9|banking-and-saving/object|Cast-iron mechanical bank of a seated politician pocketing coins|mechanical-bank,satire
302|8.5|banking-and-saving/object|Painted schoolhouse-shaped child's bank|money-box,toy
334|7|banking-and-saving/object|Blown-glass footed bank with finial|money-box,glass,museum-label
535|8|banking-and-saving/object|Green toy mailbox bank|money-box,toy
151|8|banking-and-saving/object|Studded leather-covered money box, on black|money-box,strongbox
23|7|banking-and-saving/drawing|Annotated design for a coin chest|coin-chest,design
518|8.5|banking-and-saving/object|Small painted safe of the Little America post office|safe,antarctica
520|8|banking-and-saving/object|Safe door burned out, showing its wrecked mechanism|safe,fire-damage,security
584|7.5|banking-and-saving/photograph|Crowd watching a safe being opened among ruins|safe,crowd,fire-aftermath
503|6.5|banking-and-saving/object|Canvas bank bag from a mail-truck robbery|bank-bag,crime-evidence
147|7.5|banking-and-saving/document|Freedmen's Savings Bank letter signed by Frederick Douglass|freedmans-bank,letter
130|7.5|banking-and-saving/object|Bronze plaque naming the organisers of the Bank of Finance|plaque,bank
202|8.5|banking-and-saving/document|Handwritten check signed by Benjamin Franklin|check,franklin
218|8.5|banking-and-saving/document|Handwritten check signed by George Washington|check,washington
486|8.5|banking-and-saving/document|Engraved National Bank of the Republic check with vignettes|check,vignette
483|8|banking-and-saving/document|Yellow City Banking Company check, engraved|check,vignette
487|8|banking-and-saving/document|Trenton Banking Company check|check,vignette
485|7.5|banking-and-saving/document|Pair of unissued exchange drafts to a Paris house|draft,foreign-exchange
512|8|banking-and-saving/object|Medal tag of the 1893 Iowa Bankers' Association convention|tag,bankers
315|8|banking-and-saving/print|Franklin's rebus on 'the art of making money plenty'|franklin,thrift,rebus
506|8|banking-and-saving/poster|'Buy Bonds' poster with three riders on camels|poster,savings-bonds
507|8.5|banking-and-saving/poster|Blue and red 'Buy Defense Savings Stamps' poster|poster,savings-stamps,typography
310|9.5|markets-and-exchanges/object|Stock ticker with brass wheel under a glass dome|ticker,telegraph,wall-street
286|9|markets-and-exchanges/object|Brass and wood trading post no. 13 from the New York Stock Exchange floor|trading-post,wall-street
570|9|markets-and-exchanges/drawing|Broker reading ticker tape beside a domed ticker|broker,ticker,new-deal
80|7|markets-and-exchanges/drawing|Mural study of a figure for the telephone and ticker|ticker,telephone,allegory
58|9|markets-and-exchanges/interior-print|Traders in the new London Stock Exchange, hand-coloured aquatint|stock-exchange,london,ackermann,interior
555|8.5|markets-and-exchanges/print|Crowds before the columned exchange in London, etching|stock-exchange,london,crowd
79|9|markets-and-exchanges/print|Etched canyon of towers above the New York Stock Exchange|wall-street,new-york,skyscraper
577|8|markets-and-exchanges/print|Lithograph of the Stock Exchange street with towers|wall-street,new-york,skyscraper
582|9|markets-and-exchanges/print|Looking straight up between Wall Street towers, black and white|wall-street,skyscraper,modernist
564|8.5|markets-and-exchanges/print|Church spire and construction site at No. 1 Wall Street|wall-street,construction
89|8.5|markets-and-exchanges/print|Trinity Church at the end of Wall Street, etching|wall-street,trinity-church
575|7.5|markets-and-exchanges/print|Narrow lane to the old Boston exchange, sepia|stock-exchange,boston
579|9|markets-and-exchanges/print|Tontine building and Wall Street in 1797, coloured lithograph|wall-street,tontine,coffee-house
92|8|markets-and-exchanges/print|Engraved view of the old City Hall on Wall Street|wall-street,architecture
559|8.5|markets-and-exchanges/print|Street crowd before the colonnaded Merchants' Exchange|merchants-exchange,new-york
560|8.5|markets-and-exchanges/print|Domed Merchants' Exchange, New York, lithograph|merchants-exchange,new-york
271|8.5|markets-and-exchanges/print|Exchange building on fire, hand-coloured lithograph|merchants-exchange,fire,crisis
17|7.5|markets-and-exchanges/object|Ornamental metal panel from the Chicago Stock Exchange|stock-exchange,chicago,ornament
20|9|markets-and-exchanges/interior-print|Picture auction at Christie's, hand-coloured aquatint|auction,london,ackermann,interior
45|8.5|markets-and-exchanges/interior-print|State lottery draw in Coopers' Hall, hand-coloured aquatint|lottery,london,ackermann,interior
402|9|markets-and-exchanges/print|Financiers gathered around a table, 'The Kings of Wall Street'|wall-street,group-portrait,gilded-age
557|9|markets-and-exchanges/painting|Golden-lit market crowd outside the walls of Tangier|market,morocco,crowd
556|7.5|markets-and-exchanges/photograph|Sepia view of market day outside Tangier|market,morocco,crowd
552|8.5|markets-and-exchanges/painting|Horseman at a merchant's stall under a wooden awning|market,merchant,india
558|8|markets-and-exchanges/painting|Watercolour market stalls beneath a tall facade in Bruges|market,bruges
547|8|markets-and-exchanges/painting|Watercolour market day below a church in Ghent|market,ghent
108|8|markets-and-exchanges/painting|Whistler watercolour of a flower market in Dieppe|market,whistler,flowers
113|8|markets-and-exchanges/print|Whistler etching of the market square in Bruges|market,whistler,bruges
114|6.5|markets-and-exchanges/photograph|Stereograph of men at a vegetable market stall|market,stereograph
316|7.5|markets-and-exchanges/drawing|War-damaged market place with fountain, 1918|market,france,world-war-i
538|9|securities-and-public-finance/document|Lehigh Coal & Navigation share certificate with rail vignette|share-certificate,vignette,railroad
469|8|securities-and-public-finance/document|Thousand-dollar railroad bond with uncut coupons|bond,coupons,railroad
567|7.5|securities-and-public-finance/document|Blank share of the Salem Iron Factory Company|share-certificate,iron
157|7|securities-and-public-finance/document|1691 share transfer of the Royal African Company with wax seal|share-certificate,slave-trade-history,sensitive-content
572|9|securities-and-public-finance/poster|Liberty in ruins under a red sky, Liberty Loan poster|poster,liberty-bonds,world-war-i
566|8.5|securities-and-public-finance/poster|Shipyard cranes and warship, 'Provide the sinews of war'|poster,liberty-bonds,shipyard,world-war-i
539|8.5|securities-and-public-finance/poster|Smiling pilot on a war bonds and stamps poster|poster,war-bonds,world-war-ii
511|7|securities-and-public-finance/poster|Yellow redemption notice for First Liberty Loan bonds|poster,liberty-bonds,redemption
517|7.5|securities-and-public-finance/photograph|Postcard of long rows of supplies paid for by Liberty Bonds|liberty-bonds,logistics
571|9|securities-and-public-finance/painting|Mercury and seated Cleveland, oval custom-house mural study|commerce,mural,customs,allegory
290|8|securities-and-public-finance/document|Title page of a 1766 pamphlet against taxing the colonies|tax,pamphlet,title-page
277|6|securities-and-public-finance/document|Faded handwritten memorandum about taxes|tax,manuscript,museum-label
155|7.5|securities-and-public-finance/document|1955 Texas poll tax receipt|poll-tax,receipt,voting-rights,sensitive-content
152|7.5|securities-and-public-finance/document|Petition on taxation by John and Paul Cuffe|tax,petition,voting-rights
471|7|securities-and-public-finance/document|Proof of a peddler's special tax stamp with coupons|tax,revenue-stamp
534|7.5|securities-and-public-finance/ephemera|Sheet of tobacco revenue stamp proofs|tax,revenue-stamp
474|8.5|securities-and-public-finance/ephemera|Red 36-dollar stamp with standing figure of Commerce|stamp,commerce,allegory
473|8.5|securities-and-public-finance/ephemera|Imperforate pair of 36-dollar Commerce proofs|stamp,commerce,near-duplicate
490|8.5|securities-and-public-finance/ephemera|Brown Treasury Department stamp with Hamilton's profile|stamp,hamilton,treasury
536|6|securities-and-public-finance/ephemera|Approved proof of the Treasury Department seal|treasury,seal,proof
241|7.5|securities-and-public-finance/photograph|Album page with the Treasury building colonnade|treasury,architecture,scan-target
371|8|securities-and-public-finance/painting|Hayes with eagle, flag and sack of coin, on sound money|sound-money,gold-standard,hayes
370|7.5|securities-and-public-finance/print|Oval portraits of the Greenback-Labor movement|greenback-party,monetary-reform
357|8|securities-and-public-finance/print|Cartoon of politicians as rats raiding the government crib|satire,public-spending
265|8.5|insurance/object|Lead star fire mark on a shield-shaped board|fire-mark,star
298|8.5|insurance/object|Clasped-hands fire mark on a weathered board|fire-mark,hands,mutual
299|8.5|insurance/object|Eagle fire mark on a carved board|fire-mark,eagle
283|8.5|insurance/object|Green-tree fire mark, oval|fire-mark,tree
221|8.5|insurance/object|Fireman blowing a trumpet, cast fire mark|fire-mark,fireman
248|9|insurance/object|Painted hydrant and hose fire mark|fire-mark,hydrant
296|8.5|insurance/object|Bust of William Penn above 'Insured'|fire-mark,penn
234|9|insurance/object|Red and gold fire-engine mark of City Insurance, Cincinnati|fire-mark,fire-engine
252|8.5|insurance/object|Flying angel fire mark of the Guardian company|fire-mark,angel
262|8|insurance/object|Hope with her anchor on an oval fire mark|fire-mark,hope
325|8.5|insurance/object|Steam fire engine on an oval fire mark|fire-mark,fire-engine
281|8|insurance/object|Fireman's helmet on an oval fire mark|fire-mark,helmet
312|9|insurance/object|Smiling sun with policy number, Sun Fire Office|fire-mark,sun,london
303|7|insurance/object|Royal Exchange building on a numbered lead mark|fire-mark,royal-exchange,london
254|8|insurance/object|Crown over clasped hands, Hand-in-Hand Fire Office|fire-mark,hands,crown,london
226|7.5|insurance/object|Standing fireman on a Birmingham fire mark|fire-mark,fireman
231|7.5|insurance/object|Oval Charleston fire mark with allegorical figure|fire-mark,allegory
232|7.5|insurance/object|Oval Charleston mark with winged figure|fire-mark,allegory
225|7.5|insurance/object|Clasped hands on a square Baltimore fire mark|fire-mark,hands,mutual
284|7.5|insurance/object|Clasped hands on a rectangular fire mark|fire-mark,hands,mutual
287|7.5|insurance/object|Scalloped mark with clasped hands, Niagara District|fire-mark,hands,mutual
243|7.5|insurance/object|Eagle on a red oval fire mark|fire-mark,eagle
263|7.5|insurance/object|Shield with raised letters, Insurance Company of Florida|fire-mark,lettering
273|7.5|insurance/object|Crossed-log diamond of the Lumbermen's company|fire-mark,logs
256|7.5|insurance/object|Gold-lettered 'Insured Mutual Hartford' oval|fire-mark,lettering,mutual
308|7.5|insurance/object|Scrolled St. Louis Mutual fire mark|fire-mark,lettering,mutual
285|7.5|insurance/object|Round copper mark, New Orleans Mutual|fire-mark,lettering,mutual
257|8|insurance/object|Leather helmet front lettered 'Insurance Patrol 1'|helmet,fire-patrol
496|7.5|insurance/document|Connecticut Mutual life insurance policy with revenue stamp|policy,life-insurance
138|6.5|insurance/document|Printed insurance policy of 1918|policy
117|7|insurance/document|Cover of the Pullman group insurance plan, 1929|group-insurance,employee-benefits
153|7.5|insurance/object|'Unite Buy' button of United Mutual Life|button,life-insurance
125|8.5|accounting-and-measurement/object|Cash register used by The Chicago Defender|cash-register,newspaper
275|8.5|accounting-and-measurement/object|Early cash register patent model with open drawer|cash-register,patent-model
269|8|accounting-and-measurement/object|Dial-type sales register on blue|sales-register,adding-machine
228|8|accounting-and-measurement/object|Wooden keyed adding machine on blue|adding-machine,patent-model
258|7.5|accounting-and-measurement/object|Wooden arithmometer patent model on green|adding-machine,patent-model
224|8|accounting-and-measurement/object|Brass arithmometer on dark blue|adding-machine,brass
223|9|accounting-and-measurement/object|Balance scale with hanging pans on a wooden drawer base|balance,scales
509|8.5|accounting-and-measurement/object|Brass coin scale, on black|coin-scale,brass
526|8|accounting-and-measurement/object|Black enamelled money order machine|money-order,machine
521|7.5|accounting-and-measurement/object|Hanging quadrant letter scale, on black|scale,postal
42|8|accounting-and-measurement/document|Open handwritten account book with columns, 1780s|ledger,account-book
513|8|accounting-and-measurement/document|Post Office ledger page from Franklin's accounts|ledger,franklin
404|7|accounting-and-measurement/object|Worn leather ledger cover, on black|ledger,binding
514|7.5|accounting-and-measurement/object|Marbled ledger with handwritten label|ledger,binding
146|7|accounting-and-measurement/document|1782 ledger of soldiers' supply costs|ledger,revolutionary-war
253|6.5|accounting-and-measurement/document|Commission merchants' billhead with handwritten account|billhead,merchant
542|7.5|accounting-and-measurement/document|Dense printed tariff table of 1821|tariff-table,typography
83|8.5|trade-and-industry/print|Title page of a book on foreign exchange with a merchant ship|foreign-exchange,ship,title-page
78|8|trade-and-industry/print|Hand-coloured allegory of the opening of trade|commerce,ship,allegory
12|8.5|trade-and-industry/interior-print|Officials meeting in the Board of Trade, hand-coloured aquatint|board-of-trade,london,ackermann,meeting,interior
16|8|trade-and-industry/print|Rococo cartouche with figures of naval commerce, empty centre|cartouche,frame,commerce
15|7.5|trade-and-industry/print|Ornamental frame decorated for commerce, empty centre|cartouche,frame,commerce
40|8|trade-and-industry/drawing|Pediment design for Industry and Commerce|allegory,industry,architecture
576|8|trade-and-industry/painting|Three lunettes of the Forge, Commerce and Education|mural,commerce,industry
43|8.5|trade-and-industry/textile|Red toile with fishing and maritime trade scenes|toile,shipping,pattern
583|9|trade-and-industry/print|Forest of masts at a New York wharf, coloured engraving|shipping,port,new-york
109|8.5|trade-and-industry/print|Whistler etching of Free Trade Wharf on the Thames|shipping,port,london,whistler
95|7|trade-and-industry/drawing|Crowded sketch of the Wall Street ferry landing|ferry,port,new-york
565|8.5|trade-and-industry/print|Harbour cranes and pilings, etching|harbour,crane
568|8.5|trade-and-industry/print|Homer engraving of shipbuilding at Gloucester|shipbuilding,homer,labour
562|9|trade-and-industry/print|Homer engraving of mill workers at bell-time|factory,homer,labour,crowd
75|8.5|trade-and-industry/drawing|Workers inside an eighteenth-century textile factory|factory,textile,labour,interior
65|7.5|trade-and-industry/drawing|View of a textile printing works with drying cloth|factory,textile
93|8|trade-and-industry/print|Small engraved vignette of a smoking factory|factory,vignette
94|8|trade-and-industry/print|Engraved vignette of factories at a port|factory,port,vignette
86|8|trade-and-industry/ephemera|New York clothier's trade card with shopfront|trade-card,shop
33|8|trade-and-industry/ephemera|Neoclassical Paris engraver's trade card|trade-card,ornament
60|8.5|trade-and-industry/ephemera|Rococo card with a coat hanging at centre|trade-card,ornament,tailor
104|8.5|trade-and-industry/painting|Cloth merchant holding up a length of fabric|merchant,textile,japan
59|8|trade-and-industry/drawing|Group playing for money by a wall, watercolour|gambling,game,money
18|8|trade-and-industry/print|Duerer woodcut of Christ driving out the money changers|money-changers,durer,religious
19|9|trade-and-industry/print|Rembrandt etching of Christ driving the money-changers from the Temple|money-changers,rembrandt,religious
544|8.5|trade-and-industry/sculpture|Trial scene from The Merchant of Venice, plaster group|merchant-of-venice,contract,shakespeare
335|8.5|treasury-secretaries/portrait-painting|Gallatin in dark coat against a red ground|gallatin
339|9|treasury-secretaries/portrait-drawing|Pastel profile of Alexander Hamilton on blue|hamilton,founder
340|8.5|treasury-secretaries/portrait-print|Dark mezzotint-style portrait of Alexander Hamilton|hamilton,founder
342|8|treasury-secretaries/portrait-print|Round profile of Alexander James Dallas|dallas
397|8.5|treasury-secretaries/portrait-bust|Marble bust of John Sherman|sherman
361|8.5|treasury-secretaries/portrait-painting|Benjamin Helm Bristow, half length|bristow
409|8.5|treasury-secretaries/portrait-painting|Louis McLane seated in a dark coat|mclane
427|8|treasury-secretaries/portrait-painting|Richard Rush, half length, dark ground|rush
432|8.5|treasury-secretaries/portrait-painting|Salmon P. Chase against a green ground|chase
463|8.5|treasury-secretaries/portrait-painting|William Morris Meredith on dark red|meredith
464|8.5|treasury-secretaries/portrait-painting|Oval portrait of William Pitt Fessenden|fessenden
406|8|treasury-secretaries/portrait-print|Lithograph of Levi Woodbury|woodbury
408|8|treasury-secretaries/portrait-drawing|Sepia wash portrait of Levi Woodbury|woodbury
390|8|treasury-secretaries/portrait-print|Lithograph of John Canfield Spencer|spencer
378|8|treasury-secretaries/portrait-print|Lithograph of Howell Cobb|cobb
457|8|treasury-secretaries/portrait-print|Engraving of William Harris Crawford|crawford
458|8.5|treasury-secretaries/portrait-drawing|Charcoal portrait of William Hartman Woodin|woodin,new-deal
379|7.5|treasury-secretaries/portrait-photograph|Glass-negative portrait of Hugh McCulloch|mcculloch
467|8.5|financiers-and-merchants/portrait-painting|William Wilson Corcoran, white-haired, in black|banker,corcoran
366|8.5|financiers-and-merchants/portrait-painting|George Peabody standing by a desk of papers|banker,peabody
394|8.5|financiers-and-merchants/portrait-painting|John Jacob Astor, seated half length|merchant,astor
348|8.5|financiers-and-merchants/portrait-painting|Cornelius Vanderbilt before a red curtain|shipping,vanderbilt
349|7.5|financiers-and-merchants/portrait-photograph|Cabinet card of Cornelius Vanderbilt|railroad,vanderbilt
347|7.5|financiers-and-merchants/portrait-painting|Collis Huntington in hat, deep shadow|railroad,huntington
352|8.5|financiers-and-merchants/portrait-painting|Daniel Embury before an evening landscape|banker,embury
388|8.5|financiers-and-merchants/portrait-painting|Oval portrait of James J. Hill|railroad,hill
386|8|financiers-and-merchants/portrait-print|Etched head of James J. Hill|railroad,hill
439|8|financiers-and-merchants/portrait-painting|Sidney Dillon seated with a dog|railroad,dillon
405|8.5|financiers-and-merchants/portrait-painting|Levi Parsons Morton, full figure, hand on hip|banker,morton
415|9|financiers-and-merchants/portrait-painting|Nelson Aldrich standing, linked with central-bank reform|banking-reform,aldrich
416|8.5|financiers-and-merchants/portrait-drawing|Coloured drawing of Nicholas Biddle before a red curtain|bank-of-the-united-states,biddle
417|8.5|financiers-and-merchants/portrait-bust|White bust of Nicholas Biddle|bank-of-the-united-states,biddle
373|8.5|financiers-and-merchants/portrait-sculpture|Bronze statuette of Henry Baldwin Hyde|insurance,hyde
414|8|financiers-and-merchants/portrait-bust|Bust of Nathaniel Bowditch, mathematician and insurance executive|insurance,bowditch
350|8.5|financiers-and-merchants/portrait-drawing|Charcoal portrait of Cyrus Eaton|industrialist,eaton
356|8.5|financiers-and-merchants/portrait-drawing|Charcoal portrait of Eugene Meyer|central-banking,meyer
413|8.5|financiers-and-merchants/portrait-drawing|Charcoal portrait of Myron Taylor|industrialist,taylor
360|8|financiers-and-merchants/portrait-photograph|Profile photograph of Frank Vanderlip|banker,vanderlip
383|8.5|financiers-and-merchants/portrait-photograph|James Cash Penney seated with folded hands|retail,penney
385|7.5|financiers-and-merchants/portrait-photograph|Cabinet card of James Fisk|speculator,fisk
459|7.5|financiers-and-merchants/portrait-photograph|Cabinet card of William H. Vanderbilt|railroad,vanderbilt
461|9|financiers-and-merchants/print|Puck cover of Vanderbilt, 'The public be damned'|satire,vanderbilt,monopoly
336|7.5|financiers-and-merchants/portrait-print|Paired portraits of William H. Vanderbilt and Jay Gould|vanderbilt,gould
375|8|financiers-and-merchants/portrait-print|Dark portrait of Henry Huttleston Rogers|oil,rogers
374|8|financiers-and-merchants/portrait-print|Zorn etching of Henry Marquand among his ceramics|banker,marquand
410|8|financiers-and-merchants/portrait-print|Portrait of Marcus Hanna|industrialist,hanna
441|8|financiers-and-merchants/portrait-print|Lithograph of Stephen Girard|banker,girard
442|8|financiers-and-merchants/portrait-print|Engraving of the Stephen Girard statue|banker,girard
382|7.5|financiers-and-merchants/portrait-print|Faint etched portrait of Jacob Schiff|banker,schiff
346|8|financiers-and-merchants/portrait-print|Round profile of Christopher Champlin|banker,merchant
358|8|financiers-and-merchants/portrait-print|Round profile of Felix de Boisgerard|bank-director
389|8|financiers-and-merchants/portrait-print|Round profile of John Hubner|merchant,bank-director
393|8|financiers-and-merchants/portrait-print|Round profile of John Hollins|merchant,banker
391|7.5|financiers-and-merchants/portrait-silhouette|Two cut silhouettes in conversation|banker,silhouette
368|7.5|financiers-and-merchants/portrait-silhouette|Two standing cut silhouettes, a merchant and a broker|merchant,broker,silhouette
396|7.5|financiers-and-merchants/portrait-silhouette|Cut silhouette of a banker holding a paper|banker,silhouette
"""
UNIT={"NPG":"National Portrait Gallery","CHNDM":"Cooper Hewitt, Smithsonian Design Museum","SAAM":"Smithsonian American Art Museum","NMAAHC":"National Museum of African American History and Culture",
 "NPM":"National Postal Museum","NMAA":"National Museum of Asian Art","NMAH":"National Museum of American History"}
def slug(s): return re.sub(r"[^A-Za-z0-9]+","_",s).strip("_")[:44].strip("_")
def maker(c,title):
    for n in c["names"]:
        n=re.sub(r",? *\(?(born|active|ca?\.)? *(\d{1,2} \w{3} )?\d{4}.*$","",re.sub(r"<[^>]+>","",n)).strip(" ,")
        if n and n.lower() not in title.lower(): return n
    return "Unidentified maker"
have={json.loads(l)["file"] for l in open(A+"/manifest.jsonl")}; n=0; seen=set()
with open(A+"/manifest.jsonl","a") as M, open(A+"/annotations.jsonl","a") as N:
    for line in PICKS.strip().splitlines():
        p=line.split("|"); k,score,cls,feat,tags=p[:5]; c=I[k]; theme,form=cls.split("/")
        assert k not in seen,k; seen.add(k)
        title=p[5] if len(p)>5 else re.sub(r"\s+"," ",re.sub(r"<[^>]+>","",c["title"])).strip()
        if title.lower() in("coin","bank","bank note","market scene"): title=feat[:70]
        tags=tags.split(",")
        rel=f"finance/{theme}/si_{c['unit'].lower()}_{slug(c['id'])[-10:]}_{slug(title)}.jpg"
        if rel in have: continue
        os.makedirs(os.path.dirname(f"{A}/{rel}"),exist_ok=True); shutil.copyfile(f"{D}/{int(k):03d}.jpg",f"{A}/{rel}")
        data=open(f"{A}/{rel}","rb").read(); w,h=Image.open(f"{A}/{rel}").size; u=UNIT[c["unit"]]
        M.write(json.dumps({"file":rel,"group":"finance","subject":theme,"title":title,"source_page":c["url"] or "https://www.si.edu/openaccess","source_file":c["img"],"license":"CC0 1.0",
            "license_url":"https://creativecommons.org/publicdomain/zero/1.0/","author":maker(c,title),"credit":u,"description":title[:300],"orig_width":c["orig_width"],"orig_height":c["orig_height"],
            "width":w,"height":h,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"category":"Smithsonian, "+u,"source":"Smithsonian Open Access","date_text":(c["date"] or [""])[0],"object_id":c["id"]},ensure_ascii=False)+"\n")
        N.write(json.dumps({"file":rel,"score":float(score),"class":"finance/"+cls,"subject":title[:140],"features":feat,"tags":tags+["relevance:core"]},ensure_ascii=False)+"\n")
        have.add(rel); n+=1
print("added",n)
