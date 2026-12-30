"""Loose pieces for the "Outline of National History" collection: eight scholars, one for each part, and four or so objects per part (1000 x 1000, transparent)."""
from guoshi_plates import *
from china_things import *
def thin(b,k): return re.sub(r'stroke-width="([\d.]+)"',lambda m: f'stroke-width="{float(m[1])*k:.2f}"',b)
def big(b,x,y,s,k=0.72): return g(thin(b,k),f"translate({f(x)} {f(y)}) scale({f2(s)})")
# ================= the scholar in eight ages =================
def hu_(): return o_("M-3 6L-2 -26C0 -29 4 -29 6 -26L5 6Z","#efe3c4",0.8)                                              # tablet held at court
def sword_(a=0): return g(line("M0 0V-52",3.4,INK)+line("M0 0V-52",2,"#5b3a2c")+shp("M-4 0H4V3H-4Z",GLD,0.8)+line("M0 3V13",3,INK)+line("M0 3V13",1.7,CIND)+circle(0,14.6,2.2,GLD,1,f'stroke="{INK}" stroke-width="0.7"'),f"rotate({a})")
def SC(i):
    P=lambda hat,**k: per(500,925,800,hat,**k)
    return [
    lambda: P("bian",top="#4d6b63",trim=GAM,wide=True,sash=CIN,beard=True,h1=(22,-64),h2=(20,-58),front=g(o_("M-3 8L-2 -20L3 -24L6 -20L5 8Z",MALL,0.8),"translate(23 -66)"),mid=o_("M-4 -36L8 -36L10 -8L-4 -8Z",CIN,0.8)+path("M3 -33V-12",stroke=GAM,w=1)),
    lambda: P("wrap",hatc="#6b5a48",top="#7a4f3a",trim=SH,sash=GAM,beard=True,h1=(27,-72),h2=(12,-54),p1=(9,0),p2=(-7,0),smile=1.0,back=g(sword_(),"translate(-8 -44) rotate(206) scale(0.74)"),front=g(slips_(0,0,0.42,7),"translate(14 -52) rotate(-8)")),
    lambda: P("jinxian",top=OCH,trim=GAM,wide=True,sash="#2a2223",beard=True,h1=(24,-72),h2=(25,-58),front=line("M24 -72L33 -86",1.6,INK)+line("M24 -72L33 -86",0.9,WDL)+o_("M32 -84l3.4 -6l1 6.6Z",INK,0.4),back=g(o_("M-10 -5L10 -8L11 0L-9 3Z","#e2c98a",0.8)+path("M-7 -3.6L8 -6M-6 -0.6L9 -3",stroke=INK,w=0.5),"translate(26 -59)")),
    lambda: P("cage",top="#d8d2c0",trim=CIND,wide=True,sash="#6d5f86",beard=True,h1=(26,-70),h2=(16,-52),smile=1.0,front=g(whisk(28),"translate(27 -70)")),
    lambda: P("tang",top=CIN,trim=CIN,sash="#2a2223",beard=False,h1=(18,-60),h2=(12,-56),smile=1.3,front=g(peony(0,0,0.2),"translate(-5 -98)")+g(shp(rr(-3,-14,6,28,2),"#ecc866",0.9)+line("M-3 -10H3M-3 10H3",1,CIND)+circle(0,0,1.6,CIN),"translate(22 -64) rotate(18)")),
    lambda: P("wings",top=CIND,trim=SH,wide=True,sash="#2a2223",beard=True,h1=(20,-62),h2=(18,-58),front=g(hu_(),"translate(21 -64)")),
    lambda: P("fang",top="#3f5f58",trim=SH,wide=True,beard=True,age=2,h1=(28,-84),h2=(20,-58),front=g(book_(),"translate(22 -60) scale(1.05)"),smile=1.0),
    lambda: P("melon",q=True,top="#35506e",trim="#35506e",beard=True,h1=(23,-66),h2=(26,-58),mid=o_("M-7.4 -80L7.4 -78L8.6 -50L-9 -50Z","#2a2a33",0.9)+path("M1.6 -79V-50",stroke=TILL,w=0.5)+"".join(circle(3,y,0.9,GAM) for y in(-74,-67,-60,-53)),front=line("M23 -66L29 -80",1.5,INK)+line("M23 -66L29 -80",0.8,WDL)+o_("M22 -66l-2.4 6l3.6 -4Z",INK,0.4),back=g(book_(),"translate(31 -60) scale(1.0)"))][i]()
SCH=[  # key, zh, en, one line zh, one line en
("zhou-shi","封建之士","Shi of the Zhou order","最低一級的貴族，替君主和卿大夫辦事","The lowest rank of nobles, serving lords and ministers"),
("wandering-scholar","游士","Wandering scholar","帶著學問與主張，在列國之間找任用","Carries learning and plans from state to state, looking for a post"),
("han-scholar-official","儒生與郎吏","Han student and clerk","由太學、察舉進入政府","Enters government through the Academy or by recommendation"),
("great-clan-gentleman","門第名士","Gentleman of a great clan","出身決定官位，清談決定名聲","Birth decides the post, conversation the reputation"),
("tang-graduate","科舉進士","Tang examination graduate","投牒應試，憑詩賦與策問出頭","Applies in person, and rises by verse and policy essays"),
("song-literatus","士大夫","Song scholar-official","自覺把天下當作自己的責任","Takes the whole realm as his own duty"),
("ming-lecturer","書院講學者","Ming academy lecturer","在官學之外聚眾講論","Gathers listeners outside the state schools"),
("qing-evidential-scholar","考據學者","Qing evidential scholar","退到書齋，用證據校讀經史","Withdraws to the study to test the classics against evidence")]
# ================= objects =================
def oracle(): # turtle shell (plastron) with cracks and early graphs, simplified
    d="M500 90C590 90 640 130 690 190C760 200 800 260 790 340C830 420 830 560 790 650C790 740 740 800 680 810C630 880 570 910 500 912C430 910 370 880 320 810C260 800 210 740 210 650C170 560 170 420 210 340C200 260 240 200 310 190C360 130 410 90 500 90Z"
    b=shp(d,"#e2cf9f",10)+clip(d,speckle(1000,1000,4,200,["#a98a55","#8a6b3c"],(2,6),(0.1,0.3)))+line("M500 96V906M214 330C330 370 670 370 786 330M190 500C320 530 680 530 810 500M216 670C330 700 670 700 784 670",5,OCHD,0.7)
    gl=lambda x,y,p,s=1: g(path(p,stroke=INK,w=9/s),f"translate({x} {y}) scale({s})")
    b+=gl(360,250,"M0 -30V30M-30 0H30M-18 -18L18 18")+gl(640,250,"M-26 -30H26V30H-26ZM-26 0H26")+gl(370,430,"M-24 -26L0 -40L24 -26M0 -40V34M-24 0L0 -14L24 0")+gl(630,430,"M0 -36C-20 -10 -20 20 0 34C20 20 20 -10 0 -36M-30 34H30")+gl(360,600,"M-30 -20C-10 -30 10 -10 30 -20M-30 6C-10 -4 10 16 30 6M-30 30C-10 20 10 40 30 30")+gl(640,600,"M0 -36V36M0 -12L-28 -34M0 -12L28 -34M0 14L-24 36M0 14L24 36")+gl(400,770,"M-28 -20H28M-20 -20V26M20 -20V26M-28 26H28M-20 2H20")+gl(600,770,"M-26 24L0 -30L26 24M-14 4H14")
    return b+"".join(line(f"M{x} {y}v{h}M{x} {y+h*0.45:.0f}l{s*34} -14",6,"#7a3b2f") for x,y,h,s in((450,190,90,-1),(552,190,90,1),(450,470,80,-1),(552,470,80,1),(452,730,74,-1),(550,730,74,1)))+"".join(circle(x,y,11,"#6b4a2e") for x,y in((290,300),(710,300),(280,720),(720,720)))
def cong(): # jade tube: round inside, square outside
    b=shp("M330 220L500 170L670 220V800L500 860L330 800Z","#8fa68a",10)+line("M500 270V858",6)+shp("M330 220L500 170L670 220L500 270Z","#b4c6a8",9)+shp(ell(500,220,112,34),"#7a917a",8)+shp(ell(500,226,74,20),"#3a4a44",6)
    for i in range(5):
        y=300+i*104; b+="".join(line(f"M{x0} {y+dy}L{x1} {y+dy+s}",5,INK,0.65) for dy in(0,16,76) for x0,x1,s in((336,494,46),(664,506,46)))+"".join(circle(x,y+66,11,"none",1,f'stroke="{INK}" stroke-width="5"')+line(f"M{x-20} {y+(88 if x<500 else 100)-0}l40 {10 if x<500 else -10}",5) for x in(390,460) )+"".join(circle(x,y+66,11,"none",1,f'stroke="{INK}" stroke-width="5"') for x in(540,610))
    return b
def painted_jar():
    d="M400 170H600V260C760 310 850 420 830 560C810 700 690 800 600 850H400C310 800 190 700 170 560C150 420 240 310 400 260Z"
    b=shp(d,"#d39a63",10)+clip(d,"".join(path(f"M100 {330+i*34}C240 {270+i*40} 300 {430+i*20} 420 {390+i*24}S640 {300+i*34} 900 {360+i*32}",stroke="#4a2c22",w=11) for i in range(7))+rect(100,610,800,18,"#4a2c22")+"".join(circle(x,460,46,"#d39a63",1,'stroke="#4a2c22" stroke-width="12"')+circle(x,460,17,"#4a2c22") for x in(330,660))+rect(380,196,240,14,"#4a2c22")+rect(380,226,240,14,"#4a2c22"))
    return b+path(d,"none",INK,10)+shp(rr(380,146,240,36,10),"#e0b07c",9)+"".join(path(f"M{500+s*326} 560C{500+s*400} 560 {500+s*400} 660 {500+s*300} 660",stroke=INK,w=26)+path(f"M{500+s*326} 560C{500+s*400} 560 {500+s*400} 660 {500+s*300} 660",stroke="#d39a63",w=12) for s in(-1,1))
def sword(): return g(shp("M-34 -330L0 -400L34 -330L28 210H-28Z","#8fa58c",9)+line("M0 -384V206",6,INK,0.6)+"".join(line(f"M{-24} {y}L0 {y+26}L24 {y}M-24 {y+26}L0 {y}L24 {y+26}",3,INK,0.35) for y in range(-290,180,40))+shp("M-84 206H84L70 250H-70Z",GLD,9)+shp("M-26 250H26V400H-26Z","#5b3a2c",8)+"".join(line(f"M-26 {y}L26 {y+12}",5,GAM) for y in range(268,392,22))+shp(ell(0,424,56,24),GLD,9)+path("M-26 446C-60 480 -40 520 -70 556M-14 448C-10 490 -40 520 -30 560",stroke=CIN,w=9),"translate(500 470) rotate(38) scale(0.96)")
def knife_spade():
    kn=g(shp("M0 0C40 -30 70 -150 60 -320L104 -330C130 -180 120 -40 70 60L58 250H14L18 60C10 40 -6 20 0 0Z","#8d9a6a",9)+circle(36,292,46,"none",1,f'stroke="{INK}" stroke-width="34"')+circle(36,292,46,"none",1,'stroke="#8d9a6a" stroke-width="17"')+line("M30 60V240M44 60V240",4,INK,0.5),"translate(230 470) rotate(-6)")
    sp=shp("M600 230H720V380H810V760L720 700V800L660 720L600 800V700L510 760V380H600Z","#7d8a5c",10)+shp(ell(660,230,60,20),"#3a4a34",7)+line("M660 390V700M600 390L570 690M720 390L750 690",5,INK,0.5)+text("安邑","kai",70,660,590,INK)
    return sp+kn
def weight(): # Qin standard weight and a half-tael coin
    W="M200 700C200 480 280 330 420 300H480C620 330 700 480 700 700L640 760H260Z"; b=shp(W,IRON,10)+clip(W,"".join(path(f"M{300+i*50} 330C{250+i*68:.0f} 440 {236+i*72:.0f} 600 {244+i*70:.0f} 740",stroke=mix(IRON,"#ffffff",0.25),w=6) for i in range(6)))+path(W,"none",INK,10)+path("M400 304C390 220 510 220 500 304",stroke=INK,w=36)+path("M400 304C390 220 510 220 500 304",stroke=IRON,w=20)
    b+=shp(rr(330,460,240,190,6),"#c9bf9a",7)+"".join(vtext(t,"kai",40,506-i*66,472,INK,1.06) for i,t in enumerate(("一法度衡","石丈尺")))
    return b+cash("半兩",150,"#8d8f5a",800,720,"kai",9)
def boshan(): # incense burner shaped like a mountain in the sea
    b=smoke_(500,190,1.3,"#8c9490",0.55)+smoke_(420,260,0.8,"#8c9490",0.4)+smoke_(590,250,0.9,"#8c9490",0.4)
    b+=shp("M300 450L340 350L390 400L420 260L470 330L510 190L560 320L600 250L630 390L680 340L710 450Z",BRO,9)+shp("M340 450L380 390L430 440L480 350L530 440L590 370L640 450Z",BROL,7)+"".join(circle(x,y,9,"#2a2a22") for x,y in((410,350),(510,290),(600,330),(460,400),(560,410)))
    return b+shp("M270 450H730C730 580 640 640 560 650V720H440V650C360 640 270 580 270 450Z",BRO,10)+shp(rr(250,436,500,36,8),BROL,9)+path("M310 520q30 -30 60 0t60 0t60 0t60 0t60 0t60 0",stroke=BROL,w=8)+shp("M440 700H560L580 770H420Z",BRO,8)+shp("M260 850C280 780 380 760 500 760S720 780 740 850Z",BROL,10)+path("M330 822q20 -20 40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0",stroke=BRZD,w=6)
def whiskE(): return g(line("M0 330V120",46,INK)+line("M0 330V120",28,"#7a4a32")+shp(rr(-26,316,52,40,8),GLD,8)+shp("M-60 130C-170 20 -190 -130 -130 -260C-90 -330 90 -330 130 -260C190 -130 170 20 60 130Z","#efe6d2",10)+"".join(path(f"M{i*13} 110C{i*24} 0 {i*30} -130 {i*22} {-290+abs(i)*6}",stroke="#a99a7c",w=5) for i in range(-5,6))+shp("M-70 96H70L58 148H-58Z",CIND,8)+path("M0 356C-20 400 20 420 0 470",stroke=CIN,w=12),"translate(490 480) rotate(24)")
def niche(): # small stone shrine
    b=shp("M200 860V400C200 220 380 120 500 60C620 120 800 220 800 400V860Z","#b8ad92",10)+path("M250 840V420C250 270 400 180 500 126C600 180 750 270 750 420V840Z","#8e5a40",INK,8)+"".join(path(f"M500 {150+i*4}C{500+s*(60+i*34)} {200+i*22} {500+s*(110+i*32)} {280+i*24} {500+s*(130+i*30)} {400+i*10}",stroke=GAM,w=8) for i in range(3) for s in(-1,1))
    b+=circle(500,380,104,GLD,1,f'stroke="{INK}" stroke-width="8"')+circle(500,380,78,"#e9c97a",1)
    b+=shp("M330 790C330 700 400 690 420 640C420 560 440 500 500 490C560 500 580 560 580 640C600 690 670 700 670 790Z","#c4b48c",9)+shp("M300 790C310 720 420 720 500 750C580 720 690 720 700 790C640 830 360 830 300 790Z","#d6c79f",9)+path("M460 510C480 580 520 620 570 640M440 580C470 640 500 670 560 690M420 760Q500 720 580 760",stroke=INK,w=5)+shp(ell(500,416,54,66),"#d6c79f",8)+shp("M446 400C440 340 470 330 480 326C474 296 526 296 520 326C530 330 560 340 554 400C530 370 470 370 446 400Z","#6b6358",7)+path("M470 420q12 -10 24 0M508 420q12 -10 24 0M486 452q14 8 28 0",stroke=INK,w=5)
    return b+shp("M170 860H830V920H170Z","#a99a78",9)+"".join(path(f"M{230+i*68} 832q34 -40 68 0Z","#d9a8a0",INK,6) for i in range(8))
def goldlist(): return big("".join(roll_(-130+i*66,-140,66,240,i+3,"") if i<3 else roll_(-130+i*66,-140,72,240,i+3,"") for i in range(4)),460,560,3.0,0.7)+text("金榜","ming",84,772,250,CIND,0.1)+rect(60,120,840,26,WDD)+line("M60 120H900V146H60ZM60 866H900",8)
def floatcompass(): # Song: a magnetised fish of thin iron floats in a bowl of water
    b=shp("M120 440C140 660 300 800 420 820H580C700 800 860 660 880 440Z",CELA,10)+shp(ell(500,440,380,150),mix(CELA,"#ffffff",0.3),10)+shp(ell(500,452,330,120),"#8fc0cc",7)
    b+="".join(text(c,"ming",54,x,y,INK) for c,x,y in(("南",500,384),("北",500,548),("東",246,478),("西",754,478)))+"".join(line(f"M{f(500+300*math.cos(a))} {f(452+106*math.sin(a))}L{f(500+324*math.cos(a))} {f(452+117*math.sin(a))}",5) for a in [TAU*i/24 for i in range(24)])
    return b+path(ell(500,460,190,58),stroke=WH,w=4,op=0.8)+g(shp("M-24 0C-14 -12 6 -12 18 0C6 12 -14 12 -24 0Z",IRON,1.3)+shp("M-22 0L-38 -9C-34 -3 -34 3 -38 9Z",IRON,1.3)+circle(12,-2,1.5,WH),"translate(500 442) rotate(-90) scale(1.0 2.6)")
def typetray(): # clay movable type set in an iron frame
    T="天地日月山川草木春夏秋冬東西南北"; b=shp("M130 760L230 250H770L870 760Z",IRON,11)+shp("M176 730L262 284H738L824 730Z","#2c2e30",7)
    for r_ in range(4):
        for c in range(5): k=r_*5+c; y0=300+r_*106; wx=lambda t,y: 500+(t-0.5)*2*(236+(y-284)*0.19); u=c/5; X0,X1,X2,X3=wx(u,y0)+4,wx(u+0.2,y0)-4,wx(u+0.2,y0+94)-4,wx(u,y0+94)+4; b+=shp(f"M{f(X0)} {y0}H{f(X1)}L{f(X2)} {y0+94}H{f(X3)}Z",("#d8b583","#cfa671","#e2c69a")[(k*7)%3],5)+(g(text(T[k],"kai",66,0,0,INK),f"translate({f((X0+X1+X2+X3)/4)} {y0+72}) scale(-1 1)") if k<len(T) else "")
    return b
def bigblock(): return g(shp("M130 700L230 290H790L890 700Z","#a9744a",10)+shp("M130 700H890V760H130Z",WDD,10)+line("M190 680L276 310H744L830 680Z",6,WDD)+"".join(g(text(ch,"kai",60,0,0,"#2b1d16"),f"translate({500+(c-2.5)*(94+r_*7)} {376+r_*92}) scale(-1 1)") for r_,s in enumerate(("先天下之憂","而憂後天下","之樂而樂乎")) for c,ch in enumerate([" "]+list(s)) if ch!=" "),"")+shp("M700 180L880 250L860 300L680 230Z","#c9a35f",9)+shp("M620 200C620 170 660 160 690 180L680 230C650 230 620 230 620 200Z","#3a2a24",8)
def cannon(): return g(shp("M-360 -60H-120V60H-360Z",BRO,10)+shp("M-120 -84C-60 -100 0 -100 40 -84V84C0 100 -60 100 -120 84Z",BROL,10)+shp("M40 -62H320V62H40Z",BRO,10)+shp(rr(306,-84,40,168,8),BROL,9)+"".join(shp(rr(x,-72,22,144,6),BROL,7) for x in(-352,-200,120,220))+circle(-40,-60,13,INK)+path("M-40 -66C-60 -130 0 -150 -20 -210",stroke="#c9a35f",w=12)+shp(ell(330,0,12,44),"#23221c",5)+text("天字","kai",60,-270,22,INK),"translate(500 520) rotate(-14)")
def gauzehat(): return g(h_wusha(),"translate(520 760) scale(19)")
def mandarinhat(): return g(h_mandarin(),"translate(520 790) scale(32)")
def examcell(): # one of the rows of cells where a candidate wrote for days
    b=roof(190,330,620,130,6,50,10,TIL,ridge=22,ln=8)+rect(200,330,600,560,"#d8cdb2")+line("M200 330V890H800V330",10)+rect(270,412,460,478,"#5d4a40")+line("M270 412H730V890H270Z",8)+shp("M270 640H730V672H270Z",WDL,8)+shp("M270 790H730V822H270Z",WD,8)
    b+=shp(rr(372,346,256,50,2),WH,5)+text("玄字　七號","ming",36,500,385,INK,0.06)+shp("M420 640L600 620L624 640L440 660Z",WH,5)+"".join(line(f"M{456+i*24} {640-i*2.4:.0f}l4 12",4,INK,0.7) for i in range(6))+em(desk_set(),640,604,0.15)+g(flame(0,0,0.5)+shp("M-14 0H14V40H-14Z",WH,5),"translate(330 600)")+pool(400,560,260,"#ffb95a",0.5)+shp(rr(300,836,150,54,6),"#b9945a",7)+line("M320 836C320 810 430 810 430 836",8)
    return b+jar(640,890,0.9,"#a8653a")
def bookcase_(): # cloth-covered case with its volumes, half open
    b="".join(shp(f"M250 {690-i*52}H760V{734-i*52}H250Z",("#e9dfc6","#e2d6b8")[i%2],7)+"".join(line(f"M258 {702+j*10-i*52}H752",2.4,OCHD,0.5) for j in range(3))+line(f"M300 {690-i*52}V{734-i*52}M700 {690-i*52}V{734-i*52}",4,INK,0.7) for i in range(6))
    b+=shp("M190 760H800V800H190Z",AZ,9)+shp("M190 380L230 380V760H190Z",AZ,9)+shp("M190 380L300 180L860 190L770 380Z",AZ,10)+shp("M330 210L470 212L420 356L276 354Z",WH,6)+text("四庫","ming",52,372,304,INK)+"".join(shp(f"M{x} 380l24 60l-12 26l-20 -26Z","#efe6d2",6) for x in(400,640))
    return b
def telegraph(): # key and sounder on a board, with a code book
    b=shp("M110 700L200 560H820L900 700Z",WD,10)+shp("M110 700H900V750H110Z",WDD,10)
    b+=shp(rr(250,520,320,36,10),BRASS,9)+shp(rr(380,540,40,90,6),BRASS_L,8)+line("M260 532L620 500",30,INK)+line("M260 532L620 500",16,BRASS_L)+shp(ell(626,470,52,22),"#25262c",8)+shp("M606 476H646V508H606Z","#25262c",7)
    b+="".join(shp(rr(x,420,58,190,8),CIND,8)+"".join(line(f"M{x} {436+i*16}h58",3.4,INK,0.5) for i in range(11)) for x in(690,770))+shp(rr(676,400,166,26,6),BRASS,8)
    b+=path("M720 400C700 280 520 300 420 200S180 180 90 110",stroke=INK,w=8)
    return b+g(shp("M-110 -70H110V70H-110Z","#e9dfc6",8)+line("M-110 -40H110",4)+text("電碼","ming",40,0,-0,INK)+text("0022  0001","body",26,0,44,CIND),"translate(300 860) rotate(-5)")
def newspaper_(): return g(shp("M180 200L760 150L830 810L250 870Z",WH,10)+g(text("報","ming",110,0,0,CIND)+text("光緒二十二年","mingr",26,0,50,INK),"translate(690 300) rotate(-5)")+"".join(line(f"M{596-i*30} {236+i*2.6:.0f}L{640-i*30} {770+i*2.6:.0f}",9,INK,0.75,'stroke-dasharray="14 9"') for i in range(12))+line("M206 520L790 470",5)+shp("M300 560L470 545L486 700L316 716Z","#cfd8d6",6)+g(paddler(0,0,0.34),"translate(396 676) rotate(-5)"),"")
def pagodaE(): return big(pagoda(0,0,1),500,915,1.38,0.8)
OBJ=[  # part index, key, zh, en, fn
(0,"bronze-tripod","銅鼎","Bronze tripod cauldron",lambda: big(ding(0,0,1),500,900,3.3)),(0,"oracle-bone","卜甲","Oracle shell with early writing",oracle),(0,"jade-cong","玉琮","Jade cong",cong),(0,"painted-jar","彩陶罐","Painted pottery jar",painted_jar),
(1,"bell-set","編鐘","Set of tuned bells",lambda: big(bellrack(-190,0,380,340),500,880,2.2,0.7)),(1,"bronze-sword","青銅劍","Bronze sword",sword),(1,"knife-and-spade-money","刀幣與布幣","Knife and spade money",knife_spade),(1,"war-chariot","戰車","War chariot",lambda: big(chariot(0,0,1),345,745,3.0,0.8)),
(2,"stone-classic","石經","Stone classic",lambda: stele(480,860,500,700,3,"#8d938f",CONF+"不好犯上而好作亂者未之有也",26,62)),(2,"standard-weight-and-coin","秦權與半兩錢","Qin weight and half-tael coin",weight),(2,"mountain-censer","博山爐","Mountain-shaped censer",boshan),(2,"que-gate-tower","漢闕","Han gate tower",lambda: big(que(0,0,1),500,900,2.55,0.8)),
(3,"ox-cart","牛車","Ox cart",lambda: big(oxcart(0,0,1),350,700,3.4,0.8)),(3,"deer-tail-whisk","麈尾","Deer-tail whisk",whiskE),(3,"chicken-head-ewer","雞首壺","Chicken-headed ewer",jar_ewer),(3,"buddhist-niche","佛龕","Buddhist niche",niche),
(4,"three-colour-camel","三彩駱駝","Three-colour camel",lambda: big(camel_("#c98a46"),430,880,6.2,0.8)),(4,"saddled-horse","鞍馬","Saddled horse",lambda: big(horse_("#e6dcc8","#5a4a40",saddle=MAL,trap=CIN,step=True),455,860,6.0,0.8)),(4,"examination-list","金榜","Golden list of graduates",goldlist),(4,"great-goose-pagoda","雁塔","Goose pagoda",pagodaE),
(5,"printing-block","雕版","Printing block",bigblock),(5,"movable-type","活字版","Tray of clay movable type",typetray),(5,"floating-compass","水浮指南魚","Floating compass fish",floatcompass),(5,"lake-tower","湖樓","Tower by the lake",lambda: big(tower_(0,0,1),500,880,2.0,0.8)),
(6,"grain-barge","漕船","Grain barge",lambda: big(barge(0,0,1),500,830,2.3,0.8)),(6,"hand-cannon","火銃","Hand cannon",cannon),(6,"black-gauze-hat","烏紗帽","Black gauze hat",gauzehat),(6,"examination-cell","號舍","Examination cell",examcell),
(7,"paddle-steamer","火輪船","Paddle steamer",lambda: big(paddler(0,0,1),500,760,1.95,0.8)),(7,"telegraph","電報機","Telegraph key and sounder",telegraph),(7,"newspaper","報紙","Newspaper",newspaper_),(7,"book-case-of-volumes","書函","Cased volumes",bookcase_),(7,"official-winter-hat","暖帽","Qing official's winter hat",mandarinhat)]
