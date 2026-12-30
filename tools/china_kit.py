"""Original artwork for the pre-modern China collection -> assets/china_kit/ (SVG with WebP exports; no found images).
usage: china_kit.py fontcache [type ...]"""
import json, os, shutil, collections
from china_houses import *
from detective_kit import anim, motion
from myths_kit import once, keyed
from perspectives_kit import share
from sisyphus_kit import svg
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"assets/china_kit")
CR,HE,CQ,WI,NA,IN,TS,TE,RE,DI,TR,GR,EX=("creativity-and-arts","heritage-and-tradition","craftsmanship-and-quality","wisdom-and-learning","sustainability-and-nature","innovation-and-curiosity","trust-and-stability","teamwork-and-community","resilience-and-endurance","dialogue-and-collaboration","trade-and-value","growth-and-renewal","transformation-and-change")
PV=dict(zi=[TR,TE],chou=[CQ,RE],yin=[HE,TE],mao=[NA,RE],chen=[TE,HE],si=[CQ,TE],wu=[TR,DI],wei=[WI,HE],shen=[TE,NA],you=[NA,HE],xu=[CR,TE],hai=[WI,TS])
HV=dict(siheyuan=[TS,TE],yaodong=[NA,RE],huizhou=[CQ,TR],yikeyin=[TS,CQ],diaojiaolou=[NA,CQ],tulou=[TE,TS],ger=[NA,RE],diaofang=[RE,CQ],shophouse=[TR,CQ]); HV.update({"canal-town":[TR,TE],"wok-ear":[CQ,HE],"covered-bridge":[CQ,TE]})
EV=dict(sitting=[CQ,EX],tea=[CR,EX],books=[WI,IN],field=[NA,IN],water=[IN,NA],money=[TR,EX],light=[IN,CQ],cups=[CQ,CR],dress=[CR,EX],house=[CQ,EX],staples=[NA,EX],cloth=[CQ,TR])
# =============== the same need in three periods ===============
def era(i):
    k,zh,en,L=ERAS[i]; w,h=1600,900; ac=(CIND,MALD,AZD,OCHD,"#35506e","#6b4a24")[i%6]; b=rect(0,0,w,h,PAPER)+speckle(w,h,i+71,220,["#8a6b3c","#5d4527"],(0.8,2.6),(0.06,0.22))+line(f"M24 24H{w-24}V{h-24}H24Z",5)+line(f"M36 36H{w-36}V{h-36}H36Z",2)
    b+=rect(60,60,190,h-120,ac)+line(f"M60 60H250V{h-60}H60Z",5)+line(f"M72 72H238V{h-72}H72Z",2,PAPER,0.8)+text(zh,"ming",130,155,290,PAPER)+"".join(text(q,"felli",40,155,364+n*44,PAPER,0,maxw=150) for n,q in enumerate(en.split()))+seal(155,h-160,0.9,num(i) if i<10 else "",CIN)+(text(num(i)[0],"ming",28,155,h-164,PAPER)+text(num(i)[1],"ming",28,155,h-136,PAPER) if i>9 else "")
    b+=line(f"M300 {690}H{w-70}",16,INK)+line(f"M300 {690}H{w-70}",10,WD)+keyband(60+190,h-90,w-310,30,ac,PAPER)+line(f"M250 {h-90}H{w-60}V{h-60}H250Z",3.5)
    for j,(pz,pe,fn,nz,ne) in enumerate(L):
        x=480+j*433; b+=circle(x,400,206,mix(PAPER,(OCH,CELA,AZL)[j],0.32),1,f'stroke="{INK}" stroke-width="3"')+circle(x,400,196,"none",1,f'stroke="{INK}" stroke-width="1.2" stroke-opacity="0.6"')+em(fn(),x,452,0.44)
        b+=shp(rr(x-(92 if len(pz)<2 else 130),86,184 if len(pz)<2 else 260,58,29),ac,3.4)+text(f"{pz}  {pe}","mingr",27,x,125,PAPER,0.02,maxw=220)+text(nz,"ming",40,x,752,INK,0.06,maxw=390)+text(ne,"felli",30,x,794,ac,0.01,maxw=390)
        if j<2: b+=path(f"M{x+206} 400H{x+227}",stroke=INK,w=3)+path(f"M{x+212} 392L{x+224} 400L{x+212} 408",stroke=INK,w=3)
    return b
# =============== people, animals, plants, buildings as loose pieces ===============
LN=lambda c="#e3b062",ch="",s=0.3: g(lantern(0,0,s,c,True,ch),"translate(24 -36)")
def P_(**k): return put_(k.pop("x",500),k.pop("y",950),k.pop("h",880),**k)
def herd(): return g(buffalo("#5c6063"),"translate(500 940) scale(6.6)")+put_(450,690,400,top=CIN,bottom=IND,head="tufts",hs=1.3,seat=True,hip=(-2,-30),p1=(18,-6),p2=(12,-6),h1=(24,-66),h2=(20,-68),blush=True,roll=True,bare=True,front=line("M6 -66L34 -64",2.6,INK)+line("M6 -66L34 -64",1.4,GAM))
PEOPLE=[("night-watchman","更夫","Night watchman with lantern and bamboo clapper",lambda: P_(top="#4d6b63",bottom="#8f8a74",head="hat",hc="#b89a50",h1=(24,-50),h2=(16,-66),p1=(12,0),p2=(-14,0),sash=CIND,back=line("M16 -66L34 -78",2,WDL)+o_("M6 -74L22 -80L25 -70L9 -64Z",GAM,0.8),front=line("M24 -50V-40",1)+LN(ch="更"))),
("farmer","農夫","Farmer with a hoe on the shoulder",lambda: P_(top=OCH,bottom=IND,head="hat",roll=True,bare=True,h1=(16,-70),h2=(12,-52),p1=(12,0),p2=(-14,0),sash=SH,back=line("M22 -62L-34 -92",3.4,INK)+line("M22 -62L-34 -92",2,WDL)+o_("M-38 -98L-30 -94L-36 -74L-46 -78Z",IRON,0.9))),
("cook","廚娘","Cook with a steaming basket",lambda: P_(garb="dress",top=AZ,bottom="#b9683f",trim=SH,head="bun",h1=(22,-62),h2=(16,-60),apron=SH,front=g(steamer(),"translate(9 -84) scale(0.032)")+"".join(path(f"M{20+i*5} -84q-3 -4 0 -7t0 -7",stroke="#a9b6b2",w=1.2,op=0.7) for i in range(3)))),
("spinner","紡婦","Woman at a spinning wheel",lambda: em(spinwheel(),400,620,0.8)+stool(800,950,2.0)+put_(810,950,720,flip=True,garb="dress",top=MAL,bottom=AZD,trim=SH,head="scarf",hc=CIN,seat=True,hip=(-4,-34),p1=(20,0),p2=(12,0),h1=(28,-56),h2=(34,-70))),
("peddler","貨郎","Peddler with two cabinets of small goods",lambda: g(em(peddler(),500,560,1.05),"")+put_(500,950,740,top=OCH,bottom=HEMP,head="cloth",hc=IND,h1=(18,-92),h2=(-4,-84),p1=(14,0),p2=(-12,0),sash=CIN,roll=True,smile=1.1)),
("teacher","塾師","Village schoolteacher with an open book",lambda: P_(garb="robe",top="#4d6b63",trim=SH,head="fang",beard=True,age=2,wide=True,h1=(26,-62),h2=(30,-66),front=g(shp("M-9 -7L0 -5L9 -7V6L0 8L-9 6Z",WH,0.9)+line("M0 -5V8M-7 -3L-2 -2M-7 0L-2 1M2 -2L7 -3M2 1L7 0",0.5),"translate(32 -70)"))),
("pupil","學童","Pupil at a writing desk",lambda: stool(370,940,2.2)+kid(360,940,720,seat=True,hip=(-2,-30),p1=(18,0),p2=(12,0),top=AZ,bottom=OCH,h1=(26,-48),h2=(20,-46),front=line("M27 -46L31 -62",1.6,WDL),tilt=8)+tbl(400,940,470,250,WD)+shp("M560 676L720 670L736 690L556 696Z",WH,6)+em(desk_set(),800,640,0.13)),
("tea-seller","茶娘","Tea seller with a pot and cups",lambda: P_(garb="dress",top=CIN,bottom=IND,trim=SH,head="bun",h1=(24,-66),h2=(18,-52),apron=SH,front=g(teapot(),"translate(17 -87) scale(0.03)")+shp("M8 -52H34L32 -48H10Z",WDL,0.9)+"".join(o_(f"M{12+i*8} -57h6l-1.4 5h-3.2Z",PORC,0.7) for i in range(3)))),
("herd-boy","牧童","Herd boy playing a flute on a buffalo",herd),
("opera-general","武生","Opera performer with flags and a spear",lambda: actor(500,950,760,False,CIN,GAM,GAM,h1=(26,-76),h2=(-18,-60),p1=(16,0),p2=(-10,0),front=line("M10 -84L52 -58",1.6,WDL)+o_("M50 -60l10 3l-6 5Z","#c7ccc6",0.6))),
("porter","挑夫","Porter with two baskets of fruit and greens",lambda: P_(h=820,top=MAL,bottom=HEMP,head="hat",roll=True,h1=(16,-86),h2=(-12,-84),p1=(14,0),p2=(-14,0),sash=OCHD,front=pole(basket(24,20,28,"".join(circle(x,-2,4,c,1,f'stroke="{INK}" stroke-width="0.8"') for x,c in((-7,CIN),(0,GAM),(7,CIN)))),basket(24,20,28,blob(0,-3,11,7,MALL,2,0.9,8)),L=42))),
("boatman","船夫","Boatman in a straw rain cape",lambda: put_(690,760,560,flip=True,top=IND,bottom=HEMP,head="hat",cape=True,h1=(16,-72),h2=(18,-50))+em(sampan(),500,660,1.0)),
("monk","行者","Temple attendant striking a wooden fish",lambda: P_(garb="monk",top="#b9a88c",hc=OCH,head="bald",wide=True,h1=(24,-66),h2=(22,-54),p1=(10,0),p2=(-12,0),back=o_("M20 -58C20 -66 34 -68 38 -60C42 -52 36 -46 28 -47C22 -48 19 -52 20 -58Z","#a9683d",0.9)+line("M29 -53H37",1.6),front=line("M24 -67L38 -68",1.6,WDL)+circle(39,-68,2.6,OCHD,1,f'stroke="{INK}" stroke-width="0.7"'))),
("scholar","讀書人","Scholar with a fan",lambda: P_(garb="robe",top="#5b6f8c",trim=SH,head="futou",beard=True,wide=True,h1=(22,-62),h2=(12,-52),front=o_("M22 -63L16 -84C24 -92 36 -90 42 -80Z",SH,0.9)+line("M22 -63L21 -87M22 -63L27 -89M22 -63L33 -88M22 -63L38 -84",0.6)))]
NATURE=[("buffalo","水牛","Water buffalo",lambda: g(buffalo("#5c6063"),"translate(480 830) scale(7.6)")),("rooster-and-hens","雞群","Rooster, hen and chicks",lambda: g(rooster(),"translate(330 780) scale(9)")+g(hen(),"translate(690 840) scale(7)")+"".join(g(hen("#f0cf7a"),f"translate({x} {y}) scale(3)") for x,y in((470,900),(580,930),(850,910)))),
("sheep","羊","Sheep",lambda: g(sheep(),"translate(480 800) scale(14)")),("ducks","鴨","Two ducks",lambda: g(duck(SH),"translate(330 560) scale(10)")+g(duck("#c9b38f","#3b6a58"),"translate(640 820) scale(9)")),("pig","豬","Black pig",lambda: g(pig(),"translate(480 740) scale(12)")),("dog","犬","Dog",lambda: g(dog(),"translate(500 850) scale(12)")),
("willow","柳","Willow",lambda: willow(480,950,820,4,w=4)),("pine","松","Pine",lambda: pine(520,950,820,3)),("bamboo","竹","Bamboo",lambda: bamboo(420,950,860,4,3,gap=70,w=26)),("plum-branch","梅","Plum in blossom with snow",lambda: bare(480,960,800,7,"#4b3c42",5,34,8,blossom="#d9604a",snow=True)),
("banana-and-rock","芭蕉與石","Banana plant and garden rock",lambda: banana(430,930,700,3)+rock(700,940,320,300,ln=7)),("round-earth-building","圓土樓","Round earth building",lambda: tulou(500,700,860,400)),("stilt-house","吊腳樓","Stilt house",lambda: stilt(500,820,2.8)),("village-stage","戲臺","Village stage",lambda: stage(500,860,1.42))]
def stage(x,y,s): return g(rect(-250,-330,500,330,"#7a2b26")+"".join(line(f"M{-230+i*32} -318V0",3,"#4a1a1a",0.6) for i in range(15))+rect(-240,-330,480,60,GAM)+"".join(path(f"M{-240+i*48} -330h48v34q-24 34 -48 0Z",(CIN,MAL,AZ)[i%3],INK,3) for i in range(10))+shp(rr(-168,-250,336,56,3),AZD,4)+text("臺舞歌","ming",42,0,-206,GAM,0.4)+col_(-254,-350,-10,24,CIN)+col_(254,-350,-10,24,CIN)+shp("M-300 -14H300L320 32H-320Z","#a9744a",5)+line("M-304 8H304",3)+roof(-264,-344,528,104,60,64,40,TIL,ends="owl",ridge=16)+"".join(lantern(q,-322,0.5,CIN,False) for q in(-190,-110,110,190)),f"translate({x} {y}) scale({s})")
# =============== scenes: desktop keeps the left quiet, mobile keeps the bottom quiet ===============
def fade_(x,y,w,h,c,to=0,hz=True): u,d=lin([(0,c,1),(1,c,to)],*( (0,0,1,0) if hz else (0,1,0,0))); return d+rect(x,y,w,h,u)
def place(D,w,h,gy,art,s=1.0,mx=None): return g(art,f"translate({f(w-1080*s-(-40 if D else 0)) if D else f(540-540*s)} {f(gy)}) scale({f2(s)})")
def s_canal(w,h,D):
    gy=700 if D else 940; b=sky(w,gy+20,[(0,"#8fb7c4",1),(0.6,"#f0d9bb",1),(1,"#f9ecd2",1)])+glow(w*0.42,gy-150,420,"#fff3d0",0.9)+circle(w*0.42 if D else 250,gy-210,46,CIN,1,f'stroke="{INK}" stroke-width="3"')+path(hills(w,gy-150,60,4),"#a9c3b8",INK,1.8)+fogbank(w,gy-90,110,"#fdf3df",0.9,4)
    hs=lambda x,wd,hh,st=1: rect(x,-hh,wd,hh,SH)+line(f"M{x} 0V{-hh}H{x+wd}V0",3.6)+(roof(x,-hh*0.52,wd,28,2,18,4,TIL,ridge=6,ln=3.4) if st==2 else "")+"".join(lattice(x+wd*(0.12+0.44*i),-hh+22,wd*0.32,hh*0.2,"grid",WDD,"#f8dfa0",3,5,cell=13) for i in range(2))+roof(x,-hh,wd,64,14,20,8,TIL,ridge=11,ln=3.6)
    a=hs(150,170,310,2)+hs(312,150,240)+horsehead(452,0,180,320,3)+hs(640,190,300,2)+hs(820,170,250)+hs(980,160,320,2)+hs(1130,180,260)+"".join(door(x,-90,q,90,WD,False,WDD,pegs=False) for x,q in((200,66),(680,70),(870,64),(1010,70)))+shp(rr(326,-94,120,94,1),"#4a352a",3)+banner(480,-200,38,130,"茶館",AZD)+"".join(lantern(x,-146,0.36,CIN,False) for x in(300,660,850))
    a+=shp("M110 -4H1400V56H110Z","#b9bab0",3.6)+brick(112,-2,1290,56,64,19,"#b0b2a8",4,1.6,0.6)
    if D: b+=shp(f"M-20 {gy-8}H700V{gy+12}H-20Z","#b9bab0",2.4)+"".join(g(hs(0,150,150+i%2*40),f"translate({40+i*110} {gy-6}) scale(0.5)") for i in range(6))+fogbank(w*0.62,gy-50,90,"#fdf3df",0.85,9)
    b+=place(D,w,h,gy,a,1.05)+water(w,gy+52,h-gy,7,["#fdf3df","#7fa6b0","#4d7f92"],120)
    ax=w-1080 if D else 0; b+="".join(g("".join(shp(f"M{i*22} {i*15-46}H{120+i*22}V{i*15-24}H{i*22}Z","#cfd0c6",3) for i in range(5)),f"translate({ax+210} {gy+48})") for _ in(0,))+put_(ax+262,gy+34,110,garb="dress",top=CIN,bottom=AZD,head="scarf",hc=OCH,hip=(-8,-34),lean=26,h1=(22,-22),h2=(18,-20),p1=(8,0),p2=(-6,0))
    x,y=(w-560,gy+210) if D else (620,gy+200); b+=put_(x+92,y+52,200,flip=True,top=IND,bottom=HEMP,head="hat",h1=(16,-72),h2=(18,-50))+em(sampan(),x,y,0.42)+willow(ax+50 if D else 70,gy+70,520,5)+"".join(g(duck(c),f"translate({x+q} {y+z}) scale(1.3)") for q,z,c in((330,30,SH),(400,64,"#c9b38f")))
    return b
def s_terraces(w,h,D):
    gy=560 if D else 800; b=sky(w,gy+60,[(0,"#8fc3cf",1),(1,"#f7efcf",1)])+"".join(cloud(x,y,s,WH,INK,2.6) for x,y,s in((w*0.2,110,0.8),(w*0.62,170,0.6),(w*0.9,90,0.7)))+path(hills(w,gy-170,110,3,9),"#8fb59b",INK,2.2)+fogbank(w,gy-90,120,WH,0.8,6)+path(hills(w,gy-60,60,8,8),"#6f9f7c",INK,2.4)
    for i in range(6):
        y=gy+i*(56 if D else 70)-20; r=rnd(i*5+2); P=[(-60+k*(w+120)/10,y+18*math.sin(k*0.9+i)+r.uniform(-6,6)) for k in range(11)]; q=smooth(P,False,1.0); b+=path(q+f"L{w+60} {h+60}L-60 {h+60}Z",mix("#cfe3d2","#8fb9b4",i/6) if i%2 else mix("#b8d29a","#8fae5d",i/6),INK,3)+path(q,stroke=INK,w=14)+path(q,stroke="#7fa15a",w=9)
        if i%2==0: b+="".join(rice(60+k*52,y+38+(k*7%11),0.9,"#6f9a4a",k) for k in range(int(w/52)) if (k+i)%4 and (not D or k*52>w*0.46))
    ax=w-1080 if D else 0; b+=stilt(ax+760,gy+16,1.5)+stilt(ax+980,gy-30,0.9)+bamboo(ax+560,gy+10,240,3,2,gap=16,w=7)+leafy(ax+930,gy+30,230,4)+smoke_(ax+800,gy-270,1.0,SH,0.8)
    yb=gy+330 if D else gy+430; b+=oval(ax+520,yb+30,460,46,"#cfe3dc",0.7)+g(buffalo("#5c6063"),f"translate({ax+700} {yb+20}) scale(3.6)")+em(g(curved_plough(),"translate(1000 0) scale(-1 1)"),ax+400,yb-74,0.3)+put_(ax+262,yb+30,390,top=OCH,bottom=IND,head="hat",roll=True,bare=True,h1=(20,-62),h2=(24,-60),lean=12,p1=(16,0),p2=(-14,0),sash=SH)+line(f"M{ax+340} {yb-206}C{ax+440} {yb-330} {ax+560} {yb-330} {ax+660} {yb-210}",2.8)
    return b+("" if D else fade_(0,h-520,w,520,"#8fb08a",0,False))
def rain(w,h,n,seed,op=0.5,c="#e9f1ee"): r=rnd(seed); return "".join(line(f"M{f(x)} {f(y)}l-7 {f(l)}",2,c,op) for x,y,l in((r.uniform(0,w),r.uniform(0,h),r.uniform(26,60)) for _ in range(n)))
def skyw(w,h,D,wet=True):
    gy=790 if D else 1010; ax=w-1000 if D else 90; b=rect(0,0,w,h,"#cdbf9f"); W_=880; x0,x1=ax,ax+W_
    b+=rect(x0,0,W_,gy,"#8fa3a1")+rect(x0,0,W_,150,"#b9c9c6")
    b+=roof(x0-30,196,W_+60,96,0,20,2,TIL,ridge=0.1)+rect(x0,206,W_,gy-206,"#5b3f30",0,0.94)+"".join(lattice(x0+40+i*205,300,185,330,("step","lantern","step","lantern")[i],WD,"#f3d99a",5,9) for i in range(4))+"".join(shp(rr(x0+40+i*205,640,185,gy-650,2),WDD,3.6)+sprig(x0+132+i*205,700,0.9,WDL) for i in range(4))
    b+=lantern(x0+440,230,1.0,CIN,True,"福")+shp(f"M{x0-40} {gy}H{x1+40}V{gy+26}H{x0-40}Z","#c9c6b8",4)
    b+=rect(-10,gy+26,w+20,h-gy,"#a9a898")+paving(w,gy+26,h,"#a9a898","#7f7e70",4,ax+440)+shp(f"M{x0+60} {gy+60}H{x1-60}L{x1+20} {gy+(200 if D else 260)}H{x0-20}Z","#8f9a94",4)+"".join(path(ell(x0+q*W_,gy+80+z,34,8),stroke="#e9f1ee",w=2.6,op=0.8) for q,z in((0.2,20),(0.36,70),(0.55,34),(0.7,90),(0.84,40),(0.48,100)))
    b+=jar(x0+150,gy+130,1.9,"#6d7f86",body=path("M-30 -60C-10 -70 10 -50 32 -62",stroke=WH,w=3,op=0.6))+"".join(path(f"M{x0+150} {gy-52}Q{x0+150+q*0.4:.0f} {gy-120} {x0+150+q} {gy-150-abs(q)*0.2:.0f}",stroke=INK,w=8)+path(f"M{x0+150} {gy-52}Q{x0+150+q*0.4:.0f} {gy-120} {x0+150+q} {gy-150-abs(q)*0.2:.0f}",stroke=MAL,w=4.5)+shp(ell(x0+150+q,gy-156-abs(q)*0.2,56,15),MAL,3.4) for q in(-66,64))+lotus(x0+150,gy-60,2.6)+banana(x1-140,gy+90,420,3)+rock(x1-50,gy+110,130,120)
    return b,gy,ax,x0,x1
def s_skywell(w,h,D):
    b,gy,ax,x0,x1=skyw(w,h,D); b+=col_(x0+4,0,gy+40,40,"#7a3b2f")+col_(x1-4,0,gy+40,40,"#7a3b2f")+stool(x0+400,gy+24,1.4)+put_(x0+400,gy+24,330,garb="dress",top=CIN,bottom=AZD,head="bun",seat=True,hip=(-4,-34),p1=(18,0),p2=(12,0),h1=(24,-56),h2=(20,-52),tilt=-8)+kid(x0+540,gy+24,210,flip=True,top=GAM,bottom=MAL,h1=(20,-84),h2=(14,-60))+clip(f"M{x0} 0H{x1}V{h}H{x0}Z",g(rain(900,h,170,5,0.6),f"translate({x0} 0)"))
    b+="".join(line(f"M{x0+20+i*46} 214V{gy+80}",3,"#eef5f2",0.5) for i in range(19))
    return b+(rect(0,0,x0-24,h,"#e6d9b8")+fade_(x0-64,0,40,h,"#6b4a38",0.4)+col_(x0-30,0,h,60,"#7a3b2f",False)+(speckle(x0-60,h,4,120,["#b9a98a"],(1,3),(0.1,0.3))) if D else fade_(0,h-560,w,560,"#a9a898",0,False))
def s_lantern(w,h,D):
    gy=780 if D else 1050; b=sky(w,gy,[(0,"#0f1a36",1),(0.6,"#2c3a63",1),(1,"#6b4a66",1)])+stars(w,gy*0.5,90,5)+moon(w*0.3 if D else 220,150,56); nt=lambda c: mix(c,"#1a2340",0.45); ax=w-1080 if D else 0
    b+=(shop(40,gy,300,300,54,mix(TIL,"#1a2340",0.62),"#434a69",wc="#c9945a",wood_="#221c26")+shop(360,gy,330,340,58,mix(TIL,"#1a2340",0.62),"#434a69",wc="#c9945a",wood_="#221c26")+"".join(door(q,gy-150,110,150,"#4b2524",frame="#221c26") for q in(140,470)) if D else "")
    b+=shop(ax-40,gy,380,470,72,nt(TIL),"#8b7f7a",wc="#ffd38a",wood_="#3a2620")+shop(ax+350,gy,360,400,66,nt(TIL),"#9a8b7c",wc="#ffd38a",wood_="#3a2620",win="step")+shop(ax+720,gy,420,500,76,nt(TIL),"#8b7f7a",wc="#ffd38a",wood_="#3a2620",win="lantern")
    b+=door(ax+60,gy-190,180,190,"#5a2a26",frame="#2b1c20")+door(ax+830,gy-200,190,200,"#5a2a26",frame="#2b1c20")+rect(ax+370,gy-170,320,170,"#f3c878")+"".join(line(f"M{ax+370+i*53} {gy-170}V{gy}",5,"#3a2620") for i in range(7))+rect(-10,gy,w+20,h-gy,"#26304e")+paving(w,gy,h,"#26304e","#141b33",5,ax+540)+pool(ax+540,gy+60,620,"#ffb95a",0.6)
    for y,s,n in((gy-520,0.9,8),(gy-400,1.15,7)): x0=ax-40; b+=path(f"M{x0} {y-30}Q{ax+540} {y+70} {ax+1140} {y-30}",stroke=INK,w=4)+"".join(lantern(ax-0+(i+0.5)*1080/n,y+44-(abs(i+0.5-n/2)/(n/2))**2*62,s*0.66,(CIN,GAM,"#d9724a",MAL)[(i+n)%4],True,"福春喜燈壽月吉"[i] if n==7 else "") for i in range(n))
    b+=g(g(fish_(CIN),"scale(4.4)")+line("M0 26V150",6,WDL)+glow(0,0,150,"#ffb95a",0.6),f"translate({ax+300} {gy-60})")+put_(ax+280,gy+150,320,top=AZ,bottom=IND,head="cloth",hc=GAM,h1=(12,-76),h2=(8,-64))+put_(ax+470,gy+170,340,garb="dress",top=CIN,bottom=GAM,head="bun",wide=True,h1=(16,-60),smile=1.1)+kid(ax+590,gy+176,230,top=GAM,bottom=MAL,h1=(22,-62),front=line("M22 -62L40 -72",1.6,WDL)+line("M40 -72V-60",0.8)+g(lantern(0,0,0.24,CIN,True),"translate(40 -58)"))+put_(ax+760,gy+160,340,flip=True,garb="robe",top="#5b6f8c",head="futou",beard=True,wide=True)+put_(ax+900,gy+140,310,flip=True,garb="dress",top=MAL,bottom=AZD,head="bun",h1=(20,-84))
    return b+("" if D else fade_(0,h-460,w,460,"#141b33",0,False))
def dim_(x,y,w,h,c,op): return rect(x,y,w,h,c,0,op)
def snow(w,h,n,seed): r=rnd(seed); return "".join(circle(r.uniform(0,w),r.uniform(0,h),r.uniform(2,6),WH,round(r.uniform(0.5,0.95),2)) for _ in range(n))
def snowlion(x,y,s):                                                                                             # winter parties in the Song capital built lions of snow, not snowmen
    P=[(62*math.cos(TAU*i/12),-168+58*math.sin(TAU*i/12)) for i in range(12)]; L="#c3ccd2"
    return g(shp("M66 -30C110 -40 116 -90 88 -112C112 -118 132 -86 122 -52C114 -20 90 -6 66 -8Z",WH,4)+shp("M-66 0C-92 -70 -62 -140 0 -146C62 -140 92 -70 66 0Z",WH,4)+shp(rr(-50,-74,38,76,14),WH,4)+shp(rr(12,-74,38,76,14),WH,4)+line("M-40 -8v8M-28 -8v8M22 -8v8M34 -8v8",3)+"".join(circle(a,c,24,WH,1,f'stroke="{INK}" stroke-width="4"')+path(f"M{f(a-9)} {f(c)}a9 9 0 1 1 9 9",stroke=L,w=4) for a,c in P)+circle(0,-168,54,WH,1,f'stroke="{INK}" stroke-width="4"')+circle(-20,-178,7,INK)+circle(20,-178,7,INK)+line("M-34 -196q12 -10 24 0M10 -196q12 -10 24 0",5)+shp("M-13 -160Q0 -170 13 -160Q8 -148 0 -147Q-8 -148 -13 -160Z",INK,2)+line("M0 -147V-140M-22 -140Q-10 -128 0 -140Q10 -128 22 -140",4)+path("M-52 -118Q0 -92 52 -118",stroke=INK,w=15)+path("M-52 -118Q0 -92 52 -118",stroke=CIN,w=9)+circle(0,-98,14,GAM,1,f'stroke="{INK}" stroke-width="4"')+line("M-6 -96H6",3),f"translate({x} {y}) scale({s})")
def s_snow(w,h,D):
    gy=760 if D else 990; ax=w-1080 if D else 0; b=sky(w,gy,[(0,"#8fa3b8",1),(1,"#e3e4de",1)])+path(hills(w,gy-280,70,6,8),"#c3ccd2",INK,2)+fogbank(w,gy-250,120,WH,0.7,5); wl=mix(BRK,"#7d86a0",0.2)
    b+=bare(ax+120,gy-10,620,7,"#4b3c42",5,32,6,snow=True)+brick(-10,gy-210,w+20,216,48,19,wl,3,1.6,0.45)+roof(-20,gy-206,w+40,36,2,20,2,TIL,ridge=12)+shp(f"M-20 {gy-250}"+"".join(f"q{(w+40)/24:.1f} -16 {(w+40)/12:.1f} 0" for _ in range(12))+f"V{gy-218}H-20Z",WH,3)
    x=ax+480; b+=brick(x,gy-310,390,314,42,18,mix(wl,"#ffffff",0.08),6,1.6,0.5)+line(f"M{x} {gy}V{gy-310}H{x+390}V{gy}",4)+roof(x,gy-310,390,104,22,36,12,TIL,ends="kick")+shp(f"M{x+16} {gy-416}C{x+100} {gy-440} {x+290} {gy-440} {x+374} {gy-416}L{x+400} {gy-352}C{x+330} {gy-366} {x+290} {gy-340} {x+230} {gy-356}S{x+110} {gy-338} {x+70} {gy-356}S{x+10} {gy-346} {x-10} {gy-352}Z",WH,3.4)
    b+=door(x+96,gy-240,200,236,CIND,True,WDD,0.42,"#f0b765",True)+signb(x+196,gy-286,150,38,"平安")+couplet(x+36,gy-232,40,196,"福滿人間")+couplet(x+318,gy-232,40,196,"春歸大地")+lantern(x+66,gy-300,0.56,CIN,True)+lantern(x+330,gy-300,0.56,CIN,True)+pool(x+196,gy-60,260,"#ffcf7a",0.6)
    b+=path(f"M-20 {gy-8}C{w*0.2:.0f} {gy-26} {w*0.4:.0f} {gy+6} {w*0.6:.0f} {gy-8}S{w*0.9:.0f} {gy-22} {w+20} {gy-6}V{h+20}H-20Z",WH,INK,3.6)+"".join(path(f"M{f(rnd(i).uniform(0,w))} {f(gy+40+i*26)}q60 -12 120 0",stroke="#c3ccd2",w=3,op=0.8) for i in range(12))
    b+=snowlion(ax+300,gy+140,1.0)
    b+=kid(ax+470,gy+150,250,flip=True,top=CIN,bottom=AZ,h1=(24,-60),h2=(26,-54))+kid(ax+150,gy+140,230,top=GAM,bottom=MAL,h1=(18,-70),h2=(22,-60))+put_(ax+690,gy+16,250,garb="dress",top="#6b3a44",bottom=IND,head="bun",age=2,h1=(16,-58))+put_(ax+950,gy+90,310,flip=True,top=IND,bottom=HEMP,head="scarf",hc=OCH,h1=(20,-46),h2=(14,-60),lean=8,back=line("M10 -70L34 -10",3,INK)+line("M10 -70L34 -10",1.5,WDL)+o_("M30 -14L20 0H48L38 -13Z",STRAW,0.9))
    return b+snow(w,h,170,8)
def s_harvest(w,h,D):
    gy=700 if D else 930; ax=w-1080 if D else 0; b=sky(w,gy,[(0,"#7fb3cc",1),(0.7,"#f3dfae",1),(1,"#f7e6bc",1)])+path(hills(w,gy-250,120,6,9),"#c98f5e",INK,2.2)+fogbank(w,gy-190,110,"#fbeecb",0.8,3)+path(hills(w,gy-120,60,12,8),"#a9a45a",INK,2.6)+"".join(cloud(x,y,s,WH,INK,2.6) for x,y,s in((w*0.16,130,0.8),(w*0.5,90,0.6)))
    b+=tulou(ax+720,gy+16,560,260)+(tulou(ax+190,gy-40,230,110) if D else "")+smoke_(ax+640,gy-350,1.0,SH,0.8)+path(f"M-20 {gy-10}C{w*0.3:.0f} {gy-50} {w*0.6:.0f} {gy+30} {w+20} {gy}V{h+20}H-20Z","#e6c987",INK,4)+"".join(rice(x,gy+(x*13%28)-4,1.3,"#d9a33a",x,True) for x in range(20,w,44) if not (ax+430<x<ax+1010))
    for i,(x,y,rx,c) in enumerate(((ax+230,gy+150,210,GAM),(ax+640,gy+190,240,"#c4412d"),(ax+900,gy+110,150,"#f0dfae"))): b+=shp(ell(x,y,rx,rx*0.2),STRAW,5)+shp(ell(x,y,rx*0.9,rx*0.165),c,3)+"".join(line(f"M{f(x-rx*0.7+k*rx*0.24)} {f(y-rx*0.06)}l{rx*0.1:.1f} {rx*0.12:.1f}",3,mix(c,INK,0.3),0.6) for k in range(6))
    b+=put_(ax+400,gy+196,350,top=OCH,bottom=IND,head="hat",roll=True,h1=(24,-50),h2=(16,-60),lean=8,p1=(12,0),p2=(-10,0),back=line("M12 -66L44 -22",3,INK)+line("M12 -66L44 -22",1.6,WDL)+o_("M38 -28L54 -18L50 -12L34 -22Z",WDL,0.9))+put_(ax+860,gy+230,340,flip=True,garb="dress",top=CIN,bottom=AZD,head="scarf",hc=SH,h1=(24,-66),h2=(20,-60),front=o_("M6 -64C10 -72 40 -74 46 -68C40 -58 14 -56 6 -64Z",STRAW,0.9)+"".join(circle(18+i*6,-78-(i%2)*6,1.4,GAM) for i in range(4)))+kid(ax+90,gy+230,240,top=MAL,bottom=OCH,h1=(18,-84))+g(rooster(),f"translate({ax+560} {gy+280}) scale(2)")+g(hen(),f"translate({ax+680} {gy+300}) scale(1.8)")
    return b+("" if D else fade_(0,h-520,w,520,"#e6c987",0,False))
SCENES=[("canal-town-dawn","水鄉清晨","Canal town at dawn: white houses, water steps and an awning boat",s_canal,[TR,TE,NA]),("spring-ploughing","梯田春耕","Terraced paddies in spring with stilt houses and a buffalo",s_terraces,[NA,RE,GR]),("rain-in-the-skywell","天井聽雨","Rain falling into a Huizhou skywell",s_skywell,[TS,HE,NA]),("lantern-festival","元宵燈市","Lantern Festival street at night",s_lantern,[CR,TE,HE]),("first-snow","雪後小院","Northern lane after the first snow",s_snow,[TE,HE,GR]),("autumn-harvest","秋收曬場","Drying the harvest in front of an earth building",s_harvest,[NA,TE,GR])]
# =============== posters ===============
def pframe(w,h,seed,c=PAPER): return rect(0,0,w,h,c)+speckle(w,h,seed,420,["#8a6b3c","#5d4527"],(0.8,2.8),(0.05,0.2))+line(f"M30 30H{w-30}V{h-30}H30Z",6)+line(f"M46 46H{w-46}V{h-46}H46Z",2.4)
def ring_text(ch,font,size,x,y,r,a,fill): t=math.radians(a-90); return g(text(ch,font,size,0,size*0.36,fill),f"translate({f(x+r*math.cos(t))} {f(y+r*math.sin(t))}) rotate({f(a if -90<=((a+180)%360-180)<=90 else a+180)})")
ICONS=[lanternE,stone_mill,night_gong,curved_plough,steamer,spinwheel,steelyard,stitched,teapot,lambda: g(buffalo("#5c6063"),"translate(480 830) scale(7.6)"),lambda: g(rattle(),""),bean_lamp]
def sector(x,y,r0,r1,a0,a1,c,w=3): P=lambda r,a: (x+r*math.cos(math.radians(a-90)),y+r*math.sin(math.radians(a-90))); (a,b_),(c1,d_),(e,f_),(g_,h_)=P(r0,a0),P(r1,a0),P(r1,a1),P(r0,a1); return path(f"M{f(a)} {f(b_)}L{f(c1)} {f(d_)}A{r1} {r1} 0 0 1 {f(e)} {f(f_)}L{f(g_)} {f(h_)}A{r0} {r0} 0 0 0 {f(a)} {f(b_)}Z",c,INK,w)
def q_hours():
    w,h=1600,2000; x,y=800,1052; b=pframe(w,h,3)+text("十二時辰","ming",146,800,212,INK,0.14)+text("One day in twelve double hours","felli",52,800,284,CIND,0.02); day=["#26335c","#2f3f6b","#5a5f8c","#e2a07a","#f3cf8a","#f6dd9e","#f8e5ac","#f6dd9e","#f3cf8a","#dc8a5e","#5b4a78","#2f3c66"]
    for i in range(12):
        a=i*30; dk=i in(0,1,2,10,11); fg=PAPER if dk else INK; b+=sector(x,y,430,660,a-15,a+15,day[i])+sector(x,y,250,430,a-15,a+15,mix(day[i],PAPER,0.55),2.4); t=math.radians(a-90)
        b+=ring_text(PLATES[i][1],"ming",96,x,y,574,a,fg)+ring_text(PLATES[i][5],"fellr" if "fellr" in SK.FAM else "body",25,x,y,478,a,fg)+em(ICONS[i](),x+344*math.cos(t),y+344*math.sin(t),0.125)
        b+=ring_text(PLATES[i][2],"kai",38,x,y,698,a,INK)
    b+=circle(x,y,250,"#1f2c52",1,f'stroke="{INK}" stroke-width="5"')+clip(ell(x,y,246,246),rect(x-250,y,500,260,"#f3cf8a")+g(stars(490,230,46,4),f"translate({x-245} {y-245})")+path(f"M{x-260} {y+30}q65 -70 130 0t130 0t130 0t130 0V{y+260}H{x-260}Z","#5e9478",INK,4)+g(moon(0,0,54),f"translate({x} {y-130})")+circle(x,y+140,62,CIN,1,f'stroke="{INK}" stroke-width="4"'))+circle(x,y,250,"none",1,f'stroke="{INK}" stroke-width="6"')
    b+=text("子時居上，順時針而行；每一時辰合今約兩小時","kai",36,800,1826,INK,0.04)+text("Midnight at the top, read clockwise. Equal two-hour spans are the later convention.","felli",34,800,1874,INK,0.01)+keyband(120,1904,1360,30,AZD,PAPER)
    return b
def q_houses():
    w,h=1600,2140; b=pframe(w,h,5)+text("鄉土建築十二式","ming",120,800,200,INK,0.1)+text("Twelve ways to build a home, a street and a bridge","felli",50,800,272,CIND,0.02)
    LABELS[0]=False
    for i,H in enumerate(HOUSES): x,y=90+(i%3)*484,330+(i//3)*430; b+=g(clip(f"M0 0H{W0}V{H0}H0Z",g(H[6](),"")),f"translate({x} {y}) scale({452/W0:.4f})")+line(f"M{x} {y}h452v{452*H0/W0:.0f}h-452Z",5)+text(H[1],"ming",35,x+226,y+404,INK,0.06)
    LABELS[0]=True
    return b+keyband(90,2068,1420,26,OCHD,PAPER)
ST=[("立春","Start of Spring","2/4"),("雨水","Rain Water","2/19"),("驚蟄","Insects Awaken","3/6"),("春分","Spring Equinox","3/21"),("清明","Clear and Bright","4/5"),("穀雨","Grain Rain","4/20"),("立夏","Start of Summer","5/6"),("小滿","Grain Buds","5/21"),("芒種","Grain in Ear","6/6"),("夏至","Summer Solstice","6/21"),("小暑","Minor Heat","7/7"),("大暑","Major Heat","7/23"),("立秋","Start of Autumn","8/8"),("處暑","End of Heat","8/23"),("白露","White Dew","9/8"),("秋分","Autumn Equinox","9/23"),("寒露","Cold Dew","10/8"),("霜降","Frost Descends","10/23"),("立冬","Start of Winter","11/7"),("小雪","Minor Snow","11/22"),("大雪","Major Snow","12/7"),("冬至","Winter Solstice","12/22"),("小寒","Minor Cold","1/6"),("大寒","Major Cold","1/20")]
def q_terms():
    w,h=1600,2000; x,y=800,1040; b=pframe(w,h,9)+text("二十四節氣","ming",140,800,226,INK,0.12)+text("Twenty-four solar terms for the farming year","felli",52,800,302,CIND,0.02); SC=["#b9d08e","#f2c765","#dc8f58","#a9bccb"]
    for i,(z,e,d) in enumerate(ST):
        a=i*15+7.5; c=SC[i//6]; b+=sector(x,y,452,668,a-7.5,a+7.5,mix(c,PAPER,0.12 if i%2 else 0.34),2.6)+"".join(ring_text(ch,"ming",50,x,y,(626-k*56) if -90<=((a+180)%360-180)<=90 else (570+k*56),a,INK) for k,ch in enumerate(z))+ring_text(d,"body",24,x,y,486,a,INK)
    cir=f"M{x-448} {y}A448 448 0 1 1 {x+448} {y}A448 448 0 1 1 {x-448} {y}Z"; q=[]
    q.append(rect(x,y-450,450,450,"#cfe3c4")+path(f"M{x} {y-60}q110 -60 230 -10t230 -10V{y}H{x}Z","#8fae5d",INK,4)+willow(x+352,y-40,230,4)+g(buffalo("#5c6063"),f"translate({x+210} {y-40}) scale(1.9)")+put_(x+104,y-34,150,top=OCH,bottom=IND,head="hat",h1=(20,-62)))
    q.append(rect(x,y,450,450,"#f6dd9e")+path(f"M{x} {y+210}q110 -40 230 0t230 0V{y+450}H{x}Z","#7fb39a",INK,4)+circle(x+120,y+90,44,CIN,1,f'stroke="{INK}" stroke-width="4"')+"".join(rice(x+40+k*42,y+258+(k%3)*22,1.8,"#5e8a45",k) for k in range(9))+put_(x+190,y+300,190,flip=True,top=AZ,bottom=HEMP,head="hat",lean=30,hip=(-6,-46),h1=(26,-22),h2=(22,-20)))
    q.append(rect(x-450,y,450,450,"#f0c99a")+path(f"M{x-450} {y+200}q110 -40 230 0t230 0V{y+450}H{x-450}Z","#d9a33a",INK,4)+"".join(rice(x-330+k*40,y+230+(k%3)*18,1.8,"#b9862a",k,True) for k in range(8))+put_(x-130,y+300,200,garb="dress",top=CIN,bottom=AZD,head="scarf",hc=SH,h1=(24,-60),front=o_("M6 -58C10 -66 40 -68 46 -62C40 -52 14 -50 6 -58Z",STRAW,0.9)))
    q.append(rect(x-450,y-450,450,450,"#ccd6dc")+path(f"M{x-450} {y-70}q110 -50 230 -10t230 -10V{y}H{x-450}Z",WH,INK,4)+bare(x-60,y-40,270,7,"#4b3c42",5,30,-6,blossom="#d9604a",snow=True)+thatch(x-330,y-170,170,80,24,20,ln=4)+shp(f"M{x-320} {y-168}H{x-170}V{y-60}H{x-320}Z","#ead9b4",4)+door(x-270,y-130,46,70,WDL,False,pegs=False)+kid(x-120,y-24,110,top=CIN,bottom=AZ)+g(snow(440,400,60,3),f"translate({x-445} {y-440})"))
    b+=clip(cir,"".join(clip(f"M{x+dx} {y+dy}h450v450h-450Z",z) for z,(dx,dy) in zip(q,((0,-450),(0,0),(-450,0),(-450,-450))))+line(f"M{x} {y-450}V{y+450}M{x-450} {y}H{x+450}",5))+path(cir,stroke=INK,w=5)+circle(x,y,84,CIN,1,f'stroke="{INK}" stroke-width="5"')+circle(x,y,72,"none",1,f'stroke="{PAPER}" stroke-width="3"')+text("歲","ming",92,x,y+33,PAPER)
    b+="".join(text(z,"ming",60,px,py,INK) for z,px,py in(("春",1430,470),("夏",1430,1650),("秋",170,1650),("冬",170,470)))+text("日期為公曆約數，逐年或差一日","kai",36,800,1826,INK,0.04)+text("Dates are modern calendar equivalents and shift by a day or so from year to year.","felli",34,800,1876,INK,0.01)+keyband(120,1906,1360,28,MALD,PAPER)
    return b
def q_goods():
    w,h=1600,2140; b=pframe(w,h,11)+text("家什三十件","ming",130,800,206,INK,0.12)+text("Thirty things from house, yard and street","felli",50,800,278,CIND,0.02); L=[("stone-mill",),("kitchen-stove",),("steamer",),("bamboo-basket",),("water-buckets",),("abacus",),("steelyard",),("desk-set",),("brass-lock",),("oil-paper-umbrella",),("guqin",),("weiqi",),("kite",),("rattle-drum",),("round-fan",),("spinning-wheel",),("loom",),("canopy-bed",),("square-table",),("official-hat-chair",),("blue-and-white-vase",),("incense-burner",),("tiger-hat",),("rain-cape",),("wheelbarrow",),("sedan-chair",),("awning-boat",),("lantern",),("new-year-door",),("firecrackers",)]; T={t[0]:t for t in THINGS}; bg=["#ead9b4","#d9e0cc","#cfdce0","#ecd0bd"]
    for i,(k,) in enumerate(L): _,z,e,fn=T[k]; x,y=100+(i%5)*284,330+(i//5)*288; b+=shp(rr(x,y,264,268,3),bg[(i+i//5)%4],4)+line(rr(x+7,y+7,250,254,2),1.6,INK,0.5)+em(fn(),x+132,y+106,0.185)+text(z,"ming",30,x+132,y+226,INK,0.04,maxw=236)+text(e,"felli",22,x+132,y+252,CIND,0,maxw=240)
    return b+keyband(100,2068,1400,26,CIND,PAPER)
POSTERS=[("twelve-double-hours","十二時辰圖","The twelve double hours as a wheel, with one object for each",q_hours,(1600,2000),[WI,HE]),("twelve-buildings","鄉土建築圖譜","Twelve kinds of vernacular building on one sheet",q_houses,(1600,2140),[HE,CQ]),("twenty-four-solar-terms","二十四節氣圖","The twenty-four solar terms round four seasons of farm work",q_terms,(1600,2000),[NA,WI]),("thirty-household-things","家什三十件","Thirty household things with Chinese and English names",q_goods,(1600,2140),[CQ,HE])]
# =============== patterns, 800 x 800, seamless ===============
def tiled(b,s,n): return "".join(g(b,f"translate({i*s} {j*s})") for i in range(n) for j in range(n))
def wrap9(items):                                                                                                 # (x, y, r, body): repeat what crosses an edge
    return "".join(g(b,f"translate({f(x+dx)} {f(y+dy)})") for x,y,r,b in items for dx in(-800,0,800) for dy in(-800,0,800) if -r<x+dx<800+r and -r<y+dy<800+r)
def blossom(r,c="#d9604a"): return "".join(circle(r*0.62*math.cos(TAU*i/5-1.57),r*0.62*math.sin(TAU*i/5-1.57),r*0.44,c,1,f'stroke="{INK}" stroke-width="2.4"') for i in range(5))+circle(0,0,r*0.3,GAM,1,f'stroke="{INK}" stroke-width="2"')
def t_ice():
    n=8; s=800/n; r=rnd(12); V={(i,j):((i+r.uniform(0.12,0.88))*s,(j+r.uniform(0.12,0.88))*s) for i in range(n) for j in range(n)}; Q=lambda i,j: (V[i%n,j%n][0]+800*(i//n),V[i%n,j%n][1]+800*(j//n)); d=""
    for i in range(-1,n+1):
        for j in range(-1,n+1):
            a=Q(i,j); q=rnd((i%n)*31+(j%n)*7)
            for c in((Q(i+1,j),Q(i,j+1)) if q.random()<0.72 else (Q(i+1,j+1),Q(i,j+1)) if q.random()<0.6 else (Q(i+1,j),)): d+=f"M{f(a[0])} {f(a[1])}L{f(c[0])} {f(c[1])}"
    r=rnd(4); return rect(0,0,800,800,"#cfdfe0")+line(d,15,INK)+line(d,9,WD)+line(d,2.6,WDL,0.7)+wrap9([(x,y,50,g(blossom(30),f"rotate({a})")) for x,y,a in((120,150,10),(430,90,40),(660,260,0),(250,420,25),(560,520,50),(90,660,12),(360,710,33),(720,720,5))])
def t_step(): 
    c=100; L="".join(line(f"M{c-q} {c-p}H{c+q}V{c+p}H{c-q}Z",w,INK)+line(f"M{c-q} {c-p}H{c+q}V{c+p}H{c-q}Z",w-5,WD) for q,p,w in((74,74,13),(46,46,12),(18,18,11)))+"".join(line(d,12,INK)+line(d,7,WD) for d in("M100 0V26M100 174V200M0 100H26M174 100H200M100 54V82M100 118V146M54 100H82M118 100H146M0 0V200M0 0H200M200 0V200M0 200H200",)); return tiled(rect(0,0,200,200,"#f0dfae")+L,200,4)
def t_frame():
    d="M40 0V60H0M160 0V60H200M40 200V140H0M160 200V140H200M40 60H160V140H40ZM100 0V60M100 140V200M0 100H40M160 100H200"; return rect(0,0,800,800,"#ead9b4")+tiled(line(d,14,INK),200,5)+tiled(line(d,8,CIND),200,5)+tiled(g(blossom(20,"#e5b0a0"),"translate(100 100)")+sprig(-1,4,0.42,MALD),200,5)   # one cell more than needed, so nothing is cut at the edge
def dots(P,r,c=WH): return "".join(circle(x,y,r,c) for x,y in P)
def t_indigo():
    fl=lambda s=1: "".join(g(path("M0 -14C20 -26 22 -58 0 -74C-22 -58 -20 -26 0 -14Z",WH)+line("M0 -26V-56",5,IND),f"rotate({k*60})") for k in range(6))+circle(0,0,13,WH)+circle(0,0,6,IND)+dots([(96*math.cos(TAU*k/18),96*math.sin(TAU*k/18)) for k in range(18)],5)
    lf=lambda: "".join(g(path("M0 0C26 -12 40 -40 34 -66C10 -58 -4 -30 0 0Z",WH)+line("M8 -12L26 -48",4,IND),f"rotate({a})") for a in(-70,-10,60,130,200))+circle(0,0,8,WH)
    b=rect(0,0,800,800,IND)+wrap9([(200*i,200*j,110,fl() if (i+j)%2==0 else lf()) for i in range(4) for j in range(4)])
    return b+dots([(100+200*i,100+200*j) for i in range(4) for j in range(4)],9)+"".join(dots([(100+200*i+22*math.cos(TAU*k/8),100+200*j+22*math.sin(TAU*k/8)) for k in range(8)],4) for i in range(4) for j in range(4))
def t_lotus():
    s=400; b=rect(0,0,s,s,PORC); C=COB; v="M0 200C60 60 140 60 200 200S340 340 400 200"; v2="M200 0C340 60 340 140 200 200S60 340 200 400"
    def fl(x,y,k=1): return g("".join(g(path("M0 0C-26 -22 -24 -60 0 -84C24 -60 26 -22 0 0Z",mix(C,"#ffffff",0.55 if i%2 else 0.3),C,4),f"rotate({(i-3)*28})") for i in(0,6,1,5,2,4,3))+path("M-18 4Q0 26 18 4Q0 -10 -18 4Z",C,C,3),f"translate({x} {y}) scale({k})")
    lv=lambda x,y,a: g(path("M0 0C14 -22 44 -26 60 -6C42 6 18 10 0 0Z",C)+path("M0 0C10 14 30 18 40 8",stroke=C,w=5),f"translate({x} {y}) rotate({a})"); q=path(v,stroke=C,w=9)+path(v2,stroke=C,w=9)
    q+="".join(lv(*z) for z in((60,104,-60),(120,96,40),(158,128,-30),(260,276,150),(330,300,20),(296,300,80),(262,60,-20),(304,120,70),(128,260,200),(96,330,110),(150,376,60),(40,236,120),(364,164,-60)))
    body=clip("M0 0H800V800H0Z","".join(g(q,f"translate({i*s} {j*s})") for i in(-1,0,1,2) for j in(-1,0,1,2))); fls=[(400*i,400*j+34,96,fl(0,0,0.92)) for i in range(2) for j in range(2)]+[(400*i+200,400*j+234,96,fl(0,0,0.92)) for i in range(2) for j in range(2)]
    return tiled(b,400,2)+body+wrap9(fls)
def t_waves():
    b=rect(0,0,800,800,"#e9dcc0"); C=[AZD,AZ,AZL,WH,MALD,MAL,MALL]
    for j in range(-1,18):
        for i in range(-1,9): x=i*100+(50 if j%2 else 0); y=j*50; b+="".join(circle(x,y+50,50-q*11,(AZD,WH,AZ,WH,AZD)[q],1,f'stroke="{INK}" stroke-width="{2.6 if q==0 else 1}"') for q in range(5))
    pk=lambda: "".join(shp(f"M{-70+q*18} 60C{-50+q*14} {-10-q*8} {-20+q*6} {-60-q*2} 0 {-74+q*16}C{20-q*6} {-60-q*2} {50-q*14} {-10-q*8} {70-q*18} 60Z",(CIND,OCH,GAM,SH)[q],3) for q in range(4)); up=lambda x: g(pk(),f"translate({x} 0)")
    band=lambda: "".join(g(pk(),f"translate({x} {y}) scale({k})") for x,y,k in((-58,16,0.8),(58,16,0.8),(0,0,1)))
    return b+wrap9([(200,140,140,band()),(600,340,140,band()),(200,540,140,band()),(600,740,140,band())])
def t_coins(): 
    s=160; b=rect(0,0,s,s,"#8e2a22"); q="".join(circle(x,y,s*0.7071,"none",1,f'stroke="{INK}" stroke-width="11"')+circle(x,y,s*0.7071,"none",1,f'stroke="{GAM}" stroke-width="6"') for x in(0,s) for y in(0,s)); q+="".join(shp(f"M{x} {y-16}L{x+16} {y}L{x} {y+16}L{x-16} {y}Z",GAM,3.4) for x,y in((0,0),(s,0),(0,s),(s,s),(s/2,s/2))); return tiled(b+clip(f"M0 0H{s}V{s}H0Z",q),s,5)
def t_tiles():
    b=rect(0,0,800,800,TILD); r=rnd(3)
    for j in range(-1,5):
        y=j*200; b+=rect(0,y,800,200,TIL)+"".join(shp(rr(i*100+30,y,40,160,0),mix(TIL,"#ffffff",0.12),3)+line(f"M{i*100+40} {y+4}V{y+150}",3,TILL,0.7)+"".join(line(f"M{i*100+30} {y+k}h40",2) for k in(54,108)) for i in range(8))+"".join(path(f"M{i*100-34} {y+128}Q{i*100} {y+190} {i*100+34} {y+128}L{i*100+20} {y+186}Q{i*100} {y+206} {i*100-20} {y+186}Z",mix(TILL,INK,0.1),INK,3)+circle(i*100,y+164,6,TILD) for i in range(9))
        for i in range(8): x=i*100+50; ch="福祿壽喜"[(i+j)%4]; b+=circle(x,y+160,42,TILL,1,f'stroke="{INK}" stroke-width="4"')+circle(x,y+160,33,"none",1,f'stroke="{TILD}" stroke-width="3"')+text(ch,"ming",40,x,y+175,TILD)
    return b
def t_weave():
    s=100; c1,c2="#dcb968","#c79a4b"; q=lambda x,y,hz,c: (shp(rr(x,y,100,42,3),c,3)+line(f"M{x+6} {y+14}h88M{x+6} {y+28}h88",2,OCHD,0.5)) if hz else (shp(rr(x,y,42,100,3),c,3)+line(f"M{x+14} {y+6}v88M{x+28} {y+6}v88",2,OCHD,0.5)); b=rect(0,0,200,200,OCHD)
    b+=clip("M0 0H200V200H0Z","".join(q(i*50+4,-46+((i%2)*100)+k*200,False,c2) for i in range(4) for k in range(-1,2))+"".join(q(-46+((j%2)*100)+50+k*200,j*50+4,True,c1) for j in range(4) for k in range(-1,2))); return tiled(b,200,4)
PATTERNS=[("cracked-ice-and-plum","冰裂梅花","Cracked-ice lattice with plum blossoms",t_ice),("step-lattice","步步錦","Stepped window lattice",t_step),("lantern-frame-lattice","燈籠框","Lantern-frame lattice with small flowers",t_frame),("printed-indigo","藍印花布","White paste-resist flowers on indigo cotton",t_indigo),("scrolling-lotus","纏枝蓮","Scrolling lotus in cobalt blue on white",t_lotus),("waves-and-cliffs","海水江崖","Waves with rock peaks",t_waves),("linked-coins","連錢紋","Linked coins in gamboge on red",t_coins),("eaves-tiles","瓦當","Roof tiles with round end tiles marked with lucky characters",t_tiles),("bamboo-weave","竹編","Plaited bamboo strips",t_weave)]
# =============== loops (SMIL, no script) ===============
def disc(body,ring): return circle(400,400,392,INK)+circle(400,400,380,ring)+clip(ell(400,400,362,362),body)+circle(400,400,362,"none",1,f'stroke="{INK}" stroke-width="8"')+"".join(g(line("M-14 -8H14V8H-6V0H6",2.4,PAPER),f"translate({f(400+371*math.cos(TAU*i/40))} {f(400+371*math.sin(TAU*i/40))}) rotate({f(i*9+90)}) scale(0.7)") for i in range(40))
def turn(vals,T,cx=0,cy=0): return f'<animateTransform attributeName="transform" type="rotate" values="{";".join(f"{v:.2f} {cx} {cy}" for v in vals)}" dur="{T}s" repeatCount="indefinite"/>'
def l_wheel():
    T=8; n=12; R=210; w="".join(line(f"M0 0L{f(R*math.cos(TAU*i/n))} {f(R*math.sin(TAU*i/n))}",15,INK)+line(f"M0 0L{f(R*math.cos(TAU*i/n))} {f(R*math.sin(TAU*i/n))}",8,WDL) for i in range(n))+"".join(circle(0,0,r,"none",1,f'stroke="{INK}" stroke-width="19"')+circle(0,0,r,"none",1,f'stroke="{WD}" stroke-width="11"') for r in(R,R*0.62))+"".join(g(shp(rr(-15,-34,30,66,6),"#dcb968",5)+line("M-15 -8H15",3),f"rotate({i*360/n}) translate(0 {-R-8}) rotate(24)") for i in range(n))+circle(0,0,30,WDD,1,f'stroke="{INK}" stroke-width="6"')
    b=sky(800,560,[(0,"#a9d0d0",1),(1,"#f1ecd0",1)])+path(hills(800,330,60,3,6),"#8fb59b",INK,3)+path("M-20 420C200 380 500 440 820 400V820H-20Z","#a9bd84",INK,4)+"".join(rice(560+i*34,448+(i%3)*16,1.3,"#5e8a45",i) for i in range(7))+line("M520 250L820 330",22,INK)+line("M520 250L820 330",13,WDL)+line("M530 250L820 327",6,AZL)
    b+="".join(line(f"M{x} 700L370 420",24,INK)+line(f"M{x} 700L370 420",15,WD) for x in(250,490))+f'<g transform="translate(370 420)"><g>{turn([0,360],T)}{w}</g></g>'
    drops="".join(f'<g>{motion([(0,0),(-6,60)],1)}{anim("opacity",["0.9","0"],1)}{path("M0 0q8 14 0 20q-8 -6 0 -20Z",AZL,AZD,2)}</g>'.replace("<g>",f'<g transform="translate({x} {y})"><g>',1)+"</g>" for x,y in((520,270),(500,282)))
    return disc(b+drops+rect(0,610,800,200,"#5b93a3")+f'<g>{motion([(0,0),(-160,0)],4)}{"".join(path(f"M{x} {y}q40 -14 80 0t80 0",stroke=c,w=5,op=0.8) for y,c in((630,WH),(670,"#a9d0d6"),(715,"#3f7486"),(750,WH)) for x in range(-(y%80),1000,160))}</g>',MALD)
def l_lamp():
    T=4; fl=lambda: f'<g transform="translate(486 372)"><g><animateTransform attributeName="transform" type="scale" values="1 1;0.94 1.12;1.04 0.94;0.97 1.08;1.03 0.97;1 1" dur="2s" repeatCount="indefinite"/><g>{turn([0,3,-2,2,-3,0],T)}{path("M0 0C-34 -20 -32 -62 0 -122C32 -62 34 -20 0 0Z","#f08a2e",INK,5)}{path("M0 -4C-17 -16 -14 -38 0 -70C14 -38 17 -16 0 -4Z","#ffe08a")}</g></g></g>'
    b=rect(0,0,800,800,"#1f1c36")+"".join(line(f"M0 {y}H800",3,"#14122a",0.7) for y in range(80,640,80))+f'<g>{anim("opacity",["0.8","1","0.75","0.95","0.85","0.8"],2)}{glow(486,330,480,"#ffa94a",0.95)}{glow(486,330,200,"#ffe2a0",0.8)}</g>'+shp("M-20 620H820V820H-20Z","#6b3d2a",5)+line("M-20 640H820",4,"#a9643f",0.7)
    b+=em(g(shp("M260 360H740C730 440 640 470 540 474H460C360 470 270 440 260 360Z",BRO,9)+shp(ell(500,360,240,34),BROL,8)+shp(ell(500,362,190,20),"#c9a04a",5)+shp("M462 474H538L528 640H472Z",BRO,8)+shp("M380 740C400 670 440 640 472 636H528C560 640 600 670 620 740Z",BROL,9),""),440,494,0.9)
    m="M0 0C-26 -26 -50 -12 -34 8C-22 18 -8 10 0 0C8 10 22 18 34 8C50 -12 26 -26 0 0Z"; P=[(486+150*math.cos(TAU*i/24)+26*math.sin(TAU*i/8),270+62*math.sin(TAU*i/24)+16*math.cos(TAU*i/6)) for i in range(25)]
    return disc(b+fl()+f'<g>{motion(P,T)}<g>{f"""<animateTransform attributeName="transform" type="scale" values="1 1;0.45 1;1 1" dur="0.5s" repeatCount="indefinite"/>"""}{path(m,"#e9d9b4",INK,3)}</g>{path("M0 -8V10",stroke=INK,w=4)}</g>',"#4a3340")
def l_rattle():
    T=2; A=[24*math.sin(TAU*i/32) for i in range(33)]; B=[-62*math.sin(TAU*(i-3)/32) for i in range(33)]
    ball=lambda s: f'<g transform="translate({s*150} 0)"><g>{turn([-s*24+v for v in B],T)}{line("M0 0V120",7,CIN)}{circle(0,128,20,GAM,1,f"stroke={chr(34)}{INK}{chr(34)} stroke-width={chr(34)}5{chr(34)}")}</g></g>'
    dr=line("M0 0V330",26,INK)+line("M0 0V330",16,WDL)+ball(-1)+ball(1)+circle(0,0,150,CIND,1,f'stroke="{INK}" stroke-width="8"')+circle(0,0,124,"#f0dfae",1,f'stroke="{INK}" stroke-width="5"')+"".join(circle(137*math.cos(TAU*i/20),137*math.sin(TAU*i/20),5,GAM) for i in range(20))+text("福","ming",150,0,54,CIN)
    return disc(rect(0,0,800,800,"#cfdcc4")+"".join(g(cloud(0,0,0.6,WH,INK,3),f"translate({x} {y})") for x,y in((190,210),(640,170),(150,600),(660,620)))+f'<g transform="translate(400 330)"><g>{turn(A,T,0,320)}{dr}</g></g>',MALD)
def l_rain():
    w,h=1920,1080; r=rnd(6); b,gy,ax,x0,x1=skyw(w,h,True); T=6; o=""
    b+=col_(x0+4,0,gy+40,40,"#7a3b2f")+col_(x1-4,0,gy+40,40,"#7a3b2f")
    st=lambda n,l,wd,op: "".join(line(f"M{f(x)} {f(y)}l{f(-l*0.12)} {f(l)}M{f(x-129.6)} {f(y+1080)}l{f(-l*0.12)} {f(l)}M{f(x+129.6)} {f(y-1080)}l{f(-l*0.12)} {f(l)}",wd,"#eef5f2",op) for x,y in((r.uniform(x0,x1+150),r.uniform(0,1080)) for _ in range(n)))
    clipd=f"M{x0} 0H{x1}V{h}H{x0}Z"; o+=clip(clipd,f'<g>{motion([(0,0),(-129.6,1080)],1)}{st(70,56,2.6,0.7)}</g><g>{motion([(0,0),(-129.6,1080)],2)}{st(60,34,1.8,0.5)}</g>')
    for i in range(14): x=x0+60+r.uniform(0,760); y=gy+80+r.uniform(0,110); d=-r.uniform(0,2); o+=f'<g transform="translate({x:.0f} {y:.0f})"><g><animateTransform attributeName="transform" type="scale" values="0.1;1.1" dur="2s" begin="{d:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="2s" begin="{d:.2f}s" repeatCount="indefinite"/>{path(ell(0,0,44,10),stroke="#eef5f2",w=3)}</g></g>'
    return b+o+f'<g opacity="0">{anim("opacity",["0","0"],T)}</g>'+rect(0,0,x0-24,h,"#e6d9b8")+speckle(x0-60,h,4,120,["#b9a98a"],(1,3),(0.1,0.3))+fade_(x0-64,0,40,h,"#6b4a38",0.4)+col_(x0-30,0,h,60,"#7a3b2f",False)
LOOPS=[("bamboo-waterwheel","筒車","Loading animation: a bamboo-tube waterwheel lifts water to the fields",l_wheel,(800,800),[NA,IN]),("oil-lamp","油燈","Loading animation: a lamp flame flickers and a moth circles it",l_lamp,(800,800),[WI,TS]),("rattle-drum","撥浪鼓","Loading animation: a peddler's rattle drum swings",l_rattle,(800,800),[CR,TR]),("rain-in-the-skywell","天井雨","Animated background: rain falls into the skywell",l_rain,(1920,1080),[TS,NA])]
# =============== output ===============
TYPES=["hours","rubbings","dwellings","eras","people","elements","scenes","posters","patterns","loops"]
def build(only=()):
    index=json.load(open(OUT+"/kit.json")) if only and os.path.exists(OUT+"/kit.json") else []; index=[r for r in index if r["type"] not in only]
    for t_ in(only or TYPES): shutil.rmtree(f"{OUT}/{t_}",ignore_errors=True)
    def write(sub_,name,zh,w,h,fn,desc,use,values,form="",**kw):
        if only and sub_ not in only: return
        os.makedirs(f"{OUT}/{sub_}",exist_ok=True); reset(); fname=f"{name}{'--'+form if form else ''}.svg"; open(f"{OUT}/{sub_}/{fname}","w",encoding="utf-8").write(once(share(svg(w,h,fn()))))
        index.append(dict(file=f"{sub_}/{fname}",name=name,name_zh=zh,type=sub_,form=form or sub_,width=w,height=h,description=desc,culture_values=list(dict.fromkeys(values+[HE])),suggested_use=use,origin="original artwork generated by tools/china_kit.py",**kw))
    for i,p in enumerate(PLATES): write("hours",f"{i+1:02d}-{p[0]}-{slug(p[4])}",f"{p[1]}時・{p[3]}",1200,1200,lambda: plate(i),f"{p[4]} ({p[5]}), {p[7]}","story card, chapter opener, print, calendar page",PV[p[0]],hour=p[1],time=p[5])
    for i,q in enumerate(HOUSES): write("dwellings",f"{i+1:02d}-{q[0]}",q[1],1200,1200,lambda: house_card(i),f"{q[2]}, {q[4]}, with its parts named","architecture lesson, exhibition label, print",HV[q[0]],region=q[4],materials="".join(q[5]))
    for i,e in enumerate(ERAS): write("eras",f"{i+1:02d}-{e[0]}",e[1],1600,900,lambda: era(i),f"{e[2]} in three periods: "+"; ".join(f"{x[4]} ({x[1]})" for x in e[3]),"slide, timeline, comparison panel",EV[e[0]],periods=[x[1] for x in e[3]])
    for n,z,d,fn in PEOPLE: write("people",n,z,1000,1000,fn,d,"transparent figure for scenes, slides and stickers",[TE,CQ])
    for e in ERAS:
        for pz,pe,fn,nz,ne in e[3]: write("elements",f"{e[0]}-{slug(ne)}",nz,1000,1000,fn,f"{ne} ({pe})","transparent object for scenes, slides and stickers",EV[e[0]],period=pe)
    for n,z,d,fn in THINGS: write("elements",n,z,1000,1000,fn,d,"transparent object for scenes, slides and stickers",[CQ,TR if n in("abacus","steelyard","peddlers-load","brass-lock") else CR])
    for n,z,d,fn in NATURE: write("elements",n,z,1000,1000,fn,d,"transparent piece for scenes, slides and stickers",[NA])
    for n,z,d,fn,v in SCENES: write("scenes",n,z,1920,1080,lambda: fn(1920,1080,True),d,"login or title background: art right, text left",v,"desktop"); write("scenes",n,z,1080,1920,lambda: fn(1080,1920,False),d,"mobile splash: art top, text bottom",v,"mobile")
    for n,z,d,fn,(w,h),v in POSTERS: write("posters",n,z,w,h,fn,d,"poster, classroom chart or cover",v)
    for n,z,d,fn in PATTERNS: write("patterns",n,z,800,800,fn,d,"seamless tile for backgrounds, packaging and print",[CR,CQ])
    for n,z,d,fn,(w,h),v in LOOPS: write("loops",n,z,w,h,fn,d,"loading animation" if w==800 else "animated background",v)
    index.sort(key=lambda r: TYPES.index(r["type"])); json.dump(index,open(OUT+"/kit.json","w"),indent=1,ensure_ascii=False); print(len(index),dict(collections.Counter(r["type"] for r in index)))
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower().replace("–"," ")).strip("-")
if __name__=="__main__" and len(sys.argv)>2 and sys.argv[2]=="test":
    for q in sys.argv[4:]:
        k,i=q[0],int(q[1:]); reset(); w,h,fn=dict(e=lambda: (1600,900,lambda: era(i)),p=lambda: (1000,1000,PEOPLE[i][3]),n=lambda: (1000,1000,NATURE[i][3]),d=lambda: (1920,1080,lambda: SCENES[i][3](1920,1080,True)),v=lambda: (1080,1920,lambda: SCENES[i][3](1080,1920,False)),q=lambda: (*POSTERS[i][4],POSTERS[i][3]),t=lambda: (800,800,PATTERNS[i][3]),l=lambda: (*LOOPS[i][4],LOOPS[i][3]))[k]()
        open(f"{sys.argv[3]}/{k}{i:02d}.svg","w").write(once(share(svg(w,h,fn()))))
elif __name__=="__main__": build(tuple(sys.argv[2:]))
