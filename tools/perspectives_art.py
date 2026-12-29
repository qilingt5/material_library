"""Drawing primitives and transparent elements for the perspectives collection (management, economics, psychology), in the
same coloured-engraving manner as the detective set. Every element is drawn in a 1000 x 1000 box. Deterministic."""
import math, random, re
from detective_art import *
from detective_art import metal, face, hair, ear, eye, brow
MGT,ECO,PSY="#a62f22","#c28a12","#1d5fa8"; STRAND={"management":MGT,"economics":ECO,"psychology":PSY}              # validated on PAPER for colour-blind readers (all pairs)
CLAY="#c9713c"; GREEN="#2f5d50"; MOSS="#6d7f4a"; ROSE="#c98d86"; SKY="#8fb3c4"; DUSK="#27364f"; LINEN="#e4d6b8"; COPPER="#c06a35"; LEMON="#edc53a"
def dot(x,y,r,fill,w=6): return circle(x,y,r,fill,1,f'stroke="{INK}" stroke-width="{w}"')
def seg(x1,y1,x2,y2,w=5,col=INK,op=1): return line(f"M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}",w,col,op)
def pol(cx,cy,r,a): return cx+r*math.sin(math.radians(a)),cy-r*math.cos(math.radians(a))                          # angle in degrees, clockwise from 12 o'clock
def gear(cx,cy,r,n,fill,tooth=0.17,hole=0.3,w=8,spokes=5,rot_=0):
    P=[]
    for i in range(n):
        for da,k in((0.0,1-tooth),(0.18,1),(0.5,1),(0.68,1-tooth)): P.append(pol(cx,cy,r*k,rot_+360*(i+da)/n))
    d="M"+"L".join(f"{f(x)} {f(y)}" for x,y in P)+"Z"; h="".join(ell(*pol(cx,cy,r*0.50,rot_+360*i/spokes),r*0.145,r*0.145) for i in range(spokes)) if spokes else ""
    full=d+ell(cx,cy,r*hole*0.42,r*hole*0.42)+h; return f'<path fill-rule="evenodd" d="{full}" fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round"/>'+line(ell(cx,cy,r*(1-tooth)*0.9,r*(1-tooth)*0.9),w*0.45,INK,0.5)
def arrow(x1,y1,x2,y2,w=12,col=INK,head=34):
    a=math.atan2(y2-y1,x2-x1); bx,by=x2-head*0.8*math.cos(a),y2-head*0.8*math.sin(a); n=(-math.sin(a),math.cos(a))
    return seg(x1,y1,bx,by,w,col)+poly([(x2,y2),(x2-head*math.cos(a)+n[0]*head*0.55,y2-head*math.sin(a)+n[1]*head*0.55),(x2-head*math.cos(a)-n[0]*head*0.55,y2-head*math.sin(a)-n[1]*head*0.55)],col)
def arc_arrow(cx,cy,r,a0,a1,w=26,col=INK,head=70):
    """Clockwise arc from a0 to a1 (degrees, 12 o'clock = 0) ending in an arrow head."""
    ab=a1-math.degrees(head*0.8/r); x0,y0=pol(cx,cy,r,a0); x1,y1=pol(cx,cy,r,ab); tx,ty=pol(cx,cy,r,a1); p,q=pol(cx,cy,r+head*0.55,ab-1),pol(cx,cy,r-head*0.55,ab-1)
    return path(f"M{f(x0)} {f(y0)}A{f(r)} {f(r)} 0 {1 if ab-a0>180 else 0} 1 {f(x1)} {f(y1)}","none",col,w,1,"").replace('stroke-linecap="round"','stroke-linecap="butt"')+poly([p,(tx,ty),q],col)
def coin(x,y,r,c=BRASS,mark="",w=7): return dot(x,y,r,c,w)+line(ell(x,y,r*0.78,r*0.78),w*0.5,INK,0.6)+path(f"M{f(x-r*0.6)} {f(y-r*0.45)}A{f(r*0.75)} {f(r*0.75)} 0 0 1 {f(x+r*0.1)} {f(y-r*0.74)}",stroke="#fff3cf",w=w*0.8,op=0.9)+(text(mark,"fell",r*1.1,x,y+r*0.36,INK) if mark else "")
def maze(n,seed):
    """Perfect maze on an n x n grid. Returns (wall segments in cell units, path from the top-left to the bottom-right cell)."""
    r=random.Random(seed); N={(x,y):set() for x in range(n) for y in range(n)}; st=[(0,0)]; seen={(0,0)}; par={}
    while st:
        x,y=st[-1]; O=[q for q in((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if q in N and q not in seen]
        if not O: st.pop(); continue
        q=r.choice(O); N[(x,y)].add(q); N[q].add((x,y)); par[q]=(x,y); seen.add(q); st.append(q)
    W=[]
    for x in range(n):
        for y in range(n):
            if x<n-1 and (x+1,y) not in N[(x,y)]: W.append((x+1,y,x+1,y+1))
            if y<n-1 and (x,y+1) not in N[(x,y)]: W.append((x,y+1,x+1,y+1))
    W+=[(1,0,n,0),(0,0,0,n),(0,n,n-1,n),(n,0,n,n)]; p=[(n-1,n-1)]
    while p[-1]!=(0,0): p.append(par[p[-1]])
    return W,p[::-1]
def maze_lines(n,seed,x,y,c,w=6,col=INK): return line("".join(f"M{f(x+a*c)} {f(y+b*c)}L{f(x+d*c)} {f(y+e*c)}" for a,b,d,e in maze(n,seed)[0]),w,col)
# ================= small people, flat colour (100 units tall, feet at 0, facing right) =================
def person(top=MGT,bottom=DUSK,skin=SKIN,hair_="#2a211d",hat_=None,hatc=INK,body="trousers",arms=(((-13,-60),(-10,-46)),((13,-60),(12,-46))),lean=0,apron=None,seat=False,style="short",shoes=INK,collar=None):
    dy=15 if seat else 0; Y=lambda v:v+dy; o=""; far,near=arms
    limb_=lambda a,sx: line(f"M{sx} {Y(-73)}L{f2(a[0][0])} {f2(Y(a[0][1]))}L{f2(a[1][0])} {f2(Y(a[1][1]))}",5.2,top)+circle(a[1][0],Y(a[1][1]),2.7,skin)
    o+=limb_(far,-7) if far else ""
    if seat and body!="robe": o+=line(f"M-2 {Y(-46)}L15 {Y(-45)}L15 -3",8 if body=="skirt" else 7,bottom)+line("M14 -2H20",4.4,shoes)+(path(f"M-8 {Y(-54)}H7L22 {Y(-44)}L20 -14H8L6 {Y(-38)}H-9Z",bottom) if body=="skirt" else "")
    elif body=="trousers": o+=line(f"M-4 -46L-5.4 -3M4 -46L6 -3",7.4,bottom)+line("M-6 -1.8H0M5.6 -1.8H12",3.8,shoes)
    elif body=="skirt": o+=line("M-4 -1.8H2M5 -1.8H11",3.6,shoes)+path("M-8 -58H8C10 -40 14 -20 16 -5C6 -2.6 -6 -2.6 -16 -5C-14 -20 -10 -40 -8 -58Z",bottom)
    if body=="robe": o+=path(f"M-9 {Y(-77)}Q0 {Y(-81)} 9 {Y(-77)}C12 {Y(-58)} 14 {Y(-30)} {17 if seat else 15} -1H-15C-14 {Y(-30)} -12 {Y(-58)} -9 {Y(-77)}Z",top)+line(f"M-3 {Y(-74)}C-1 {Y(-50)} -4 {Y(-30)} -5 -3M4 {Y(-60)}C6 {Y(-40)} 6 -20 8 -3",1.2,mix(top,"#000000",0.35),0.8)
    else: o+=path(f"M-9.6 {Y(-76)}Q0 {Y(-81)} 9.6 {Y(-76)}C12 {Y(-68)} 10.6 {Y(-56)} 9 {Y(-43)}H-9C-10.6 {Y(-56)} -12 {Y(-68)} -9.6 {Y(-76)}Z",top)
    if apron: o+=path(f"M-5.6 {Y(-70)}H5.6L8 {Y(-54)}L{11 if not seat else 14} {-14 if not seat else Y(-40)}H{-9}L-8 {Y(-54)}Z",apron)
    if collar: o+=path(f"M-4.4 {Y(-79)}L0.6 {Y(-70)}L5.4 {Y(-79)}Z",collar)
    H=path(f"M-3 {Y(-82)}H3.4V{Y(-75)}Q0 {Y(-73)} -3 {Y(-75)}Z",skin)+path(ell(0.6,Y(-89),6.6,7.8),skin)+path(f"M6.6 {Y(-90)}L9 {Y(-87)}L6.6 {Y(-86)}Z",skin)
    K={"short":f"M-6.6 {Y(-86)}C-8 {Y(-94)} -5 {Y(-98.6)} 1 {Y(-98.4)}C6 {Y(-98.2)} 8 {Y(-95)} 7 {Y(-92)}C3 {Y(-93)} 0 {Y(-93.6)} -1.6 {Y(-91)}L-3 {Y(-85)}Z","bun":f"M-6 {Y(-85)}C-8 {Y(-94)} -5 {Y(-98.8)} 1 {Y(-98.6)}C6 {Y(-98.4)} 8 {Y(-95)} 7 {Y(-92)}C3 {Y(-94)} 0 {Y(-93)} -2 {Y(-88)}ZM-12 {Y(-93)}a4.2 4.2 0 1 1 8.4 0a4.2 4.2 0 1 1 -8.4 0Z","bob":f"M-7 {Y(-80)}C-10 {Y(-92)} -6 {Y(-99.4)} 1 {Y(-99)}C7 {Y(-98.6)} 9 {Y(-94)} 7.4 {Y(-91)}C3 {Y(-94)} 0 {Y(-93)} -1 {Y(-88)}L-1.4 {Y(-80)}Z","long":f"M-8 {Y(-70)}C-11 {Y(-90)} -7 {Y(-99.6)} 1 {Y(-99.2)}C7 {Y(-98.8)} 9 {Y(-94)} 7.4 {Y(-91)}C3 {Y(-94)} 0 {Y(-93)} -1 {Y(-88)}L-1 {Y(-72)}Z","curly":ell(-0.6,Y(-93),9,8.4),"bald":f"M-6 {Y(-86)}L-6.4 {Y(-91)}L-3 {Y(-88)}Z"}[style]
    if style=="curly": H=path(K,hair_)+H+path(f"M-7 {Y(-92)}C-5 {Y(-100)} 6 {Y(-101)} 8 {Y(-93)}C3 {Y(-96)} -2 {Y(-95)} -4 {Y(-88)}Z",hair_)
    else: H+=path(K,hair_)
    if hat_=="cap": H+=path(f"M-8 {Y(-92)}C-8 {Y(-101)} 6 {Y(-102)} 8 {Y(-94)}L13 {Y(-92)}Q8 {Y(-90.6)} 2 {Y(-92)}Z",hatc)
    elif hat_=="bowler": H+=path(f"M-10 {Y(-92.4)}Q0 {Y(-95)} 11 {Y(-92.4)}Q0 {Y(-90)} -10 {Y(-92.4)}ZM-6.6 {Y(-93.4)}C-7 {Y(-103)} 8 {Y(-103)} 7.6 {Y(-93.4)}Z",hatc)
    elif hat_=="top": H+=path(f"M-10 {Y(-93)}Q0 {Y(-96)} 11 {Y(-93)}Q0 {Y(-90.6)} -10 {Y(-93)}ZM-6.4 {Y(-94)}L-7 {Y(-109)}H8L7.4 {Y(-94)}Z",hatc)
    elif hat_=="fedora": H+=path(f"M-12 {Y(-92)}Q0 {Y(-96)} 13 {Y(-91)}Q0 {Y(-90)} -12 {Y(-92)}ZM-6.6 {Y(-93)}C-7 {Y(-102)} -3 {Y(-103)} 0.4 {Y(-101)}C4 {Y(-103)} 8 {Y(-102)} 7.4 {Y(-93)}Z",hatc)
    elif hat_=="tricorne": H+=path(f"M-12 {Y(-95)}C-6 {Y(-93)} 6 {Y(-93)} 13 {Y(-94)}C9 {Y(-97)} 7 {Y(-101)} 1 {Y(-102)}C-5 {Y(-101)} -8 {Y(-98)} -12 {Y(-95)}Z",hatc)
    elif hat_=="mob": H+=path(f"M-9 {Y(-87)}C-13 {Y(-98)} -4 {Y(-104)} 2 {Y(-102)}C9 {Y(-101)} 11 {Y(-96)} 7.6 {Y(-92)}C3 {Y(-95)} -2 {Y(-94)} -4 {Y(-86)}Z",hatc)
    elif hat_=="shawl": H+=path(f"M-13 {Y(-62)}C-13 {Y(-84)} -10 {Y(-100)} 1 {Y(-100)}C7 {Y(-100)} 9 {Y(-95)} 7.6 {Y(-92)}C2 {Y(-95)} -1 {Y(-92)} 0 {Y(-82)}C8 {Y(-78)} 13 {Y(-72)} 13 {Y(-60)}Z",hatc)
    elif hat_=="scarf": H+=path(f"M-10 {Y(-74)}C-11 {Y(-90)} -8 {Y(-100)} 1 {Y(-99.6)}C7 {Y(-99)} 9 {Y(-95)} 7.4 {Y(-92)}C2 {Y(-94.6)} -1 {Y(-91)} 0.6 {Y(-82)}C5 {Y(-80)} 8 {Y(-78)} 8 {Y(-73)}Z",hatc)
    elif hat_=="hard": H+=path(f"M-8.4 {Y(-92)}C-8.4 {Y(-103)} 8.6 {Y(-103)} 8.8 {Y(-92.6)}L13 {Y(-91)}H-8.4ZM-1 {Y(-101)}h3v8h-3z",hatc)
    elif hat_=="wreath": H+=line(f"M-6 {Y(-93)}Q1 {Y(-96)} 7.4 {Y(-93.4)}",2.2,hatc)
    o+=g(H,f"rotate({lean} 0 {Y(-78)})") if lean else H
    return o+(limb_(near,7) if near else "")
# ================= the twelve heads =================
HEAD="M322 1000C330 900 300 856 262 796C206 716 166 618 178 498C194 300 330 168 520 162C700 156 808 268 814 410C815 440 806 462 812 486C822 520 858 568 868 598C874 618 856 632 832 636C826 652 842 666 836 682C828 694 836 706 830 722C824 748 838 772 818 798C798 824 740 820 692 812C660 832 650 882 668 1000Z"
def head(body,bg,fill=PAPER,ring=INK,r=236,cx=490,cy=432):
    return shp(HEAD,fill,11)+hat("M322 1000C330 900 300 856 262 796C206 716 166 618 178 498C184 420 212 350 256 296C214 420 220 560 300 690C360 780 372 880 360 1000Z",55,14,4,INK,0.55)+hat("M668 1000C650 882 660 832 692 812C640 806 580 780 540 740C560 820 560 900 548 1000Z",40,13,3.4,INK,0.4)+line("M742 492C760 478 784 478 796 492M700 470C730 446 772 446 800 462",7,INK,0.85)+line("M826 640C806 644 792 644 780 640",5,INK,0.7)+circle(cx,cy,r+15,ring)+circle(cx,cy,r+4,fill)+clip(ell(cx,cy,r-4,r-4),rect(cx-r,cy-r,2*r,2*r,bg)+body)+line(ell(cx,cy,r-4,r-4),6)
def amphora(x,y,s,c=CLAY,band=INK): return g(shp("M-34 -96H34L28 -74C30 -56 74 -40 74 14C74 60 30 92 14 104H-14C-30 92 -74 60 -74 14C-74 -40 -30 -56 -28 -74Z",c,6)+path("M-73 0C-40 8 40 8 73 0V24C40 34 -40 34 -73 24Z",band)+line("M-30 -84C-70 -84 -70 -44 -50 -34M30 -84C70 -84 70 -44 50 -34",8)+shp("M-24 102H24L32 116H-32Z",c,5)+hat("M30 -56C74 -40 74 14 74 14C74 60 30 92 14 104C40 60 50 0 30 -56Z",60,9,2.6),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def h_steward(): return head(rect(250,520,480,14,INK)+rect(250,330,480,10,INK,0,0.0)+"".join(amphora(x,404,1.0,c) for x,c in((372,CLAY),(608,CLAY)))+amphora(490,404,1.0,"#e3b06a")+"".join(amphora(x,590,0.62,c) for x,c in((330,"#e3b06a"),(410,CLAY),(490,CLAY),(570,"#e3b06a"),(650,CLAY)))+line("M250 260H730",20,INK)+line("M250 260H730",7,"#e3b06a").replace("/>",' stroke-dasharray="14 18"/>'),"#efdcb4")
def balance(x,y,s,tilt=0,left="",right="",c=None):
    """Two-pan balance. tilt in degrees, clockwise (the right pan goes down); left and right are drawn with their base at 0,0."""
    u,d=metal(); a=math.radians(tilt); L=(-300*math.cos(a),-300*math.sin(a)); R=(300*math.cos(a),300*math.sin(a)); u=c or u
    pan=lambda P,b: g(line("M0 0L-108 226M0 0L108 226",5)+b_(b)+shp("M-126 226H126C116 274 60 292 0 292C-60 292 -116 274 -126 226Z",u,8)+hat("M126 226C116 274 60 292 0 292C50 270 70 250 76 226Z",30,11,3),f"translate({f(P[0])} {f(P[1]-250)})"); b_=lambda b: g(b,"translate(0 226)")
    return g(d+shp("M-150 372H150L120 330H-120Z",u,9)+shp("M-13 334V-252H13V334Z",u,8)+pan(L,left)+pan(R,right)+g(shp("M-312 -9C-200 -22 -90 -26 0 -26C90 -26 200 -22 312 -9V9C200 4 90 12 0 14C-90 12 -200 4 -312 9Z",u,8),f"translate(0 -250) rotate({f2(tilt)})")+dot(0,-250,24,u,8)+shp("M-14 -276L0 -330L14 -276Z",u,7),f"translate({f(x)} {f(y)}) scale({f2(s)})")
HEART="M0 0C-70 -52 -84 -96 -62 -126C-42 -150 -10 -142 0 -114C10 -142 42 -150 62 -126C84 -96 70 -52 0 0Z"
def h_trader(): return head(balance(490,470,0.62,0,coin(0,-62,60,BRASS_L),shp(HEART,MGT,8)),"#cfd8c4")
HAND="M-70 120C-74 60 -98 30 -120 -6C-132 -28 -106 -44 -88 -26L-58 8L-66 -100C-68 -126 -36 -130 -32 -104L-24 -26L-20 -128C-20 -154 12 -154 13 -128L16 -26L32 -112C38 -136 66 -130 62 -104L52 -12L76 -72C86 -94 112 -84 104 -60C92 -14 84 40 66 74C60 90 60 104 60 120Z"
def h_hands(): return head(gear(490,432,214,14,"#8d98a0",spokes=0,hole=0)+circle(490,432,146,"#e9dfc8",1,f'stroke="{INK}" stroke-width="7"')+g(shp(HAND,SKIN,9)+line("M-58 8L-52 30M-24 -26L-20 0M16 -26L16 2M52 -12L46 14",4,SKIN_D),"translate(490 444) scale(0.82)"),"#4d5862")
def h_senses(): return head("".join(line(ell(490,600,r,r),9,PSY,round(0.95-r/420,2)) for r in range(60,370,44))+line("M490 196L588 480",9,INK)+line("M490 196L392 480",6,INK,0.3)+dot(588,492,44,BRASS,8)+circle(392,492,44,BRASS,0.35)+line(f"M340 556A330 330 0 0 0 640 556",7)+"".join(seg(*pol(490,196,366,a),*pol(490,196,392 if a%15==0 else 380,a),5) for a in range(155,206,5)),"#e6ead8")
def dial(cx,cy,r,ang=130,lit=None,w=8,num=True,hub=MGT):
    out=dot(cx,cy,r,CREAM,w)+(path(f"M{f(cx)} {f(cy)}L{f(cx)} {f(cy-r*0.9)}A{f(r*0.9)} {f(r*0.9)} 0 {1 if lit>180 else 0} 1 {' '.join(f(v) for v in pol(cx,cy,r*0.9,lit))}Z",hub,op=0.28) if lit else "")
    out+="".join(seg(*pol(cx,cy,r*0.9,i*6),*pol(cx,cy,r*(0.78 if i%5==0 else 0.85),i*6),w*(0.75 if i%5==0 else 0.35)) for i in range(60))+("".join(text(str(i*10),"fell",r*0.19,*[a+b for a,b in zip(pol(cx,cy,r*0.6,i*60),(0,r*0.065))],INK) for i in range(1,7)) if num else "")
    return out+g(path(f"M{f(-r*0.03)} {f(r*0.16)}L{f(-r*0.022)} {f(-r*0.6)}L0 {f(-r*0.82)}L{f(r*0.022)} {f(-r*0.6)}L{f(r*0.03)} {f(r*0.16)}Z",hub,INK,w*0.35),f"translate({f(cx)} {f(cy)}) rotate({ang})")+dot(cx,cy,r*0.07,BRASS,w*0.5)
def h_motion(): return head(dial(490,432,206,132,132,9)+"".join(circle(*pol(490,432,214,a),7,"#ffe9a8") for a in range(140,350,12)),"#d9702e")
def h_post():
    b=lambda x,y,w,h,c: shp(rr(x-w/2,y,w,h,6),c,6); o=line("M490 300V360M350 400V360H630V400M350 470V510M300 540V510H400V540M630 470V510M580 540V510H680V540",7)
    return head(o+b(490,232,130,72,MGT)+b(350,398,116,72,LINEN)+b(630,398,116,72,LINEN)+"".join(b(x,540,78,60,"#cfd8dc") for x in(296,404,576,684))+circle(490,256,13,CREAM)+path("M466 296C468 270 512 270 514 296Z",CREAM),"#7d929b")
def bust_(x,y,s,c,sk=SKIN): return g(path("M-44 46C-42 8 -20 0 0 0C20 0 42 8 44 46Z",c,INK,6)+dot(0,-30,27,sk,6),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def h_member():
    P=[pol(490,440,146,i*60) for i in range(6)]; C=[MGT,"#e3b06a",GREEN,"#d98a5e",PSY,"#8a6a9a"]; S=[SKIN,"#8a5a3c","#ecc5a0","#b98a62","#d9b48c","#6b4226"]
    return head("".join(seg(*P[i],*P[j],5,INK,0.45) for i in range(6) for j in range(i))+"".join(bust_(x,y+8,1.02,C[i],S[i]) for i,(x,y) in enumerate(P)),"#ece0c2")
CLOUD="M-150 30C-190 30 -200 -28 -156 -40C-160 -90 -96 -110 -66 -78C-40 -130 50 -126 60 -70C100 -96 150 -66 138 -26C184 -24 186 30 146 30Z"
def h_moods(): return head(circle(610,300,70,GAS,1,f'stroke="{INK}" stroke-width="7"')+"".join(seg(*pol(610,300,88,a),*pol(610,300,118,a),8,GAS) for a in range(0,360,30))+"".join(seg(x,y,x-14,y+52,6,"#cfe0ea",0.9) for x,y in((340,500),(390,560),(440,510),(560,520),(610,580),(660,520),(400,640),(640,640)))+g(shp(CLOUD,"#59677a",9)+hat(CLOUD,30,14,4,INK,0.35),"translate(470 440) scale(1.12)")+shp("M500 470L420 590H480L440 700L570 550H508L556 470Z",GAS,8),"#31425c")
def h_limited():
    n=9; c=52; x0,y0=490-n*c/2,432-n*c/2; W,p=maze(n,5); d="".join(f"M{f(x0+a*c)} {f(y0+b*c)}L{f(x0+u*c)} {f(y0+v*c)}" for a,b,u,v in W); u,df=rad([(0,"#ffe9a8",1),(0.6,"#ffd978",0.65),(1,"#ffd978",0)]); k=4; q=[(x0+(a+0.5)*c,y0+(b+0.5)*c) for a,b in p]
    return head(line(d,6,"#5a6b86")+df+circle(490,432,150,u)+clip(ell(490,432,118,118),line(d,8,INK))+dot(490,432,17,MGT,6),"#1b2740")
def h_system(): return head("".join(arc_arrow(490,432,160,i*90+8,i*90+84,38,c,78) for i,c in enumerate((MGT,ECO,PSY,GREEN)))+"".join(text(t,"fell",74,*[p+q for p,q in zip(pol(490,432,82,45+i*90),(0,25))],INK) for i,t in enumerate("PDSA"))+dot(490,432,17,CREAM,5),"#ead9b0")
def h_off(): return head(balance(490,470,0.62,15,coin(0,-62,60,BRASS_L),coin(0,-62,60,BRASS_L)),"#b9c9d6")
def h_learner():
    leaf=lambda s,x,y,k: shp(f"M{x} {y}C{x+s*30*k} {y-90*k} {x+s*120*k} {y-100*k} {x+s*150*k} {y-70*k}C{x+s*130*k} {y-10*k} {x+s*60*k} {y+10*k} {x} {y}Z",MOSS,7)+line(f"M{x} {y}C{x+s*50*k} {y-46*k} {x+s*90*k} {y-62*k} {x+s*130*k} {y-66*k}",4)
    return head(glow(490,330,260,"#fff3c4",0.95)+line("M490 590C484 500 496 420 490 320",12,INK)+line("M490 590C484 500 496 420 490 320",5,MOSS)+leaf(1,490,420,1)+leaf(-1,490,470,1)+leaf(1,490,330,0.6)+leaf(-1,490,326,0.6)+shp("M490 620C420 570 330 566 270 590V690H710V590C650 566 560 570 490 620Z",CREAM,8)+line("M490 620V690M310 616C370 604 430 612 470 640M670 616C610 604 550 612 510 640",4),"#f1c766")
HEADS=[("steward","The steward",h_steward),("trader","The trader with a conscience",h_trader),("hands","The pair of hands",h_hands),("senses","The bundle of senses",h_senses),("motion","The motion to improve",h_motion),("post","The post in a chart",h_post),("member","The member of a group",h_member),("moods","The creature of moods",h_moods),("limits","The problem solver with limits",h_limited),("system","The part of a system",h_system),("bias","The predictable mistake",h_off),("learner","The learner",h_learner)]

def inked(b,w=1.1):
    """An ink contour round a flat figure: the same shapes once more underneath, in ink and a little fatter."""
    u=re.sub(r'(fill|stroke)="#[0-9a-fA-F]{6}"',lambda m:f'{m[1]}="{INK}"',b); u=re.sub(r'stroke="none" stroke-width="[\d.]+"',f'stroke="{INK}" stroke-width="{2*w:.2f}"',u)
    u=re.sub(r'fill="none" stroke="#161a22" stroke-width="([\d.]+)"',lambda m:f'fill="none" stroke="{INK}" stroke-width="{float(m[1])+2*w:.2f}"',u); u=re.sub(r'(<circle [^>]*?) */>',lambda m:f'{m[1]} stroke="{INK}" stroke-width="{2*w:.2f}"/>',u); return u+b
def pers(x,y,h,flip=False,ink=1.1,**k): s=h/100; return g(inked(person(**k),ink) if ink else person(**k),f"translate({f(x)} {f(y)}) scale({f2(-s if flip else s)} {f2(s)})")
