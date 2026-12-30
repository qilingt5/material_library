"""Original artwork for the "Outline of National History" collection -> assets/guoshi_kit/ (SVG with WebP exports; no found images, no portrait of Qian Mu, no text copied from his book).
usage: guoshi_kit.py fontcache [type ...]"""
import json, os, shutil, collections
from guoshi_things import *
from detective_kit import anim, motion
from myths_kit import once
from perspectives_kit import share
from sisyphus_kit import svg
from china_kit import pframe, sector, fade_, tiled, wrap9, disc, turn, slug, blossom, CR,HE,CQ,WI,NA,IN,TS,TE,RE,DI,TR,GR,EX
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"assets/guoshi_kit"); LV,FR,IE="leadership-and-vision","freedom-and-ambition","integrity-and-ethics"
VAL=[[TS,LV],[WI,FR],[WI,TS],[RE,IE],[FR,IN],[IE,LV],[DI,WI],[EX,TR]]                                               # culture values, one row for each of the eight parts
ACC=[p[13] for p in PARTS]
def lines(s,n): # break Chinese at n characters, without a full stop or comma at the head of a line
    L=[]; 
    while s:
        k=n
        if len(s)>k and s[k] in "，。；、」）？：": k+=1
        L.append(s[:k]); s=s[k:]
    return L
def ewrap(s,n):
    L=[""]
    for w in s.split(): 
        if len(L[-1])+len(w)+1>n: L.append("")
        L[-1]=(L[-1]+" "+w).strip()
    return L
# =============== idea cards: what he held, and what others answer ===============
IDEAS=[("feudal","封建","What does “feudal” mean?",0,lambda: OBJ[0][4](),"封建指的是西周的分封。秦以後由朝廷派官治理，不該再叫封建社會。","Feudal order meant the Zhou grants of land. After Qin, appointed officials ruled, so the name no longer fits.","馬克思主義史學著眼於地主與佃農的關係，把秦以後也叫封建社會。","Marxist historians look at landlord and tenant, and use the word for the centuries after Qin as well.",[TS,DI]),
("scholar-government","士人政府","Government by scholars",2,lambda: em(SC(2),500,520,0.98),"漢武帝以後，受過教育的士人逐漸組成政府，皇帝並不是獨自統治。","From Emperor Wu of Han on, educated men came to staff the government; the emperor did not rule alone.","張君勱、徐復觀反駁：這些制度終究約束不了皇權。","Zhang Junmai and Xu Fuguan answered that such institutions never truly bound the throne.",[LV,DI]),
("great-clans","門第","The great clans",3,lambda: em(SC(3),500,520,0.98),"魏晉南北朝的大族，他稱為「變相的封建勢力」。","He calls the great families of this age “a feudal power in disguise”.","譚凱認為大族一直延續到晚唐，八八〇年代的戰亂才摧毀他們。","Nicolas Tackett argues that they lasted into the late Tang and fell in the violence of the 880s.",[HE,RE]),
("examinations","科舉","The examinations",4,lambda: em(OBJ[18][4](),500,500,0.84),"考試讓政府向民間開放；考試與銓選是支撐政府的兩根柱子。","Examinations opened government to society. Testing and regular appointment were its two pillars.","名義上開放，實際並非人人能考。何炳棣與艾爾曼對流動程度看法不同。","Open in theory, less so in practice. Ho Ping-ti and Benjamin Elman differ on how much it moved people up.",[FR,DI]),
("north-to-south","由北向南","From north to south",6,lambda: OBJ[24][4](),"書中用上、中、下三章，談經濟與文化由北向南的轉移。","Three chapters trace the shift of economy and culture from north to south.","登記人口裡，南方在六〇九年約占四分之一，一〇八〇年約占五成四。","Of the registered population, the south held about a quarter in 609 and about 54 per cent in 1080.",[TR,GR]),
("warmth-and-respect","溫情與敬意","Warmth and respect",7,lambda: OBJ[31][4](),"讀本國的歷史，要帶著「溫情與敬意」，不要只把它看成負擔。","Read the past of your own country with “warmth and respect”, not only as a burden.","敬意之外還要證據。郭齊勇提醒，今天讀這本書要走出漢族中心的眼光。","Respect still needs evidence. Guo Qiyong adds that readers today should step outside a Han-centred view.",[HE,DI])]
def idea(i):
    k,zh,en,p,fn,q1,e1,q2,e2,_=IDEAS[i]; ac=ACC[p]; b=rect(0,0,1200,1200,PAPER)+speckle(1200,1200,i*5+90,170,["#8a6b3c","#5d4527"],(0.8,2.6),(0.06,0.24))+line("M24 24H1176V1176H24Z",5)+line("M36 36H1164V1164H36Z",2)
    b+=rect(60,60,1080,520,mix(ac,PAPER,0.72))+clip("M60 60H1140V580H60Z","".join(circle(600,330,r,"none",1,f'stroke="{ac}" stroke-width="2.4" stroke-opacity="0.35"') for r in range(270,760,46))+circle(600,330,236,PAPER,1,f'stroke="{INK}" stroke-width="5"')+circle(600,330,224,"none",1,f'stroke="{ac}" stroke-width="2.4"')+em(fn(),600,330,0.4))+line("M60 60H1140V580H60Z",6)+band_(p,60,588,1080,26,ac)+line("M60 588H1140V614H60Z",3.5)
    b+=text(zh,"ming",88,600,722,INK,0.12,maxw=900)+text(en,"felli",40,600,774,ac,0.01)
    for x,h,he,q,e,c in((78,"錢穆說","Qian Mu’s view",q1,e1,ac),(612,"別人說","Others answer",q2,e2,INDL)): b+=shp(rr(x,806,510,346,3),mix(PAPER,"#ffffff",0.45),3.4)+shp(rr(x,806,510,48,3),c,3.4)+text(h,"ming",28,x+20,841,PAPER,0.1,"start")+text(he,"felli",27,x+490,840,PAPER,0,"end")+"".join(text(t,"kai",31,x+22,898+j*42,INK,0.02,"start") for j,t in enumerate(lines(q,14)))+"".join(text(t,"felli",27,x+22,(898+42*len(lines(q,14))+4)+j*32,"#4a3d34",0,"start") for j,t in enumerate(ewrap(e,41)))
    return b
# =============== three turns of government ===============
def c_turns():
    w,h=1600,1100; b=pframe(w,h,41)+text("政府的三次轉變","ming",84,800,150,INK,0.12)+text("Three turns in the making of government, as the book’s introduction tells it","felli",38,800,204,CIND,0.01)
    L=[("封建","feudal lords","統一的郡縣政府","one government of commanderies","秦漢","Qin–Han",0,lambda: em(SC(0),0,0,0.36),lambda: em(que_(),0,0,0.36)),("宗室、外戚、軍人","kin, in-laws and soldiers","士人政府","government by scholars","漢武帝以後","after Emperor Wu of Han",2,lambda: soldier(),lambda: em(SC(2),0,0,0.36)),("門第","great clans","科舉","open examinations","隋唐","Sui–Tang",4,lambda: em(SC(3),0,0,0.36),lambda: em(SC(4),0,0,0.36))]
    for i,(a,ae,c,ce,t,te,p,f1,f2) in enumerate(L):
        x=80+i*492; ac=ACC[p]; b+=shp(rr(x,250,456,740,4),mix(ac,PAPER,0.8),4)+shp(rr(x,250,456,62,4),ac,4)+text(f"{NUM[i]}　{t}","ming",32,x+228,293,PAPER,0.08)
        b+=circle(x+118,500,104,mix(PAPER,"#8d938f",0.25),1,f'stroke="{INK}" stroke-width="3.4" stroke-dasharray="9 8"')+g(g(f1(),"translate(0 0) scale(0.56)"),f"translate({x+118} 500)",'opacity="0.75"')+circle(x+328,500,110,PAPER,1,f'stroke="{INK}" stroke-width="4"')+g(f2(),f"translate({x+328} 500) scale(0.62)")+line(f"M{x+206} 590C{x+220} 616 {x+240} 620 {x+262} 606",5,ac)+shp(f"M{x+274} 598l-22 -4l10 22Z",ac,2)
        b+=text(a,"kai",34,x+228,690,"#6b5b4a",0.04,maxw=430)+text(ae,"felli",28,x+228,728,"#6b5b4a",0,maxw=430)+line(f"M{x+228} 748V790M{x+214} 776L{x+228} 792L{x+242} 776",4,ac)+text(c,"ming",40,x+228,850,INK,0.04,maxw=430)+text(ce,"felli",31,x+228,894,ac,0,maxw=430)+text(te,"felli",26,x+228,956,"#6b5b4a",0,maxw=430)
    return b+text("依《國史大綱》引論的綱要改寫，圖為原創","kai",27,800,1036,"#6b5b4a",0.04)
def que_(): return big(que(0,0,1),500,900,2.55,0.8)
def soldier(): return em(per(500,955,860,"cage",garb="short",top="#8e2a22",bottom=HEMP,trim=GAM,beard=True,sash="#2a2223",h1=(18,-66),h2=(-8,-54),p1=(10,0),p2=(-10,0),mid=o_("M-9 -80L9 -79L10 -50L-10 -50Z",IRON,0.9)+"".join(path(f"M-9 {y}H9",stroke="#a9aeb0",w=0.7) for y in(-74,-68,-62,-56)),front=line("M20 -112V0",2.6,INK)+line("M20 -112V0",1.4,WDL)+o_("M16 -110L20 -126L24 -110Z","#c7ccc6",0.8)),0,0,0.36)
# =============== where people lived: north and south ===============
CN,CS="#b5673a","#2f6f9f"                                                                                          # checked with the palette validator on PAPER
SHARE=[(609,"隋","Sui",25,"約四分之一","about a quarter"),(742,"唐","Tang",40,"約四成","about 40 per cent"),(1080,"北宋","Northern Song",54,"約五成四","about 54 per cent")]
def c_south():
    w,h=1600,1100; b=pframe(w,h,43)+text("重心南移","ming",92,100,166,INK,0.12,"start")+text("Registered population, north and south","felli",42,100,222,CIND,0.01,"start"); y0,H=310,520
    b+="".join(line(f"M150 {f(y0+H*(1-q/100))}H1030",1.6,INK,0.22)+text(f"{q}%","body",24,138,y0+H*(1-q/100)+8,"#6b5b4a",0,"end") for q in(0,50,100))
    for i,(yr,d,de,s,z,e) in enumerate(SHARE):
        x=190+i*290; ys=y0+H*(1-s/100); b+=path(f"M{x} {f(ys-2)}V{y0+5}Q{x} {y0} {x+5} {y0}H{x+215}Q{x+220} {y0} {x+220} {y0+5}V{f(ys-2)}Z",CN)+path(f"M{x} {f(ys+2)}H{x+220}V{y0+H}H{x}Z",CS)+text("北","ming",40,x+110,y0+56,PAPER)+text("南","ming",40,x+110,ys+62,PAPER)+text(z,"kai",30,x+110,ys+104,PAPER)
        b+=text(str(yr),"body",38,x+110,y0+H+52,INK)+text(f"{d}　{de}","kai",26,x+110,y0+H+88,"#6b5b4a",0,maxw=260)
    X=1100; b+=shp(rr(X,300,410,580,4),mix(PAPER,"#ffffff",0.4),4)+clip(rr(X+14,314,392,330,2),rect(X,300,420,360,"#e8d9b0")+path(f"M{X+300} 300C{X+290} 380 {X+340} 420 {X+330} 470S{X+360} 560 {X+330} 660H{X+430}V300Z","#a9c6d0",INK,3)+path(f"M{X} 400C{X+60} 360 {X+90} 350 {X+130} 390S{X+170} 350 {X+200} 400S{X+260} 440 {X+304} 380",stroke=INK,w=13)+path(f"M{X} 400C{X+60} 360 {X+90} 350 {X+130} 390S{X+170} 350 {X+200} 400S{X+260} 440 {X+304} 380",stroke=GAM,w=8)+path(f"M{X} 540C{X+70} 580 {X+110} 500 {X+170} 530S{X+250} 552 {X+346} 476",stroke=INK,w=13)+path(f"M{X} 540C{X+70} 580 {X+110} 500 {X+170} 530S{X+250} 552 {X+346} 476",stroke=AZL,w=8)+text("黃河","kai",28,X+84,352,INK)+text("長江","kai",28,X+84,512,INK)+text("北","ming",60,X+190,474,CN)+text("南","ming",60,X+210,628,CS))+line(rr(X+14,314,392,330,2),3.4)
    b+="".join(text(t,"kai",26,X+24,694+j*36,INK,0,"start") for j,t in enumerate(("示意圖，不按比例。","《國史大綱》第三十八至四十章","談的就是這次轉移。")))+"".join(text(t,"felli",25,X+24,808+j*30,"#4a3d34",0,"start") for j,t in enumerate(("Sketch map, not to scale. Chapters","38 to 40 of the book follow this shift.")))
    return b+text("數字是官府登記的人口比重，不等於實際人口；各家劃分南北的界線也不同。","kai",27,100,984,"#6b5b4a",0.01,"start")+text("Shares of registered, not actual, population. Scholars draw the north–south line in different places.","felli",27,100,1022,"#6b5b4a",0,"start")
# =============== posters ===============
def q_parts():
    w,h=1600,2650; b=pframe(w,h,51)+text("八編國史","ming",150,800,214,INK,0.14)+text("Eight parts, from the Zhou kings to the treaty ports","felli",50,800,284,CIND,0.02)
    for i,p in enumerate(PARTS): x,y=90+(i%2)*726,340+(i//2)*556; s=694/W0; hh=472; b+=g(clip(f"M0 0H{W0}V{hh/s:.0f}H0Z",g(p[12](),f"translate(0 {(-70,-90,-80,-80,-50,-70,-60,-100)[i]})")),f"translate({x} {y}) scale({s:.4f})")+line(f"M{x} {y}h694v{hh}h-694Z",5)+shp(rr(x,y+hh,694,56,0),p[13],5)+text(f"{NUM[i]}　{p[1]}","ming",30,x+20,y+hh+38,PAPER,0.06,"start")+text(p[4],"ming",30,x+674,y+hh+38,PAPER,0.1,"end")
    return b+keyband(90,2574,1420,26,CIND,PAPER)
def q_line():
    w,h=1600,2380; b=pframe(w,h,53)+text("三千五百年一條線","ming",112,800,200,INK,0.08)+text("Thirty-five centuries on one line: each part as tall as it was long","felli",46,800,266,CIND,0.01)
    SP=[(-1600,-771),(-770,-221),(-221,220),(220,589),(581,960),(960,1279),(1271,1644),(1644,1912)]; TH=[("王與諸侯分治土地","Kings and lords share the land"),("貴族的學問散到民間","Learning passes from nobles to the people"),("郡縣、太學、統一的政府","Commanderies, an academy, one government"),("南北分立，門第與佛寺","North and south divide; clans and monasteries"),("科舉與開放的都城","Examinations and an open capital"),("士大夫的自覺","Scholars find their calling"),("運河、書院與內閣","Canal, academies, grand secretaries"),("帝國的頂點與海上的衝擊","The empire at its height, then the shock from the sea")]
    IC=[(0,1),(4,6),(8,9),(12,15),(16,18),(20,22),(24,27),(28,30)]; y=330.0; k=1830/sum(b_-a for a,b_ in SP); yr=lambda v,o=0: f"前{-v}" if v<0 else ("後" if o else "")+str(v)
    for i,(a,b_) in enumerate(SP):
        H=(b_-a)*k; ac=ACC[i]; b+=rect(90,y,1420,H-4,mix(ac,PAPER,0.8))+rect(90,y,230,H-4,ac)+line(f"M90 {f(y)}H1510V{f(y+H-4)}H90Z",3.6)+text(PARTS[i][1],"ming",44 if len(PARTS[i][1])<5 else 38,205,y+H/2+2+(9 if H<150 else 0),PAPER,0.04,maxw=206)+text(NUM[i],"ming",26,205,y+H/2-(46 if H>150 else 32),PAPER)+text(("約" if i==0 else "")+yr(a)+"–"+yr(b_,a<0),"mingr",25,205,y+H/2+(44 if H>150 else 48),PAPER,0,maxw=210)
        s=min(0.18,(H-20)/1000); b+="".join(em(OBJ[j][4](),430+q*180,y+H/2,s) for q,j in enumerate(IC[i]))+text(TH[i][0],"ming",38,740,y+H/2,INK,0.05,"start",maxw=740)+text(TH[i][1],"felli",32,740,y+H/2+42,ac,0,"start",maxw=740); y+=H
    return b+text("高度依年數比例；元與南宋、隋與南朝陳各有幾年重疊。年代為通行說法，商的起點為約數。","kai",28,800,2240,"#6b5b4a",0.02)+keyband(90,2296,1420,26,CIND,PAPER)
def q_shi():
    w,h=2400,1240; b=pframe(w,h,57)+text("士的八個時代","ming",112,1200,186,INK,0.14)+text("The scholar in eight ages: one calling, eight ways of life","felli",50,1200,250,CIND,0.01); x0,W=70,2260/8
    for i,(k,z,e,l,le) in enumerate(SCH):
        x=x0+i*W; ac=ACC[i]; b+=clip(rr(x+8,300,W-16,560,0),rect(x,300,W,560,mix(ac,PAPER,0.68))+path(ell(x+W/2,560,122,122),mix(ac,PAPER,0.88),INK,2.4)+rect(x,800,W,60,mix(ac,PAPER,0.35))+line(f"M{x} 800H{x+W}",3.4)+(em(SC(i),x+W/2-(29,0,46,62,23,0,38,46)[i],604,0.46)))+line(rr(x+8,300,W-16,560,0),5)+band_(i,x+8,866,W-16,22,ac)+line(f"M{f(x+8)} 866H{f(x+W-8)}V888H{f(x+8)}Z",3)
        b+=text(z,"ming",38,x+W/2,944,INK,0.04,maxw=W-20)+text(e,"felli",27,x+W/2,980,ac,0,maxw=W-16)+"".join(text(t,"kai",25,x+W/2,1024+j*34,"#4a3d34",0) for j,t in enumerate(lines(l,10)))+text(PARTS[i][1],"mingr",24,x+W/2,1144,"#6b5b4a",0.06)
    return b+"".join(shp(f"M{f(x0+i*W-10)} 564l22 16l-22 16Z",CIN,3) for i in range(1,8))+keyband(78,1172,2244,24,CIND,PAPER)
# =============== scenes: desktop keeps the left quiet, mobile keeps the bottom quiet ===============
def s_study(w,h,D,anim_=False): # the empty temple room near Yiliang where the book was written; no person
    ax=w-1080 if D else 0; gy=800 if D else 1080; wl="#7d6a58"; b=rect(0,0,w,h,wl)+speckle(w,gy,6,320,["#5d4a40","#a8937e"],(1,3.4),(0.08,0.3))+beam(f"M-20 {60}H{w+20}",40,"#4f382b")+beam(f"M{ax+20} 60V{gy}M{ax+1040} 60V{gy}",30,"#4f382b")
    X,Y,WW,HH=ax+110,150,560,400; T=24; sm=lambda: g(rect(-6,-30,60,26,"#25262c")+rect(30,-46,24,18,"#25262c")+rect(-2,-52,9,24,"#25262c")+"".join(rect(-74-q*70,-34,62,30,("#8e2a22","#38695a","#8e2a22")[q])+"".join(rect(-68-q*70+z*19,-28,11,11,"#f3d99a") for z in range(3)) for q in range(3))+"".join(circle(z,-3,5,"#15161a") for z in range(-206,50,16)),"")
    tr=(f'<g>{motion([(X-60,Y+306),(X+WW+260,Y+306)],T)}{sm()}</g>' if anim_ else g(sm(),f"translate({X+420} {Y+306})"))
    b+=clip(f"M{X} {Y}H{X+WW}V{Y+HH}H{X}Z",g(sky(WW+20,HH,[(0,"#141d38",1),(1,"#46557c",1)])+stars(WW,220,60,8)+moon(430,90,32)+path(hills(WW,210,90,5,5),"#2f3f5c",INK,2.4)+path(hills(WW,290,40,8,7),"#24344a",INK,2.4),f"translate({X} {Y})")+rect(X,Y+306,WW,8,"#15161a")+"".join(rect(X+z,Y+310,6,30,"#15161a") for z in range(0,WW,46))+tr+path(f"M{X-10} {Y+340}q160 -26 300 0t300 0V{Y+HH+10}H{X-10}Z","#1c2a36",INK,2.4)+g(roof(0,0,150,44,10,22,14,mix(TIL,"#141d38",0.4),ridge=8,ln=3)+rect(10,0,130,60,"#3a2c30")+rect(56,14,30,34,"#e8b765"),f"translate({X+40} {Y+350})")+bamboo(X+470,Y+HH+10,260,3,4,"#3d5a4a",gap=26,w=9))
    b+="".join(line(d,16,INK)+line(d,10,WD) for d in(f"M{X} {Y}V{Y+HH}M{X+WW/2} {Y}V{Y+HH}M{X+WW} {Y}V{Y+HH}",f"M{X-8} {Y}H{X+WW+8}M{X-8} {Y+HH}H{X+WW+8}M{X} {Y+110}H{X+WW}"))
    b+=shp(rr(ax+740,250,250,330,2),"#4f382b",5)+"".join(rect(ax+752,262+r*106,226,92,"#2f211c")+"".join(bookflat(ax+762+i*72,350+r*106,58,4+(i*3+r)%4,i+r*3) for i in range(3)) for r in range(3))
    b+=rect(-10,gy,w+20,h-gy,"#5a4436")+"".join(line(f"M-10 {gy+q}H{w+10}",2.6,"#3d2c23",0.7) for q in(50,120,210,330)); lx=ax+500; ly=gy-150
    lampg=glow(lx,ly-40,620,"#ffb95a",0.72)+glow(lx,ly-40,230,"#ffe0a0",0.7); b+=(f'<g>{anim("opacity",["0.86","1","0.8","0.96","0.88","1","0.86"],3)}{lampg}</g>' if anim_ else lampg)
    b+=tbl(ax+170,gy+66,720,216,"#7a4a32"); ty=gy-150
    b+=g("".join(shp(rr(-66+((i*37)%9)-4,-(i+1)*7,132,7,0),("#f5ecda","#e9dfc6")[i%2],1.8) for i in range(17))+shp("M-62 -119L64 -125L70 -119L-58 -112Z",WH,2)+"".join(line(f"M{-44+i*12} -120l3 4",1.6,INK,0.6) for i in range(8)),f"translate({ax+300} {ty})")
    b+=shp(f"M{ax+400} {ty-2}L{ax+440} {ty-22}H{ax+640}L{ax+650} {ty-2}Z",WH,3)+"".join(line(f"M{ax+452+i*17} {ty-18}l-{abs(5-i)*0.6:.1f} 12",2.2,INK,0.7) for i in range(11))+text("引論","kai",15,ax+624,ty-7,CIND)
    b+=g(shp("M-26 0H26L20 -16H-20Z",BRASS,3)+shp("M-20 -16C-34 -30 -34 -52 -14 -58H14C34 -52 34 -30 20 -16Z",BRASS_L,3)+shp("M-12 -58C-26 -82 -20 -106 -10 -128H10C20 -106 26 -82 12 -58Z","#fbe6ae",2.6,INK,0.8)+(f'<g transform="translate(0 -62)"><g><animateTransform attributeName="transform" type="scale" values="1 1;0.92 1.12;1.05 0.94;0.97 1.06;1 1" dur="3s" repeatCount="indefinite"/>{path("M0 0C-9 -8 -8 -22 0 -40C8 -22 9 -8 0 0Z","#f08a2e",INK,1.6)}</g></g>' if anim_ else path("M0 -62C-9 -70 -8 -84 0 -102C8 -84 9 -70 0 -62Z","#f08a2e",INK,1.6)),f"translate({lx+190} {ty})")
    b+=g(em(teapot(),0,0,0.13),f"translate({ax+780} {ty-50})")+shp(f"M{ax+836} {ty-26}h34l-6 26h-22Z",PORC,2.6)+g(shp("M-14 0H14V-20H-14Z","#1f2c52",2.6)+shp("M-8 -20H8V-28H-8Z",IRON,2.4)+line("M4 -26L34 -74",4,INK)+line("M4 -26L34 -74",2,WDL),f"translate({ax+390} {ty})")
    b+=em(official_chair(),ax+460,gy+0,0.36)+shp(f"M{ax+388} {gy-112}C{ax+420} {gy-132} {ax+500} {gy-132} {ax+532} {gy-112}L{ax+540} {gy+10}C{ax+500} {gy+26} {ax+420} {gy+26} {ax+380} {gy+10}Z","#4f6f86",4)+line(f"M{ax+460} {gy-124}V{gy+18}M{ax+420} {gy-116}L{ax+460} {gy-90}L{ax+500} {gy-116}",2.4,INK,0.6)
    b+=g(shp(rr(-74,-86,148,86,6),"#a8653a",4)+line("M-74 -58H74M-46 -86V0M46 -86V0",3,INK,0.7)+path("M-22 -86C-22 -104 22 -104 22 -86",stroke=INK,w=7)+rect(-10,-64,20,14,BRASS),f"translate({ax+960} {gy+96})")
    return b+(fade_(0,0,ax+60,h,"#3a2c24",0.0) if D else fade_(0,h-620,w,620,"#5a4436",0,False))
def s_wall(w,h,D):
    ax=w-1080 if D else 0; gy=760 if D else 1010; b=sky(w,gy,[(0,"#c98a6a",1),(0.5,"#f0c48c",1),(1,"#f8e6bd",1)])+circle(ax+330,gy-330,70,CIN,1,f'stroke="{INK}" stroke-width="4"')+path(hills(w,gy-230,80,6,8),"#c99f7c",INK,2.4)+fogbank(w,gy-210,120,"#fbeecb",0.8,3)+"".join(path(f"M{ax+x} {gy-y}q14 -14 26 0q12 -14 26 0",stroke=INK,w=3.4) for x,y in((520,460),(580,490),(640,452),(700,484)))
    b+=wallrun(ax-(w if D else 30),gy,2*w+60 if D else w+60,190,mix(LOE,"#ffffff",0.06),(w if D else 30)+640,8,False); G=ax+640; b+=rect(G-96,gy-330,192,120,CIND)+"".join(lattice(G-84+i*58,gy-316,50,70,"grid",WDD,"#f3d99a",3,5,cell=14) for i in range(3))+line(f"M{G-96} {gy-212}V{gy-330}H{G+96}V{gy-212}",4)+roof(G-104,gy-328,208,74,30,34,16,TIL,ridge=13,ends="owl")+rect(G-110,gy-214,220,14,WDL)+line(f"M{G-110} {gy-214}h220v14h-220Z",3)
    b+="".join(flag_(ax+x,gy-196,150,c) for x,c in((180,CIN),(330,GAM),(470,AZ),(830,CIN),(980,MAL)))+ground(w,gy,h,"#d9b987","#b38f58",5,110)+"".join(path(f"M{f(G+q*26)} {gy}C{f(G+q*60)} {gy+120} {f(G+q*150-80)} {gy+240} {f(G+q*260-200)} {h}",stroke="#b38f58",w=5,op=0.7) for q in(-1,1))
    b+=chariot(ax+240,gy+190,2.0,crew=g(folk(top=AZD,garb="short",head="topknot",h1=(18,-62),h2=(16,-58),bottom=HEMP),"translate(-14 -42) scale(1.2)"))+"".join(put_(ax+x,gy+y,210,flip=True,top=c,bottom=HEMP,head="cloth",hc=c,h1=(12,-58),front=line("M12 -4V-126",2.4,INK)+line("M12 -4V-126",1.3,WDL)+o_("M8 -124L12 -140L16 -124Z",BRZL,0.7)) for x,y,c in((800,70,CIND),(880,84,MALD),(960,70,CIND)))+"".join(tuft(ax+x,gy+y,1.6,"#a99a58") for x,y in((60,250),(640,270),(1010,240)))
    return b+("" if D else fade_(0,h-520,w,520,"#d9b987",0,False))
def s_river(w,h,D):
    ax=w-1080 if D else 0; gy=770 if D else 1020; b=sky(w,gy-200,[(0,"#5f6f97",1),(0.55,"#dba084",1),(1,"#f6dcae",1)])+circle(ax+470,gy-420,64,CIN,1,f'stroke="{INK}" stroke-width="4"')+path(hills(w,gy-300,60,8,10),"#8d86a0",INK,2.4)+rect(0,gy-250,w,300,"#8a9ab4")+fogbank(w,gy-290,100,"#f7dcb4",0.85,3)+water(w,gy-250,260,7,["#f7dcb4","#a9bccb","#56758f"],210)
    b+=g(junk(0,0,0.8),f"translate({ax+400} {gy-60})")+g(barge(0,0,0.5),f"translate({ax+190} {gy-150})")+g(junk(0,0,0.34),f"translate({ax+610} {gy-190})")+(g(barge(0,0,0.34),f"translate({w*0.24:.0f} {gy-190})") if D else "")
    b+=path(f"M-20 {gy+30}C{w*0.3:.0f} {gy-20} {w*0.5:.0f} {gy+50} {w*0.7:.0f} {gy}S{w} {gy-30} {w+20} {gy}V{h+20}H-20Z","#a9b27c",INK,4)+ground(w,gy+70,h,"#a9b27c","#7f8a55",5,120)+kiosk(ax+800,gy+70,1.7,"#5b5a66","#7a3b2f")+willow(ax+120,gy+90,520,4,"#a9b26a",lean=8)+mat(ax+680,gy+160,250,40)+lowt(ax+740,gy+152,130,30,"#5a2f26")+em(jar_ewer(),ax+770,gy+86,0.09)+em(ear_cup(),ax+836,gy+104,0.05)+"".join(tuft(ax+x,gy+y,1.6,"#8a9a55") for x,y in((60,170),(420,200),(1010,190),(560,150)))
    return b+("" if D else fade_(0,h-560,w,560,"#a9b27c",0,False))
def s_spring(w,h,D):
    ax=w-1080 if D else 0; gy=740 if D else 1000; b=sky(w,gy,[(0,"#7fb6cf",1),(1,"#f8ecd0",1)])+"".join(cloud(x,y,s,WH,INK,2.8) for x,y,s in((w*0.2,150,1.0),(ax+330,220,0.8),(ax+940,130,0.8)))+path(hills(w,gy-150,60,6,9),"#9fb8a8",INK,2.4)+fogbank(w,gy-130,110,WH,0.8,3)+pagoda(ax+600,gy-30,1.0)
    b+="".join(leafy(ax+x,gy-10,s,q,c) for x,s,q,c in((300,190,3,MAL),(410,150,6,MALD),(790,180,5,MAL),(900,150,9,MALD)))+wallrun(-20,gy,w+40,60,"#d9b98a",None,3)+ground(w,gy,h,"#c9d49c","#9cb06b",8,120)+path(f"M{ax+470} {gy}C{ax+440} {gy+110} {ax+330} {gy+190} {ax+150} {h}H{ax+780}C{ax+760} {gy+200} {ax+700} {gy+100} {ax+680} {gy}Z","#e2d0a4",INK,3)
    b+="".join(blob(ax+x,y,rx,ry,"#f3cfc4",i+3,2.6) for i,(x,y,rx,ry) in enumerate(((940,gy-330,130,70),(1040,gy-250,120,70),(850,gy-250,100,54))))+apricot(ax+1010,gy+110,520,7,"#f0b4a8")+g(horse_("#e6dcc8","#5a4a40",saddle=MAL,trap=CIN),f"translate({ax+700} {gy+170}) scale(2.3)")
    b+="".join(peony(ax+x,gy+y,s,c) for x,y,s,c in((60,220,1.7,"#d9604a"),(150,250,1.4,"#e9b8b0"),(240,214,1.2,"#d9604a"),(980,240,1.6,"#e9b8b0"),(1060,206,1.3,"#d9604a")))+"".join(g(path("M0 0C6 -10 18 -8 16 2C12 8 4 6 0 0Z","#f0c0b4",INK,1.4),f"translate({f(rnd(i).uniform(ax,w))} {f(rnd(i+9).uniform(300,gy+200))}) rotate({i*37}) scale(1.4)") for i in range(16))
    return b+("" if D else fade_(0,h-540,w,540,"#c9d49c",0,False))
def s_lake(w,h,D):
    ax=w-1080 if D else 0; gy=720 if D else 980; b=sky(w,gy,[(0,"#28395c",1),(0.6,"#7f8fae",1),(1,"#ecd9b6",1)])+moon(ax+250,220,70)+stars(w,260,50,4)+path(hills(w,gy-120,50,9,10),"#6f829c",INK,2.4)+rect(0,gy-80,w,h,"#7f98ac")+fogbank(w,gy-110,110,"#e9dcc0",0.85,6)+water(w,gy-70,h-gy+80,9,["#efe3c8","#a9bfcb","#56758f"],240)
    b+="".join(rect(ax+250-q,gy-40+i*26,q*2,7,"#f2ead0",3,0.55) for i,q in enumerate((26,50,34,62,40,70,44)))+"".join(path(f"M{ax+x} {y}l-16 -9M{ax+x} {y}l-4 -17M{ax+x} {y}l12 3",stroke=INK,w=3.4) for x,y in((420,300),(456,284),(492,270),(528,286),(564,304),(600,322)))
    b+=path(f"M{ax+420} {gy+130}C{ax+470} {gy+20} {ax+620} {gy-20} {ax+760} {gy-10}S{ax+1040} {gy-40} {w+30} {gy-60}V{gy+240}C{ax+900} {gy+200} {ax+560} {gy+210} {ax+420} {gy+130}Z","#7d8f6b",INK,4)+tower_(ax+780,gy+10,1.55,TIL,CIND,"#ffd98a")+pine(ax+500,gy+90,250,4)+leafy(ax+1020,gy+30,230,8,"#c9803f")+pool(ax+780,gy-120,360,"#ffcf7a",0.35)
    b+=g(em(sampan(),0,0,0.32),f"translate({ax+210} {gy+190})")+put_(ax+262,gy+212,150,top=IND,bottom=HEMP,head="hat",cape=True,h1=(16,-72),h2=(18,-50))+path(f"M{ax+286} {gy+104}L{ax+350} {gy+20}",stroke=INK,w=3)
    return b+("" if D else fade_(0,h-560,w,560,"#5f7b91",0,False))
def s_harbour(w,h,D):
    ax=w-1080 if D else 0; gy=760 if D else 1010; b=sky(w,gy-250,[(0,"#6f7a96",1),(0.6,"#dcb08e",1),(1,"#f5dcae",1)])+circle(ax+190,gy-420,58,CIN,1,f'stroke="{INK}" stroke-width="4"')+"".join(cloud(x,y,s,"#e9dccb",INK,2.6) for x,y,s in((w*0.24,170,1.0),(ax+620,140,0.7)))+path(hills(w,gy-300,40,5,12),"#a39a9c",INK,2.4)+rect(0,gy-250,w,300,"#8a93a4")
    b+=bund(ax+40,gy-240,150,150,"#cdb8a0",4,3)+bund(ax+196,gy-240,180,200,"#b98a72",4,3,True)+bund(ax+382,gy-240,130,130,"#d8cab0",3,2)+shop(ax+520,gy-240,150,120,44,TIL,"#d9c7a1",wood_=WDD)+water(w,gy-240,270,8,["#f5dcae","#a9b4c0","#4f6f86"],240)+smoke_(ax+756,gy-340,2.0,"#5a5258",0.55,44)+smoke_(ax+780,gy-440,1.6,"#6b6268",0.4,52)
    b+=paddler(ax+770,gy-20,1.5)+g(junk(0,0,1.0),f"translate({ax+230} {gy-10})")+(g(junk(0,0,0.4),f"translate({w*0.2:.0f} {gy-150})")+g(paddler(0,0,0.34),f"translate({w*0.33:.0f} {gy-190})") if D else "")
    b+=shp(f"M-20 {gy+50}H{w+20}V{gy+82}H-20Z","#c9c3b0",4)+rect(-10,gy+82,w+20,h-gy,"#b5ad98")+brick(-10,gy+84,w+20,h-gy-80,110,40,"#b5ad98",7,2.2,0.4)+tpole(ax+60,gy+120,470,1.8)+tpole(ax+1010,gy+120,430,1.7)+wire(ax+60,gy-320,ax+1010,gy-280,60)+(tpole(ax-560,gy+120,470,1.8)+wire(ax-560,gy-320,ax+60,gy-320,50) if D else "")
    b+="".join(g(o_("M-60 0V-84H60V0Z","#a9744a",4)+line("M-60 -42H60M0 -84V0",3,INK,0.7),f"translate({ax+x} {gy+y}) scale({s})") for x,y,s in((190,190,1.0),(320,204,1.1),(254,112,0.9)))+per(ax+560,gy+210,330,"melon",q=True,top=AZD,trim=AZD,h1=(24,-64),h2=(26,-60),tilt=8,front=g(paper_(34,26,"報"),"translate(29 -66) rotate(-6)"))+kid(ax+760,gy+212,220,top=CIN,bottom=IND,h1=(20,-84))
    return b+("" if D else fade_(0,h-560,w,560,"#a69e8a",0,False))
SCENES=[("temple-study-1939","山寺寫書","The empty temple room near Yiliang where the book was written, with lamp, manuscript and the night train",s_study,[WI,RE]),("walls-at-dawn","城下曉色","City wall, flags and a chariot at dawn",s_wall,[TS,LV]),("new-pavilion-dusk","新亭晚渡","Pavilion and boats on the Yangzi at dusk",s_river,[RE,NA]),("changan-spring","長安春","Pagoda, apricot blossom and a waiting horse",s_spring,[FR,GR]),("tower-by-the-lake","湖樓秋月","Lake tower under an autumn moon",s_lake,[IE,NA]),("treaty-port-dusk","海通晚照","Steamer, junk and telegraph wires in a harbour",s_harbour,[EX,TR])]
# =============== patterns, 800 x 800, seamless; one for each part ===============
def t_thunder(): 
    q=lambda: path("M12 88V12H88V72H30V32H70V54H48",stroke=BRZL,w=8); c=lambda i,j: g(q(),f"translate({i*100+(100 if (i+j)%2 else 0)} {j*100}) scale({-1 if (i+j)%2 else 1} 1)")
    return rect(0,0,800,800,BRZD)+"".join(c(i,j) for i in range(8) for j in range(8))+"".join(rect(i*200-3,0,6,800,BRZ) for i in range(5))+"".join(rect(0,j*200-3,800,6,BRZ) for j in range(5))
def t_lacquer(): 
    s=lambda c,k: path("M-70 40C-110 10 -90 -50 -40 -50C0 -50 20 -10 -6 10C-26 24 -48 4 -36 -12M-6 10C20 60 90 60 100 6C106 -40 50 -60 36 -26C28 -4 56 8 64 -10M-70 40C-60 62 -30 66 -14 50",stroke=c,w=k)
    P=[(200*i+100*(j%2),133.333*j,130,g(s(INK,19)+s(("#c4412d","#e2ae45")[(i+j)%2],11),f"rotate({-24 if j%2 else 24})")) for i in range(4) for j in range(6)]
    return rect(0,0,800,800,"#2b1d1d")+wrap9(P)+wrap9([(200*i+100*(j%2)+100,133.333*j,20,circle(0,0,7,"#e2ae45")) for i in range(4) for j in range(6)])
def t_cloudqi():
    k=lambda c: "".join(path(d,stroke=c0,w=w0) for d in("M-120 50C-60 60 -60 -10 -10 -10C36 -10 40 44 6 46C-16 46 -20 20 0 18","M-10 -10C10 -60 80 -70 96 -26C104 6 66 20 56 -4","M96 -26C130 -30 140 -60 170 -56","M-60 30C-80 0 -120 6 -124 -20C-124 -38 -100 -40 -98 -22") for c0,w0 in((INK,19),(c,11)))
    bd=lambda: g(o_("M-30 6C-14 -10 8 -12 20 -4L34 -8L26 2C18 16 -6 18 -30 6ZM-6 -6C-10 -30 -30 -36 -44 -34C-34 -22 -26 -8 -12 0ZM0 -8C6 -30 24 -34 34 -32C26 -20 18 -10 8 -4Z","#f0dfae",3)+circle(24,-2,2.4,INK),"")
    I=[(140,120,260,k("#c4412d")),(540,120,260,k("#7d9a6a")),(340,320,260,k("#e2ae45")),(740,320,260,k("#c4412d")),(140,520,260,k("#7d9a6a")),(540,520,260,k("#e2ae45")),(340,720,260,k("#c4412d")),(740,720,260,k("#7d9a6a"))]
    I=[(x,y,q,g(z,"translate(-30 0) scale(1.34)")) for x,y,q,z in I]; return rect(0,0,800,800,"#4a2a22")+wrap9(I)+wrap9([(x,y,60,bd()) for x,y in((222,216),(622,216),(422,416),(22,416),(222,616),(622,616),(422,816),(22,816))])+wrap9([(200*x+(130 if y%2 else 330),200*y+62,30,"".join(circle(q,abs(q)*0.3,6,"#e9b8a0") for q in(-16,0,16))) for x in(0,2) for y in range(4)])
def t_honeysuckle():
    ST="M100 0C40 60 40 140 100 200S160 340 100 400"; leaf=lambda c: "".join(g(path("M0 0C-26 -16 -34 -52 -14 -86C10 -62 16 -26 0 0Z",c,INK,4),f"rotate({a}) scale({s})") for a,s in((-78,0.74),(-40,0.92),(0,1.05),(38,0.9),(72,0.7)))+circle(0,-4,9,GAM,1,f'stroke="{INK}" stroke-width="3"')
    b=rect(0,0,800,800,"#5b567c"); col="".join(path(ST,stroke=c,w=w0,extra=f'transform="translate({x} {y})"') for c,w0 in((INK,18),("#d9cfae",10)) for x in(0,200,400,600) for y in(0,400))
    I=[]
    for i in range(4):
        for y in(0,400): I+=[(i*200+66,y+100,110,g(leaf("#e9b8a0" if i%2 else "#a9c6a4"),"translate(8 6) rotate(78) scale(1.2)")),(i*200+134,y+300,110,g(leaf("#a9c6a4" if i%2 else "#e9b8a0"),"translate(-8 6) rotate(-78) scale(1.2)"))]
    td=lambda m: g("".join(path("M0 0C10 -34 48 -34 46 -6C44 12 20 10 24 -6",stroke=c,w=w0) for c,w0 in((INK,13),("#d9cfae",6.5))),f"scale({m} 1)"); T=[(i*200+(84 if q else 116),y+(196 if q else 396)+0,60,td(1 if q else -1)) for i in range(4) for y in(0,400) for q in(0,1)]
    return b+wrap9(T)+col+wrap9(I)
def t_pearl():
    def ro(c,h): return circle(0,0,176,INK)+circle(0,0,170,"#e6c274")+"".join(circle(148*math.cos(TAU*i/20),148*math.sin(TAU*i/20),16,WH,1,f'stroke="{INK}" stroke-width="3"') for i in range(20))+circle(0,0,124,c,1,f'stroke="{INK}" stroke-width="5"')+h
    hs=lambda fl: g(thin(horse_("#f0dfae","#a8653a",saddle=CIND,trap=GAM,step=True),0.9),f"translate({'-2' if not fl else '2'} 58) scale({-1.2 if fl else 1.2} 1.2)")
    fl=lambda: "".join(g(path("M0 0C-30 -20 -26 -60 0 -78C26 -60 30 -20 0 0Z","#e9b8a0",INK,4)+line("M0 -16V-52",3,CIND),f"rotate({a})") for a in(0,90,180,270))+"".join(g(path("M0 0C-16 -16 -14 -40 0 -50C14 -40 16 -16 0 0Z",MAL,INK,3.4),f"rotate({a})") for a in(45,135,225,315))+circle(0,0,15,GAM,1,f'stroke="{INK}" stroke-width="4"')
    return rect(0,0,800,800,CIND)+wrap9([(400*i+200,400*j+200,180,ro((MALD,AZD)[(i+j)%2],hs((i+j)%2))) for i in range(2) for j in range(2)])+wrap9([(400*i,400*j,90,fl()) for i in range(2) for j in range(2)])+wrap9([(400*i+(200 if q else 0),400*j+(0 if q else 200),24,circle(0,0,20,"#e6c274",1,f'stroke="{INK}" stroke-width="4"')+circle(0,0,8,CIND)) for i in range(2) for j in range(2) for q in(0,1)])
def t_balls(): # Song "ball-path" brocade: large rings joined by small ones
    rg=lambda r,w0,c: circle(0,0,r,"none",1,f'stroke="{INK}" stroke-width="{w0+5}"')+circle(0,0,r,"none",1,f'stroke="{c}" stroke-width="{w0}"'); b=rect(0,0,800,800,"#dfe6d2")
    I=[(200*i+100*(j%2)+0,100*j,150,rg(100,6,"#5f8a78")) for i in range(4) for j in range(8)]
    fl=lambda: "".join(g(path("M0 -4C-12 -14 -12 -32 0 -40C12 -32 12 -14 0 -4Z","#f3f1e8",INK,2.6),f"rotate({k*60})") for k in range(6))+circle(0,0,7,GAM,1,f'stroke="{INK}" stroke-width="2.6"')
    return b+wrap9(I)+wrap9([(200*i+100*(j%2),100*j,46,circle(0,0,46,"#9fbfa6",1,f'stroke="{INK}" stroke-width="3.4"')+fl()) for i in range(4) for j in range(8)])
def t_tortoise():
    a=800/6; H=200; hx=lambda k: "M"+"L".join(f"{f(a*k*x)} {f(H*k*y)}" for x,y in((-1,0),(-0.5,-0.5),(0.5,-0.5),(1,0),(0.5,0.5),(-0.5,0.5)))+"Z"
    c=lambda i: path(hx(1),(MALD,"#2f5a4e")[i%2],INK,9)+path(hx(0.84),"none",GAM,4)+path(hx(0.7),(("#4f7f6b","#467261")[i%2]),INK,3)+g(blossom(30,("#e9b8a0","#f0dfae")[i%2]),"scale(1.1)")
    return rect(0,0,800,800,MALD)+wrap9([(1.5*a*i,H*j+(100 if i%2 else 0),140,c(i)) for i in range(4) for j in range(4)])
def t_bats():
    bat=lambda c=CIN: shp("M0 -14C-10 -26 -22 -26 -26 -16C-60 -48 -110 -36 -124 6C-100 -8 -88 0 -84 18C-66 4 -52 8 -46 28C-30 12 -14 16 0 36C14 16 30 12 46 28C52 8 66 4 84 18C88 0 100 -8 124 6C110 -36 60 -48 26 -16C22 -26 10 -26 0 -14Z",c,4.4)+path("M-40 -8C-60 -20 -84 -20 -100 -8M40 -8C60 -20 84 -20 100 -8",stroke=GAM,w=4)+circle(-9,-6,3.4,INK)+circle(9,-6,3.4,INK)+path("M-10 10q10 8 20 0",stroke=INK,w=3)
    cl=lambda c: g(cloud(0,0,0.95,c,INK,2.6),""); I=[(200,130,130,bat()),(600,130,130,bat()),(0,330,130,bat("#d9604a")),(400,330,130,bat("#d9604a")),(200,530,130,bat()),(600,530,130,bat()),(0,730,130,bat("#d9604a")),(400,730,130,bat("#d9604a"))]
    return rect(0,0,800,800,"#27405f")+wrap9([(x,y,120,cl(c)) for x,y,c in((200,232,"#a9c6a4"),(600,232,"#e9dcc0"),(0,432,"#a9bccb"),(400,432,"#e9b8a0"),(200,632,"#e9dcc0"),(600,632,"#a9c6a4"),(0,832,"#e9b8a0"),(400,832,"#a9bccb"))])+wrap9(I)
PATTERNS=[("thunder-spirals","雷紋","Squared spirals, after Shang and Zhou bronzes",t_thunder),("lacquer-scrolls","漆器卷雲紋","Curling scrolls in red and gold, after Warring States lacquer",t_lacquer),("cloud-breath-and-birds","雲氣禽鳥","Cloud scrolls with birds, after Han silks and lacquer",t_cloudqi),("honeysuckle-scroll","忍冬紋","Winding palmette leaves, after Buddhist caves of the northern dynasties",t_honeysuckle),("pearl-roundel-horses","聯珠對馬","Horses in pearl roundels, after Tang silks",t_pearl),("linked-ball-brocade","球路紋","Linked rings with flowers, after Song brocade and window lattice",t_balls),("tortoise-shell-brocade","龜背錦","Hexagons with blossoms, after Ming brocade",t_tortoise),("bats-and-clouds","雲蝠紋","Bats for good fortune among clouds, after Qing silks",t_bats)]
# =============== loops (SMIL, no script) ===============
def seq(i,n,T,body): return f'<g opacity="{1 if i==0 else 0}"><animate attributeName="opacity" calcMode="discrete" values="{"0;" if i else ""}1;0" keyTimes="{"0;" if i else ""}{i/n if i else 0:.4g};{(i+1)/n if i<n-1 else 1:.4g}" dur="{T}s" repeatCount="indefinite"/>{body}</g>' if i<n-1 else f'<g opacity="0"><animate attributeName="opacity" calcMode="discrete" values="0;1" keyTimes="0;{i/n:.4g}" dur="{T}s" repeatCount="indefinite"/>{body}</g>'
def l_shi():
    T=16; b=rect(0,0,800,800,PAPER)+"".join(seq(i,8,T,rect(0,0,800,800,mix(ACC[i],PAPER,0.66))+circle(400,360,250,mix(ACC[i],PAPER,0.88))+rect(0,620,800,200,mix(ACC[i],PAPER,0.3))+line("M0 620H800",5)+em(SC(i),400,366,0.6)+text(PARTS[i][1],"ming",46,400,712,PAPER,0.1)) for i in range(8))
    return disc(b,WDD)
def l_bells():
    T=5; S_=[0.62,0.72,0.84,0.98,1.12]; X=[150,244,352,476,620]; b=rect(0,0,800,800,"#e6d6b0")+circle(400,400,330,"#efe3c4")+"".join(circle(400,400,r,"none",1,f'stroke="{OCH}" stroke-width="3" stroke-opacity="0.3"') for r in(330,290,250))+rect(0,612,800,200,"#cdb27c")+line("M0 612H800",4.4)
    b+="".join(rect(x,216,20,404,CIND)+line(f"M{x} 216h20v404h-20Z",4)+shp(rr(x-20,612,60,18,3),WDD,4) for x in(66,714))+rect(60,200,680,32,CIND)+line("M60 200H740V232H60Z",5)+"".join(path(f"M{78+i*52} 217q12 -12 24 0t24 0",stroke=GAM,w=4) for i in range(13))
    for i,(s,x) in enumerate(zip(S_,X)):
        V=[0]*(4*i+1)+[9,-7,5,-3,2,-1]+[0]*26; O=["0"]*(4*i+1)+["0.95","0.7","0.4","0.15"]+["0"]*26
        b+=f'<g transform="translate({x} 232)"><g opacity="0">{anim("opacity",O[:26],T)}{"".join(path(f"M{f(m*(56*s+10+q*13))} {f(96*s)}q{m*(10+q*3)} {f(26*s)} 0 {f(52*s)}",stroke=CIN,w=5) for q in(0,1) for m in(-1,1))}</g><g>{turn(V[:26],T)}{line(f"M0 0V{f(30*s)}",9,INK)}{g(bell_(1),f"translate(0 {f(180*s)}) scale({f(1.62*s)})")}</g></g>'
    return disc(b+g(zither(0,0),"translate(400 684) scale(2.3)"),BRZD)
def l_study(): return s_study(1920,1080,True,True)
LOOPS=[("scholar-through-time","士之流變","Loading animation: one scholar changes hat and robe through eight ages",l_shi,(800,800),[WI,EX]),("bells-in-turn","編鐘","Loading animation: five bronze bells ring in turn",l_bells,(800,800),[CR,HE]),("night-train-past-the-temple","夜車過山寺","Animated background: lamp flickers in the temple study while a night train crosses the window",l_study,(1920,1080),[WI,RE])]
# =============== output ===============
TYPES=["parts","rubbings","scholars","ideas","charts","elements","scenes","posters","patterns","loops"]
POSTERS=[("eight-parts","八編國史圖","All eight plates on one sheet",q_parts,(1600,2650),[HE,WI]),("one-line-of-time","三千五百年一條線","The eight parts to scale on one line of time",q_line,(1600,2380),[WI,HE]),("scholar-in-eight-ages","士的八個時代","Eight scholars from the Zhou order to the Qing study",q_shi,(2400,1240),[WI,EX])]
CHARTS=[("three-turns-of-government","政府的三次轉變","From lords to commanderies, from kin and soldiers to scholars, from clans to examinations",c_turns,(1600,1100),[LV,EX]),("north-and-south","重心南移","Share of registered population in the south: about 25% in 609, 40% in 742, 54% in 1080",c_south,(1600,1100),[TR,GR])]
def build(only=()):
    index=json.load(open(OUT+"/kit.json")) if only and os.path.exists(OUT+"/kit.json") else []; index=[r for r in index if r["type"] not in only]
    for t_ in(only or TYPES): shutil.rmtree(f"{OUT}/{t_}",ignore_errors=True)
    def write(sub_,name,zh,w,h,fn,desc,use,values,form="",**kw):
        if only and sub_ not in only: return
        os.makedirs(f"{OUT}/{sub_}",exist_ok=True); reset(); fname=f"{name}{'--'+form if form else ''}.svg"; open(f"{OUT}/{sub_}/{fname}","w",encoding="utf-8").write(once(share(svg(w,h,fn()))))
        index.append(dict(file=f"{sub_}/{fname}",name=name,name_zh=zh,type=sub_,form=form or sub_,width=w,height=h,description=desc,culture_values=list(dict.fromkeys(values+[HE])),suggested_use=use,origin="original artwork generated by tools/guoshi_kit.py",**kw))
    for i,p in enumerate(PARTS): write("parts",f"{i+1:02d}-{p[0]}-{slug(p[5])}",f"第{NUM[i]}編　{p[1]}・{p[4]}",1200,1200,lambda: plate8(i),f"{p[5]}: {p[2]} ({p[3]})","chapter opener, story card, print, slide",VAL[i],part=i+1,period=p[2],dates=p[3])
    for i,s in enumerate(SCH): write("scholars",f"{i+1:02d}-{s[0]}",s[1],1000,1000,lambda: SC(i),f"{s[2]}: {s[4]}","transparent figure for timelines, slides and stickers",[WI]+VAL[i][:1],part=i+1)
    for i,q in enumerate(IDEAS): write("ideas",f"{i+1:02d}-{q[0]}",q[1],1200,1200,lambda: idea(i),f"{q[2]} One view and one answer","discussion card, slide, seminar handout",q[9])
    for n,z,d,fn,(w,h),v in CHARTS: write("charts",n,z,w,h,fn,d,"slide, classroom chart, explainer",v)
    for p,n,z,e,fn in OBJ: write("elements",n,z,1000,1000,fn,f"{e} ({PARTS[p][2]})","transparent object for scenes, slides and stickers",VAL[p],part=p+1)
    for n,z,d,fn,v in SCENES: write("scenes",n,z,1920,1080,lambda: fn(1920,1080,True),d,"login or title background: art right, text left",v,"desktop"); write("scenes",n,z,1080,1920,lambda: fn(1080,1920,False),d,"mobile splash: art top, text bottom",v,"mobile")
    for n,z,d,fn,(w,h),v in POSTERS: write("posters",n,z,w,h,fn,d,"poster, classroom chart or cover",v)
    for i,(n,z,d,fn) in enumerate(PATTERNS): write("patterns",n,z,800,800,fn,d,"seamless tile for backgrounds, packaging and print",[CR,CQ],part=i+1)
    for n,z,d,fn,(w,h),v in LOOPS: write("loops",n,z,w,h,fn,d,"loading animation" if w==800 else "animated background",v)
    index.sort(key=lambda r: TYPES.index(r["type"])); json.dump(index,open(OUT+"/kit.json","w"),indent=1,ensure_ascii=False); print(len(index),dict(collections.Counter(r["type"] for r in index)))
if __name__=="__main__": build(tuple(sys.argv[2:]))
