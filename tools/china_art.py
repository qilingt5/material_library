"""Drawing library for the pre-modern China collection: people in late Ming working dress, animals, trees, tiled roofs, lattice
windows and objects of daily use. Flat pigment colours under an ink line, after the look of old coloured woodblock prints.
Figures live in a space 100 units high with the feet at y=0; they face right unless flip=True."""
import math, random, re, sys
import sisyphus_kit as SK
SK.FAM.update(ming="Noto+Serif+TC:wght@900",mingr="Noto+Serif+TC:wght@500",kai="LXGW+WenKai+TC:wght@700")
from detective_art import *
from detective_kit import em, sky, fogbank, stars, hills, moon, water
from myths_art import oval, swell, bird, flat, ghost, rays_
from sisyphus_art import ik, sm, hand, limb, add, sub, norm, perp, rot
SH,WH="#f5ecda","#fbf6ea"                                                                                          # shell white, paper white
AZ,AZD,AZL="#2f6088","#1f3f5f","#7fa6bd"; MAL,MALD,MALL="#5e9478","#38695a","#a9c6a4"; CIN,CIND="#c4412d","#8e2a22"; OCH,OCHD="#a8653a","#74432a"
GAM,IND,INDL="#e2ae45","#27405f","#4d6f92"; BRK,BRKD,BRKL="#8c9490","#6a7371","#b3b8b0"; TIL,TILD,TILL="#4b5a61","#2f3a41","#76868b"
WD,WDL,WDD="#8a5a38","#b98354","#573624"; HEMP,STRAW,EAR,EARD="#d2bf95","#d9b968","#cf9f68","#a87545"; SKN,SKND,HAIR="#ecc59f","#d3a07a","#231d1e"
def o_(d,fill,w=1.0,op=1,extra=""): return path(d,fill,INK,w,op,extra)
def pt(P): return "M"+"L".join(f"{f2(x)} {f2(y)}" for x,y in P)+"Z"
def bez(P,fill,w=1.0): return o_(sm(P),fill,w)
# ================= people =================
UP_=[(-0.05,4.6,4.4),(0.5,4.2,4.2),(1,3.9,3.6)]; FO_=[(0.2,3.6,3.6),(0.65,3.3,3.4),(0.9,3.5,3.6)]
TH_=[(-0.02,5.4,6.4),(0.3,6.2,6.6),(0.7,5.6,5.8),(1,5.0,4.6)]; SH_=[(0.1,5.0,5.2),(0.4,4.6,5.4),(0.72,3.9,4.5),(0.94,3.2,3.4)]
def shoe(x,y,c,a=0,bare=False): return g(o_("M-3.4 -4.6H2.4C4.4 -3.6 8.6 -2.8 9.6 -1C10 0.6 9 1 8 1H-3.6C-4.6 -0.6 -4.4 -3 -3.4 -4.6Z",SKN if bare else c,0.9)+("" if bare else path("M-3.8 0.6H9",stroke=SH,w=1.0)),f"translate({f2(x)} {f2(y-1)}) rotate({a})")
def head_(kind="topknot",hc=None,beard=None,age=0,blush=False,smile=0.7,eyes="open",female=False,hair=None):
    """Three-quarter head, centre at 0,0, about 16 units high."""
    hr=hair or ("#a9a49a" if age>1 else HAIR); b=""
    if kind=="scarf": b+=o_("M-8.4 7C-10 0 -9 -8 -3 -10.4C3 -11.8 7.8 -8.4 7.6 -3L3 -4Z",hc or CIN,0.9)
    if kind=="bun": b+=o_(ell(-7.2,-4.6,4.4,5.2),hr,0.8)+o_(ell(-1.4,-11.2,4.4,3.4),hr,0.8)
    face="M-5.4 -3C-5.6 2.6 -3.8 7 1 8.1C4 8.7 6.2 6 6.7 2.4C7.2 -0.4 7 -3 6.2 -5C4 -8.6 -3.6 -8.8 -5.4 -3Z"
    b+=o_(face,SKN,0.9)
    if blush: b+=oval(0.4,3.2,1.7,1.2,CIN,0.32)+oval(5.4,3,1.1,1.1,CIN,0.32)
    if eyes: b+=path("M0 -0.5Q1.5 -1.7 3 -0.7M4.8 -0.9Q5.6 -1.7 6.4 -1",stroke=INK,w=0.85)+("" if eyes=="shut" else circle(1.8,-0.5,0.78,INK)+circle(5.7,-0.7,0.66,INK))+(path("M-0.4 -2.6Q1.4 -3.7 3.2 -2.9M4.7 -3.1Q5.6 -3.7 6.4 -3.2",stroke=hr if age<2 else "#8d877c",w=0.5 if female else 0.8)) 
    b+=path("M4 0C4.9 1.2 5 2.2 3.8 2.4",stroke=SKND if not female else "#b87f5c",w=0.7)+path(f"M2.4 4.9Q3.6 {f2(4.9+smile)} 4.8 4.7",stroke="#a8392c",w=0.95 if not female else 1.2)
    if beard:
        bc="#e9e3d3" if age>1 else hr; b+=(path("M1.6 4Q2.6 3.5 3.4 3.9Q4.6 3.5 5.6 3.9",stroke=bc,w=0.7)+o_("M1.8 6.6C1.4 9.4 2.4 13.4 4 15.4C5.2 13 5.8 9.4 5 6.4C4 7.2 2.8 7.2 1.8 6.6Z",bc,0.45)) if beard!="stubble" else path("M1.6 4Q3.4 3.4 5.6 3.9",stroke=bc,w=0.8)
    cap="M6.5 -4.2C3.6 -6.2 0 -5.8 -2 -3.4C-2.9 -2 -3.1 0 -3.6 2C-5.8 2.4 -7.2 -0.4 -7.1 -3.6C-6.8 -8.4 -2.8 -10 0.6 -9.8C4.6 -9.4 7 -7.4 6.5 -4.2Z"
    knot=lambda c: o_(ell(-1.2,-11.4,2.5,2.4),hr,0.8)+path("M-3 -9.7H0.8",stroke=c,w=1.3)
    if kind in("topknot","cloth","hat","fang"): b+=o_(cap,hr,0.7)
    if kind=="topknot": b+=knot(hc or CIN)+path("M-5.4 -12.2L3 -10.8",stroke=GAM,w=0.7)
    if kind=="cloth": b+=o_("M-7 -1.4C-9 -0.6 -10.6 1.4 -11.4 4C-9.6 3.6 -8 2.6 -6.8 1Z",hc or AZ,0.7)+o_("M6.8 -4.6C3 -5.8 -3 -5.2 -7.2 -1.4C-8 -6 -6 -10.8 0 -11C5.4 -10.8 7.4 -8 6.8 -4.6Z",hc or AZ,0.8)+path("M6 -6.6C2 -7.8 -3 -7.2 -7 -4",stroke=INK,w=0.4,op=0.7)+o_(ell(-1.4,-11.8,2.4,1.9),hc or AZ,0.7)
    if kind=="fang": b+=o_("M-7 -4.2L-7.8 -14.4L-1 -16L6.6 -14L6.9 -4.8C3 -6.2 -3.4 -6 -7 -4.2Z",hc or "#2b2a30",0.8)+path("M-1 -16L-0.8 -5.8M-7.4 -8.4Q0 -10.6 6.8 -8.8",stroke=TILL,w=0.4)
    if kind=="futou": b+=o_("M-7 -4C-7.6 -9 -6 -11 -3 -11L-2.6 -15C1 -16.6 4.6 -15 4.8 -11.4C6.6 -10 7.2 -7.4 6.8 -4.6C3 -6 -3 -5.8 -7 -4Z",hc or INK,0.8)+o_("M-7 -7.6L-19 -9.4C-20 -8 -20 -6.8 -19 -6.2L-7 -5.8Z",hc or INK,0.7)
    if kind=="hat": b+=o_("M-15.6 -3.4L-1.4 -14.4Q0 -15.2 1.4 -14.4L16.4 -3.4C10 -1 -9 -1 -15.6 -3.4Z",hc or STRAW,0.9)+path("M-10 -3.2L-0.6 -14M-4 -2.4L-0.2 -14M3 -2.4L0.4 -14M10 -3L0.8 -14M-9.6 -7Q0 -5 10.4 -7M-5 -10.6Q0 -9.4 5.4 -10.6",stroke=OCHD,w=0.4,op=0.8)
    if kind=="scarf": b+=o_("M7.2 -3.8C3.6 -6 -0.6 -5.2 -2.4 -2.4C-3.4 0 -3 3.6 -3.6 7.6C-6.6 7.6 -8 5.6 -8.4 3C-9 -4 -7 -9 -2.6 -10.4C3 -11.6 7.8 -8.8 7.2 -3.8Z",hc or CIN,0.8)+path("M6 -7.4C1 -9 -4 -7.4 -6.6 -2",stroke=INK,w=0.4,op=0.6)
    if kind=="bun": b+=o_(cap,hr,0.7)+path("M-4.8 -13.4L5.4 -11.2",stroke=GAM,w=0.9)+circle(5.6,-11.2,1.3,hc or CIN,1,f'stroke="{INK}" stroke-width="0.5"')+circle(-6.6,-8.8,1.5,hc or CIN,1,f'stroke="{INK}" stroke-width="0.5"')
    if kind=="tufts": b+=o_("M-6 -5C-5 -9.6 4.6 -10 6.3 -5C3 -7 -2.6 -7.4 -6 -5Z","#c9b39a",0.5)+"".join(o_(ell(x,y,2.6,2.4),hr,0.7)+path(f"M{x-1.6} {y+2}h3.2",stroke=hc or CIN,w=1.3) for x,y in((-5.4,-8.4),(3.6,-10)))
    if kind=="bald": b+=o_("M-6 -4C-5 -10 5 -10.4 6.4 -4.6C3 -7.6 -3 -7.4 -6 -4Z","#d7b795",0.4)
    return b+(o_("M-4.4 -0.4C-6 -1.2 -6.8 0.8 -5.8 2.2C-5 3.2 -4.2 2.6 -4 1.6Z",SKN,0.6) if kind not in("scarf",) else "")
def folk(top=AZ,bottom=HEMP,trim=SH,garb="short",head="topknot",hip=(0,-50),lean=0,h1=(12,-52),h2=(8,-50),p1=(3,0),p2=(-6,0),wide=False,sash=None,beard=None,age=0,flip=False,tilt=0,hs=1.0,hc=None,bare=False,apron=None,shoes="#3a3338",back="",mid="",front="",seat=False,grip="fist",roll=False,elbow=1,blush=False,cape=False,smile=0.7,patch=False,fem=None,eyes="open",hair=None):
    fem=garb=="dress" if fem is None else fem; a=math.radians(lean); up=(math.sin(a),-math.cos(a)); fr=(math.cos(a),math.sin(a)); P=lambda t,x: add(add(hip,up,31*t),fr,x); n=0.88 if fem else 1; dk=lambda c,k=0.2: mix(c,"#1a1518",k); b=back
    K1,A1=ik(hip,(p1[0],p1[1]-4),24,23.5,-1); K2,A2=ik(hip,(p2[0],p2[1]-4),24,23.5,-1); long_=garb in("robe","dress","monk")
    def leg(K,A,ft,c):
        L=limb(hip,K,A,TH_,SH_,1); s=o_(sm(L),c,0.95)
        if roll: s=o_(sm(limb(hip,K,A,TH_,[(0.1,3.4,4.0),(0.4,3.0,4.0),(0.8,2.2,2.6),(1.0,2.2,2.4)],1)),SKN,0.9)+o_(sm(limb(hip,K,add(K,sub(A,K),0.3),TH_,[(0.2,5.2,5.4),(0.8,5.4,5.6),(1.0,5.2,5.4)],1)),c,0.95)
        return s+shoe(ft[0],ft[1],shoes,0,bare)
    def arm(h,far=False,sh=None):
        S=sh or P(0.86,-1.5 if far else 0.5); J,W=ik(S,h,16.5,16,elbow); c=dk(top,0.16) if far else top; d=norm(sub(W,J)); s=""
        if wide:
            dr=13 if garb!="dress" else 10; q=perp(d); q=q if q[1]>0 else (-q[0],-q[1]); L=[add(S,q,-4.4),add(J,q,-4.2),add(W,q,-3.4),add(add(W,q,4),d,0.6),add(add(W,q,dr),d,-2.5),add(add(J,q,dr*0.55),d,-1),add(S,q,6.6)]; s=o_(sm(L,True,0.8),c,0.95); cf=[add(W,q,-3.4),add(add(W,q,dr*0.96),d,-2.2),add(add(W,q,dr*0.9),d,-5),add(add(W,q,-3.8),d,-3)]; s+=o_(pt(cf),trim,0.6)
        else: s=o_(sm(limb(S,J,W,UP_,FO_,1)),c,0.95)
        hp=o_(sm(hand(add(W,d,-0.6),d,grip)),dk(SKN,0.08) if far else SKN,0.75); return (hp+s) if not wide else (hp+s)
    if garb!="kidskirt" and not long_: b+=leg(K2,A2,p2,dk(bottom,0.18))
    b+=arm(h2,True)
    if not long_: b+=leg(K1,A1,p1,bottom)
    lowc=bottom if garb=="dress" else top; lo=min(p1[0],p2[0])-6; hi=max(p1[0],p2[0])+8
    if long_:
        b+=shoe(p2[0],p2[1],dk(shoes))+shoe(p1[0],p1[1],shoes)
        if seat: L=[P(0.5,-6.6*n),add(hip,(-9.4,-3)),add(hip,(-9.6,7)),add(K1,(-7,10)),(p1[0]-7,-5),(p1[0]-6,-1.6),(p1[0]+7,-2.4),add(K1,(5.6,6)),add(K1,(4.4,-3)),add(K1,(-2,-6.6)),P(0.1,8),P(0.5,6.4*n)]
        else: L=[P(0.5,-6.6*n),P(0.12,-7.4*n),((hip[0]-9.6+lo)/2-1.5,hip[1]*0.55),(lo-1.5,-6),(lo-1,-2.6),((lo+hi)/2,-1.4),(hi+1,-3),(hi+0.5,-7),((hip[0]+9+hi)/2,hip[1]*0.55),P(0.12,7*n),P(0.5,6.4*n)]
        b+=o_(sm(L,True,0.8),lowc,0.95)
        if garb=="dress": b+="".join(path(f"M{f2(lerp(hip[0]-5,hip[0]+5,t))} {f2(hip[1]+4)}Q{f2(lerp(hip[0]-7,hip[0]+8,t)+(6 if seat else 0))} {f2(hip[1]*0.6)} {f2(lerp(lo+2,hi-3,t))} -4",stroke=dk(lowc,0.32),w=0.55) for t in((0.12,0.36,0.6,0.84) if not seat else ()))
        elif not seat: b+=path(f"M{f2(hip[0]-2)} {f2(hip[1]+6)}Q{f2(hip[0]-5)} {f2(hip[1]*0.5)} {f2(lerp(lo,hi,0.3))} -4M{f2(hip[0]+4)} {f2(hip[1]+8)}Q{f2(hip[0]+4)} {f2(hip[1]*0.5)} {f2(lerp(lo,hi,0.66))} -4",stroke=dk(lowc,0.34),w=0.6)
        if seat: b+=path(f"M{f2(K1[0]-3)} {f2(K1[1]+2)}Q{f2(K1[0]-4)} {f2(K1[1]*0.5)} {f2(p1[0]-1)} -4M{f2(hip[0]+2)} {f2(hip[1]+1)}Q{f2(lerp(hip[0],K1[0],0.6))} {f2(hip[1]+3)} {f2(K1[0]-1)} {f2(K1[1]-1)}",stroke=dk(lowc,0.34),w=0.6)
    hem=-0.3 if garb!="dress" else -0.42; J_=[P(1.02,-3.0*n),P(0.94,-7.0*n),P(0.76,-8.0*n),P(0.42,-6.4*n),P(0.12,-7.4*n)]+([] if garb in("robe","monk") else [P(hem,-9.8*n),P(hem-0.03,0),P(hem,9.8*n)])+[P(0.12,7.0*n),P(0.42,6.2*n),P(0.72,7.4*n),P(0.92,6.6*n),P(1.02,3.2*n)]
    if seat and garb in("short","dress"): J_=[P(1.02,-3.0*n),P(0.94,-7.0*n),P(0.76,-8.0*n),P(0.42,-6.4*n),P(0.0,-9*n),P(-0.2,-8.6),P(-0.1,4),P(0.02,9.4),P(0.42,6.2*n),P(0.72,7.4*n),P(0.92,6.6*n),P(1.02,3.2*n)]
    b+=o_(pt([P(0.98,-2.6),P(1.2,-2.2),P(1.2,2.6),P(0.98,3)]),SKND,0.7)+o_(sm(J_,True,0.8),top,1.0)+(path(sm([P(0.26,-6.2*n),P(0.26,6*n),P(0.02,6.6*n),P(0.02,-7*n)],True,0.4),top) if garb in("robe","monk") else "")
    if patch: b+=o_(pt([P(0.5,-5),P(0.62,-4.6),P(0.6,-1),P(0.47,-1.4)]),dk(top,0.2),0.5,1,'stroke-dasharray="1.4 1"')
    m=-1 if flip else 1; bd=lambda p,q,w: o_(pt([add(p,norm(perp(sub(q,p))),w),add(q,norm(perp(sub(q,p))),w),add(q,norm(perp(sub(q,p))),-w),add(p,norm(perp(sub(q,p))),-w)]),trim,0.6)
    b+=bd(P(1.05,-3.0*m),P(0.72,1.2*m),1.25)+bd(P(1.05,3.2*m),P(0.36,-5.6*m*n),1.35)                              # left lapel over right, whichever way the figure faces
    if garb=="monk": b+=o_(sm([P(1.0,-4.4),P(0.8,-8.6),P(0.3,-8),P(-0.1,-8.4),P(-0.2,4),P(0.1,8.4),P(0.42,3),P(0.8,-0.6)]),hc or OCH,0.8)+path("M"+"L".join(f"{f2(x)} {f2(y)}" for x,y in(P(0.86,-6),P(0.1,3))),stroke=dk(OCH,0.4),w=0.5)
    if sash: b+=o_(pt([P(0.36,-6.6*n),P(0.36,6.3*n),P(0.24,6.7*n),P(0.24,-7*n)]),sash,0.7)+(o_(pt([P(0.28,2*m),P(-0.12,3.4*m),P(-0.12,0.6*m),P(0.28,0.4*m)]),sash,0.6) if garb!="monk" else "")
    if apron: b+=o_(sm([P(0.34,-4),P(0.34,6),P(-0.1,8.6),P(-0.62,8.8 if not seat else 6),P(-0.62,-3),P(0,-4)],True,0.6),apron,0.8)+path("M"+"L".join(f"{f2(x)} {f2(y)}" for x,y in(P(0.34,-6),P(0.34,6))),stroke=apron,w=1.6)
    if cape: b+="".join(o_(sm([P(1.0-i*0.02,-3),P(0.9-i*0.3,-9-i*1.6),P(0.62-i*0.3,-10.6-i*1.8),P(0.6-i*0.3,9+i*1.6),P(0.9-i*0.3,7.4+i*1.4),P(1.0-i*0.02,3)],True,0.7),STRAW if i%2 else "#c7a659",0.8)+"".join(path("M"+"L".join(f"{f2(x)} {f2(y)}" for x,y in(P(0.88-i*0.3,q),P(0.62-i*0.3,q*1.25))),stroke=OCHD,w=0.4) for q in range(-8,9,3)) for i in(2,1,0))
    c=add(P(1.0,0.6),up,8.4*hs); b+=mid+g(head_(head,hc,beard,age,blush,smile,eyes,fem,hair),f"translate({f2(c[0])} {f2(c[1])}) rotate({f2(lean*0.55+tilt)}) scale({f2(hs)})")
    return b+arm(h1)+front
def put_(x,y,h,flip=False,**k): s=h/100; return g(folk(flip=flip,**k),f"translate({f(x)} {f(y)}) scale({f2(-s if flip else s)} {f2(s)})")
def kid(x,y,h,flip=False,**k): d=dict(hs=1.42,head="tufts",blush=True,garb="short",fem=False); d.update(k); return put_(x,y,h*1.1,flip,**d)
def pole(l="",r="",y=-83,L=38,sag=3): return path(f"M{-L} {y+sag}Q0 {y-2} {L} {y+sag}",stroke=INK,w=3.4)+path(f"M{-L} {y+sag}Q0 {y-2} {L} {y+sag}",stroke=STRAW,w=2.0)+g(l,f"translate({-L+1} {y+sag})")+g(r,f"translate({L-1} {y+sag})")
def basket(w=20,h=15,rope=26,fill="",c=STRAW): return path(f"M0 0L{-w*0.46:.1f} {rope}M0 0L{w*0.46:.1f} {rope}",stroke=OCHD,w=0.8)+g(fill,f"translate(0 {rope})")+o_(f"M{-w/2} {rope}H{w/2}L{w*0.4:.1f} {rope+h}H{-w*0.4:.1f}Z",c,0.9)+path("".join(f"M{-w*0.48+i*0.4:.1f} {rope+h*q:.1f}H{w*0.48-i*0.4:.1f}" for i,q in enumerate((0.3,0.6)))+"".join(f"M{w*t:.1f} {rope}L{w*t*0.8:.1f} {rope+h}" for t in(-0.3,-0.1,0.1,0.3)),stroke=OCHD,w=0.5)
# ================= animals (100 units = about the height of a person) =================
def buffalo(c="#5f6468",calf=False,down=False):
    d=mix(c,"#15161a",0.3); h=f"rotate({24 if down else 0} 34 -46)"; b="".join(o_(f"M{x} -30L{x-1} -3H{x+7}L{x+8} -30Z",d,1) for x in(-30,22))
    b+=o_("M-40 -44C-48 -34 -46 -20 -50 -10C-47 -8 -45 -10 -43 -14C-42 -24 -38 -30 -36 -36Z",d,0.9)+o_("M-42 -46C-40 -60 -16 -62 0 -60C14 -64 28 -62 34 -54C38 -44 36 -34 30 -28C10 -20 -20 -20 -34 -28C-42 -32 -44 -40 -42 -46Z",c,1.1)+path("M-18 -58C-24 -46 -22 -36 -16 -28M20 -60C14 -48 16 -36 22 -30M-6 -58q-2 6 0 10",stroke=d,w=0.9)
    b+=g(o_("M28 -56C36 -62 46 -60 50 -54C58 -48 64 -40 64 -35C62 -30 54 -30 50 -33C42 -36 32 -40 28 -46Z",c,1.1)+("" if calf else o_("M40 -58C34 -72 20 -76 10 -72C20 -70 30 -64 34 -56ZM46 -58C52 -72 44 -80 36 -82C44 -74 44 -66 42 -58Z","#d6cbb0",0.9)+path("M24 -73l3 3M19 -74l2 3",stroke=INK,w=0.5))+o_("M34 -54C28 -56 24 -52 22 -48C28 -46 34 -48 37 -51Z",d,0.8)+circle(49,-49,1.5,INK)+path("M58 -34q2 -1 4 0M52 -33q-4 -2 -6 -5",stroke=INK,w=0.8)+oval(61,-38,1.3,1,INK),h)
    return b+"".join(o_(f"M{x} -30C{x-1} -20 {x+1} -10 {x} -3L{x-1} 0H{x+8}L{x+8} -4C{x+9} -14 {x+11} -22 {x+12} -32Z",c,1)+path(f"M{x} -2.6H{x+8}",stroke=INK,w=1.2) for x in(-38,14))
def rooster(c=OCH,t=MALD): return o_("M-16 -22C-30 -26 -34 -40 -26 -52C-22 -44 -18 -40 -10 -38C-18 -46 -16 -54 -10 -58C-8 -46 -4 -38 2 -34Z",t,0.9)+o_("M-14 -20C-10 -34 4 -34 10 -44C12 -52 22 -52 23 -45C22 -34 18 -20 8 -14C-2 -10 -12 -12 -14 -20Z",c,0.9)+o_("M-8 -24C-4 -32 6 -30 10 -24C4 -18 -4 -18 -8 -24Z",mix(c,"#15161a",0.25),0.7)+o_("M12 -48C10 -56 14 -58 16 -54C17 -60 21 -59 21 -54C24 -57 26 -53 23 -48ZM22 -42C26 -42 26 -36 23 -35C21 -37 21 -40 22 -42Z",CIN,0.7)+o_("M23 -47L31 -45L23 -42Z",GAM,0.7)+circle(19,-46,1.2,INK)+path("M0 -12L-1 -1M5 -13L6 -1M-5 0H3M2 0H11",stroke=OCHD,w=1.6)
def hen(c="#d9b27a"): return o_("M-20 -22C-26 -30 -20 -34 -14 -28C-6 -24 2 -26 6 -34C8 -40 16 -39 16 -33C16 -22 10 -10 -2 -9C-12 -9 -18 -14 -20 -22Z",c,0.9)+o_("M8 -38C7 -42 10 -43 11 -40C12 -43 15 -42 14 -38ZM16 -31q3 2 0 5Z",CIN,0.6)+o_("M16 -34L22 -32L16 -30Z",GAM,0.6)+circle(12.5,-33.5,1,INK)+path("M-12 -20Q-4 -14 4 -20M-2 -9V-1M3 -10L4 -1M-5 0H2M1 0H8",stroke=OCHD,w=1.2)
def duck(c="#eae1cb",hd=MALD): return o_("M-22 -10C-30 -14 -28 -20 -22 -18C-10 -20 0 -22 6 -20C6 -28 8 -34 15 -34C22 -33 22 -26 18 -22C18 -10 10 -2 -6 -2C-14 -2 -20 -6 -22 -10Z",c,0.9)+o_("M7 -24C6 -31 9 -35 15 -34.6C21 -34 22 -27 18 -23Z",hd,0.8)+o_("M20 -30L29 -27L20 -25.6Z",GAM,0.7)+circle(16,-30,1,WH)+path("M-14 -14Q-4 -6 8 -12",stroke=INK,w=0.8)
def pig(c="#4a4447"): return "".join(o_(f"M{x} -12V-1H{x+5}V-12Z",c,0.9) for x in(-20,-10,8,16))+o_("M-26 -20C-26 -34 -6 -38 8 -34C16 -38 28 -32 32 -24L38 -22C39 -18 38 -15 35 -14C26 -10 20 -8 10 -8H-16C-24 -8 -26 -14 -26 -20Z",c,1)+o_("M14 -34C10 -40 6 -36 6 -30Z",c,0.8)+path("M-26 -22q-6 0 -5 5q4 1 4 -3",stroke=INK,w=1.3)+circle(25,-24,1.2,WH)+circle(35.6,-18,0.8,SKND)
def dog(c="#b98a55"): return "".join(o_(f"M{x} -20L{x-1} -1H{x+5}L{x+5} -20Z",c,0.9) for x in(-18,-11,8,14))+o_("M-20 -26C-28 -32 -30 -42 -22 -46C-24 -38 -18 -34 -12 -32C-2 -34 6 -34 12 -40C12 -46 16 -50 20 -48L22 -44C28 -43 33 -40 34 -37C32 -33 26 -33 23 -33C22 -26 20 -20 14 -17C2 -14 -12 -15 -18 -17Z",c,1)+o_("M14 -46C12 -54 18 -54 20 -47Z",mix(c,INK,0.3),0.7)+circle(24,-41,1.1,INK)+circle(34,-37.4,1.3,INK)
def fish_(c=CIN): return o_("M-24 0C-14 -12 6 -12 18 0C6 12 -14 12 -24 0Z",c,1)+o_("M-22 0L-38 -11C-34 -4 -34 4 -38 11Z",c,1)+path("M8 -7Q4 0 8 7M-14 -4q4 4 0 8M-6 -6q4 6 0 12M1 -7q4 7 0 14",stroke=INK,w=0.7)+circle(12,-2,1.6,WH)+circle(12.3,-2,0.8,INK)
# ================= trees and plants =================
def limbs(x,y,a,L,w,r,depth,out,tips,spread=34,k=0.72):
    x2,y2=x+L*math.sin(math.radians(a)),y-L*math.cos(math.radians(a)); mx,my=(x+x2)/2+r.uniform(-L*0.09,L*0.09),(y+y2)/2; out.append((f"M{f(x)} {f(y)}Q{f(mx)} {f(my)} {f(x2)} {f(y2)}",w))
    if depth==0: tips.append((x2,y2)); return
    for s in((-1,1) if r.random()<0.75 else (-1,0.1,1)): limbs(x2,y2,a+s*r.uniform(spread*0.5,spread*1.15),L*r.uniform(k-0.1,k+0.08),w*0.62,r,depth-1,out,tips,spread,k)
def bare(x,y,h,seed=1,c="#4a3b34",depth=5,w=None,lean=0,blossom=None,spread=34,snow=False):
    r=random.Random(seed); O=[];T=[]; limbs(x,y,lean,h*0.3,w or h*0.055,r,depth,O,T,spread); b="".join(path(d,stroke=INK,w=q+4) for d,q in O)+"".join(path(d,stroke=c,w=max(1.6,q-1)) for d,q in O)
    if snow: b+="".join(path(d,stroke=WH,w=max(1.2,q*0.35),extra='transform="translate(-1 -2.4)"') for d,q in O if q>2.4)
    if blossom: b+="".join(circle(p+r.uniform(-14,14),q+r.uniform(-12,12),r.uniform(3.4,6),blossom,1,f'stroke="{INK}" stroke-width="1.1"') for p,q in T for _ in range(2))
    return b
def blob(x,y,rx,ry,c,seed,ln=3,n=13): r=random.Random(seed); P=[(x+rx*r.uniform(0.82,1.12)*math.cos(TAU*i/n),y+ry*r.uniform(0.8,1.14)*math.sin(TAU*i/n)) for i in range(n)]; return path("M"+f"{f(P[0][0])} {f(P[0][1])}"+"".join(f"A{f(math.dist(P[i],P[(i+1)%n])*0.56)} {f(math.dist(P[i],P[(i+1)%n])*0.56)} 0 0 1 {f(P[(i+1)%n][0])} {f(P[(i+1)%n][1])}" for i in range(n))+"Z",c,INK,ln)
def leafy(x,y,h,seed=1,c=MAL,trunk="#6a4e3a",n=7,w=1.0,ln=3,dots=True):
    r=random.Random(seed); O=[];T=[]; limbs(x,y,r.uniform(-6,6),h*0.36,h*0.06,r,2,O,T,30); b="".join(path(d,stroke=INK,w=q+5) for d,q in O)+"".join(path(d,stroke=trunk,w=q) for d,q in O)
    L=sorted([(x+r.uniform(-0.34,0.34)*h*w,y-h*r.uniform(0.52,0.96),h*r.uniform(0.15,0.22)*w,h*r.uniform(0.1,0.15)) for _ in range(n)],key=lambda q:q[1])
    for i,(p,q,a,e) in enumerate(L): b+=blob(p,q,a,e,mix(c,"#14302c",0.28-0.28*i/n),seed*9+i,ln)+("".join(path(f"M{f(p+r.uniform(-0.7,0.7)*a)} {f(q+r.uniform(-0.5,0.6)*e)}q{f(h*0.012)} {f(-h*0.014)} {f(h*0.024)} 0",stroke=INK,w=ln*0.6,op=0.7) for _ in range(9)) if dots else "")
    return b
def willow(x,y,h,seed=1,c="#8fae5d",trunk="#6a5540",lean=8,n=46,w=2.6):
    r=random.Random(seed); O=[];T=[]; limbs(x,y,lean,h*0.4,h*0.07,r,3,O,T,42,0.66); b="".join(path(d,stroke=INK,w=q+5) for d,q in O)+"".join(path(d,stroke=trunk,w=q) for d,q in O)
    for i in range(n): p,q=r.choice(T); p+=r.uniform(-0.07,0.07)*h; L=h*r.uniform(0.28,0.62); s=r.uniform(-0.03,0.07)*h; d=f"M{f(p)} {f(q)}C{f(p+s)} {f(q-h*0.05)} {f(p+s*1.6)} {f(q+L*0.4)} {f(p+s*1.3)} {f(q+L)}"; b+=path(d,stroke=mix(c,"#1f3a2a",r.uniform(0,0.45)),w=w)+"".join(path(f"M{f(p+s*1.5)} {f(q+L*t)}l{f(h*0.012*(-1)**k)} {f(h*0.022)}",stroke=c,w=w*0.9) for k,t in enumerate((0.3,0.42,0.54,0.66,0.78,0.9)))
    return b
def pine(x,y,h,seed=1,c=MALD,trunk="#7a4f38",lean=6,snow=False):
    r=random.Random(seed); P=[(x,y)]; a=lean
    for i in range(6): a+=r.uniform(-16,16); P.append((P[-1][0]+h*0.15*math.sin(math.radians(a)),P[-1][1]-h*0.15))
    d=smooth(P,False,1.0); b=path(d,stroke=INK,w=h*0.07+6)+path(d,stroke=trunk,w=h*0.07)+"".join(path(f"M{f(p-h*0.02)} {f(q+h*0.05*k)}q{f(h*0.016)} {f(-h*0.012)} {f(h*0.03)} 0",stroke=INK,w=2,op=0.6) for p,q in P[:5] for k in(0,1))
    for i,(p,q) in enumerate(P[2:]):
        for s in(-1,1):
            L=h*(0.34-0.04*i)*r.uniform(0.7,1.1); ex,ey=p+s*L,q+r.uniform(-0.03,0.05)*h; b+=path(f"M{f(p)} {f(q)}Q{f(p+s*L*0.5)} {f(q-h*0.03)} {f(ex)} {f(ey)}",stroke=INK,w=h*0.016+3)
            for k in(0.45,0.75,1.02): u,v=lerp(p,ex,k),lerp(q,ey,k)-h*0.02; R=h*0.085*(1.1-0.2*k); b+=path(f"M{f(u-R)} {f(v)}A{f(R)} {f(R*0.82)} 0 0 1 {f(u+R)} {f(v)}Q{f(u)} {f(v+R*0.24)} {f(u-R)} {f(v)}Z",WH if snow else mix(c,MAL,0.22*k),INK,2.4)+"".join(path(f"M{f(u)} {f(v)}L{f(u+R*0.86*math.cos(t))} {f(v-R*0.7*math.sin(t))}",stroke=mix(c,"#0f2622",0.45),w=1.5,op=0.8) for t in(0.35,0.8,1.25,1.57,1.9,2.35,2.8))
    return b
def bamboo(x,y,h,n=4,seed=1,c="#6f9a5a",gap=26,w=11):
    r=random.Random(seed); b=""; L=""
    for i in range(n):
        X=x+i*gap+r.uniform(-6,6); ln=r.uniform(-3,7); H=h*r.uniform(0.8,1.08); q=lambda t: (X+ln*t*t*h*0.02,y-H*t); d="M"+"L".join(f"{f(q(t/8)[0])} {f(q(t/8)[1])}" for t in range(9)); b+=path(d,stroke=INK,w=w+4)+path(d,stroke=mix(c,"#1f3a2a",0.12*(i%3)),w=w)+"".join(path(f"M{f(q(t/8)[0]-w*0.5)} {f(q(t/8)[1])}h{f(w)}",stroke=INK,w=2) for t in range(1,8))
        for _ in range(7):
            u,v=q(r.uniform(0.45,1)); s=r.choice((-1,1)); u+=s*r.uniform(0,h*0.07)
            for a in(-24,6,34): L+=g(path(f"M0 0Q{f(h*0.05)} {f(-h*0.013)} {f(h*0.105)} 0Q{f(h*0.05)} {f(h*0.013)} 0 0Z",mix(c,"#17352c",r.uniform(0,0.5)),INK,1.4),f"translate({f(u)} {f(v)}) rotate({f((40+a) if s>0 else (140-a))})")
    return b+L
def banana(x,y,h,seed=1,c="#6da068"):
    r=random.Random(seed); b=path(f"M{f(x)} {f(y)}L{f(x)} {f(y-h*0.4)}",stroke=INK,w=h*0.07+5)+path(f"M{f(x)} {f(y)}L{f(x)} {f(y-h*0.4)}",stroke="#8d9a5a",w=h*0.07)
    for a in(-104,-66,-34,-8,22,52,88): L=h*r.uniform(0.5,0.62); b+=g(path(f"M0 0C{f(L*0.2)} {f(-h*0.11)} {f(L*0.75)} {f(-h*0.1)} {f(L)} {f(L*0.12)}C{f(L*0.7)} {f(h*0.05)} {f(L*0.25)} {f(h*0.06)} 0 0Z",mix(c,"#1c4138",r.uniform(0,0.4)),INK,3)+path(f"M0 0Q{f(L*0.5)} {f(-h*0.05)} {f(L*0.94)} {f(L*0.09)}"+"".join(f"M{f(L*t)} {f(-h*0.02)}l{f(L*0.06)} {f(-h*0.055)}M{f(L*t)} {f(-h*0.02)}l{f(L*0.06)} {f(h*0.045)}" for t in(0.25,0.4,0.55,0.7)),stroke=INK,w=1.6,op=0.75),f"translate({f(x)} {f(y-h*0.4)}) rotate({a-90 if False else a-90+0})")
    return b
def rock(x,y,w,h,c="#9aa39c",seed=1,ln=3.4): r=random.Random(seed); P=[(x-w/2,y)]+[(x-w/2+w*t+r.uniform(-0.05,0.05)*w,y-h*q*r.uniform(0.8,1.15)) for t,q in((0.04,0.42),(0.2,0.7),(0.36,1.0),(0.55,0.86),(0.74,0.58),(0.92,0.4))]+[(x+w/2,y)]; return path(pt(P),c,INK,ln)+"".join(path(f"M{f(lerp(P[i][0],x,0.12))} {f(P[i][1]+h*0.08)}L{f(P[i][0]+w*0.03)} {f(y-h*0.12)}",stroke=INK,w=ln*0.5,op=0.6) for i in(2,3,4,5))
def cloud(x,y,s,c=SH,ln=INK,w=3): return g(path("M-150 20C-168 20 -170 -6 -148 -8C-146 -34 -108 -40 -94 -20C-88 -52 -36 -58 -22 -28C-6 -54 44 -50 50 -20C66 -38 104 -30 104 -8C130 -14 150 8 132 20Z",c,ln,w/s)+path("M-128 6C-126 -10 -104 -8 -106 4M-66 6C-70 -22 -32 -28 -30 -6C-28 6 -48 8 -48 -4M14 6C10 -20 46 -22 44 -2C42 8 26 6 28 -4M80 8C80 -6 100 -6 98 6",stroke=ln,w=w*0.7/s),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def lotus(x,y,s,c="#e5a7a0"): return g("".join(o_(f"M0 0C{-14*k} -14 {-10*k} -34 {4*k-8*k} -44C{12*k} -34 {12*k} -14 0 0Z",mix(c,WH,0.1*i),1.6) for i,k in enumerate((2.2,-2.2,1.2,-1.2,0.5))),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def rice(x,y,s,c="#8fae5d",seed=1,ripe=False): r=random.Random(seed); return "".join(path(f"M{f(x)} {f(y)}q{f(k*4*s)} {f(-22*s)} {f(k*11*s)} {f(-(34-abs(k)*4)*s)}",stroke=mix(c,"#2d4a2c",r.uniform(0,0.4)),w=2.4*s) for k in(-2,-1,0,1,2))+("".join(path(f"M{f(x+k*9*s)} {f(y-34*s)}q{f(k*5*s)} {f(-4*s)} {f(k*7*s)} {f(7*s)}",stroke=GAM,w=4*s) for k in(-1,1)) if ripe else "")
# ================= buildings =================
def roof(x,y,w,h,inset=16,over=26,up=10,c=TIL,rib=None,ridge=14,ends="plain",ln=4,sag=0.42,caps=True,rc=None):
    """Tiled slope seen from the front: eave along y, ridge h above it."""
    rib=rib or max(14,w/26); xl,xr=x-over,x+w+over; n=max(3,int((xr-xl)/rib)); tl,tr=x+inset,x+w-inset; dk=mix(c,"#0f1418",0.42); lt=mix(c,"#ffffff",0.22)
    P=lambda u,t: (lerp(lerp(xl,xr,u),lerp(tl,tr,u),t+sag*0.5*t*(1-t)*2*(1 if True else 0)),y-h*(t-sag*t*(1-t))-up*((abs(u-0.5)*2)**5)*(1-t))
    col=lambda u: [P(u,k/8) for k in range(9)]; ED=col(0)+col(1)[::-1]; EV=[P(i/40,0) for i in range(41)]
    b=path(pt(col(0)+col(1)[::-1]+EV[::-1]),c,INK,ln)
    for i in range(n+1): L=col(i/n); d="M"+"L".join(f"{f(a)} {f(q)}" for a,q in L); b+=path(d,stroke=dk,w=rib*0.34)+path(d,stroke=lt,w=rib*0.1,op=0.8)
    b+="".join(path("M"+"L".join(f"{f(a)} {f(q)}" for a,q in [P(i/20,t) for i in range(21)]),stroke=INK,w=1.2,op=0.35) for t in(0.2,0.4,0.6,0.8))
    b+=path("M"+"L".join(f"{f(a)} {f(q)}" for a,q in EV),stroke=INK,w=ln+4)+path("M"+"L".join(f"{f(a)} {f(q)}" for a,q in EV),stroke=mix(c,"#0f1418",0.25),w=ln)
    if caps: b+="".join(circle(*P(i/n,0),rib*0.27,lt,1,f'stroke="{INK}" stroke-width="{f2(ln*0.45)}"') for i in range(n+1))
    ry=y-h; rc=rc or mix(c,"#0f1418",0.2)
    if ends=="swallow": b+=path(f"M{f(tl-w*0.05)} {f(ry-h*0.42)}Q{f(tl+w*0.12)} {f(ry-ridge*0.2)} {f(x+w/2)} {f(ry-ridge*0.5)}Q{f(tr-w*0.12)} {f(ry-ridge*0.2)} {f(tr+w*0.05)} {f(ry-h*0.42)}Q{f(tr-w*0.06)} {f(ry+ridge*0.2)} {f(x+w/2)} {f(ry+ridge*0.7)}Q{f(tl+w*0.06)} {f(ry+ridge*0.2)} {f(tl-w*0.05)} {f(ry-h*0.42)}Z",rc,INK,ln)
    else:
        b+=shp(rr(tl-6,ry-ridge,tr-tl+12,ridge+4,2),rc,ln)+line(f"M{f(tl)} {f(ry-ridge*0.45)}H{f(tr)}",1.4,lt,0.7)
        if ends=="owl": b+="".join(g(o_("M0 6V-20C6 -34 18 -34 22 -24C16 -26 12 -20 16 -12L20 6Z",rc,ln),f"translate({f(X)} {f(ry-ridge+4)}) scale({f2(s*ridge/18)} {f2(ridge/18)})") for X,s in((tl-8,1),(tr+8,-1)))
        if ends=="kick": b+="".join(g(o_("M0 4L-26 -14L-22 -20L6 -8Z",rc,ln*0.9),f"translate({f(X)} {f(ry-ridge+4)}) scale({s} 1)") for X,s in((tl-4,1),(tr+4,-1)))
    return b
def thatch(x,y,w,h,over=26,inset=30,c=STRAW,seed=1,ln=4):
    r=random.Random(seed); xl,xr=x-over,x+w+over; tl,tr=x+inset,x+w-inset; n=26; EV=[(lerp(xr,xl,i/n),y+r.uniform(-3,6)) for i in range(n+1)]
    b=path("M"+f"{f(xl)} {f(y)}Q{f(lerp(xl,tl,0.35))} {f(y-h*0.75)} {f(tl)} {f(y-h)}Q{f(x+w/2)} {f(y-h*1.07)} {f(tr)} {f(y-h)}Q{f(lerp(xr,tr,0.35))} {f(y-h*0.75)} {f(xr)} {f(y)}"+"".join(f"L{f(a)} {f(q)}" for a,q in EV)+"Z",c,INK,ln)
    for k in range(3): t=0.05+k*0.3; b+="".join(path(f"M{f(u)} {f(y-h*(t+0.27))}l{f(r.uniform(-5,5))} {f(h*0.26)}",stroke=mix(c,OCHD,r.uniform(0.3,0.9)),w=2.2) for u in [lerp(lerp(xl,tl,t+0.2)+8,lerp(xr,tr,t+0.2)-8,(i+r.random()*0.6)/int(w/13)) for i in range(int(w/13))])
    return b+path(f"M{f(tl-8)} {f(y-h+6)}Q{f(x+w/2)} {f(y-h*1.09-4)} {f(tr+8)} {f(y-h+6)}",stroke=INK,w=15)+path(f"M{f(tl-8)} {f(y-h+6)}Q{f(x+w/2)} {f(y-h*1.09-4)} {f(tr+8)} {f(y-h+6)}",stroke=mix(c,OCHD,0.45),w=8)
def brick(x,y,w,h,bw=30,bh=12,c=BRK,seed=1,ln=1.2,op=0.5,vary=0.3):
    r=random.Random(seed); b=rect(x,y,w,h,c)
    for j in range(int(h/bh)+1):
        yy=y+j*bh
        if r.random()<vary+0.4: X=x+r.uniform(0,w-bw); b+=rect(X,yy,min(bw,x+w-X),min(bh,y+h-yy),mix(c,"#20262a",r.uniform(0.06,0.24)),0,0.8)
    d="".join(f"M{f(x)} {f(y+j*bh)}H{f(x+w)}" for j in range(1,int(h/bh)+1) if j*bh<h)+"".join(f"M{f(x+i*bw+(bw/2 if j%2 else 0))} {f(y+j*bh)}V{f(min(y+h,y+j*bh+bh))}" for j in range(int(h/bh)+1) if j*bh<h for i in range(int(w/bw)+1) if 0<i*bw+(bw/2 if j%2 else 0)<w); return b+line(d,ln,INK,op)
def lattice(x,y,w,h,kind="grid",c=WDD,bg="#f3e3b8",ln=5,fr=9,seed=1,cell=26):
    r=random.Random(seed); d=""; nx,ny=max(1,round(w/cell)),max(1,round(h/cell)); cx,cy=w/nx,h/ny; X=lambda i:x+i*cx; Y=lambda j:y+j*cy
    if kind=="grid": d="".join(f"M{f(X(i))} {f(y)}V{f(y+h)}" for i in range(1,nx))+"".join(f"M{f(x)} {f(Y(j))}H{f(x+w)}" for j in range(1,ny))
    elif kind=="diamond": d="".join(f"M{f(x+i*cell-h)} {f(y)}l{f(h)} {f(h)}M{f(x+i*cell+h)} {f(y)}l{f(-h)} {f(h)}" for i in range(-int(h/cell)-1,int((w+h)/cell)+2))
    elif kind=="step":                                                                                             # bubujin: nested steps round a window
        for k in range(4):
            q=k*0.115; d+=f"M{f(x+w*q)} {f(y)}V{f(y+h)}M{f(x+w*(1-q))} {f(y)}V{f(y+h)}"[:0]; a,b_,e,z=x+w*(q+0.1),y+h*(q+0.1),x+w*(0.9-q),y+h*(0.9-q)
            if e-a>8 and z-b_>8: d+=f"M{f(a)} {f(b_)}H{f(e)}V{f(z)}H{f(a)}Z"+f"M{f((a+e)/2)} {f(b_)}V{f(b_-h*0.115)}M{f((a+e)/2)} {f(z)}V{f(z+h*0.115)}M{f(a)} {f((b_+z)/2)}H{f(a-w*0.115)}M{f(e)} {f((b_+z)/2)}H{f(e+w*0.115)}"
    elif kind=="lantern": d=f"M{f(x+w*0.26)} {f(y+h*0.2)}H{f(x+w*0.74)}V{f(y+h*0.8)}H{f(x+w*0.26)}ZM{f(x+w*0.5)} {f(y)}V{f(y+h*0.2)}M{f(x+w*0.5)} {f(y+h*0.8)}V{f(y+h)}M{f(x)} {f(y+h*0.35)}H{f(x+w*0.26)}M{f(x)} {f(y+h*0.65)}H{f(x+w*0.26)}M{f(x+w*0.74)} {f(y+h*0.35)}H{f(x+w)}M{f(x+w*0.74)} {f(y+h*0.65)}H{f(x+w)}M{f(x+w*0.26)} {f(y)}V{f(y+h)}M{f(x+w*0.74)} {f(y)}V{f(y+h)}"
    elif kind=="ice":
        cells=[[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]]
        while len(cells)<max(8,int(w*h/(cell*cell*1.4))):
            A=lambda P: abs(sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P))))/2
            P=max(cells,key=A); cells.remove(P); m=len(P); i=max(range(m),key=lambda i:math.dist(P[i],P[(i+1)%m])); j=(i+(m//2 if m>3 else 1)+(1 if m>4 and r.random()<0.4 else 0))%m
            if j==i: j=(i+1)%m
            a=tuple(lerp(P[i][k],P[(i+1)%m][k],t) for t in[r.uniform(0.32,0.68)] for k in(0,1)); b_=tuple(lerp(P[j][k],P[(j+1)%m][k],t) for t in[r.uniform(0.32,0.68)] for k in(0,1)); lo,hi=(i,j) if i<j else (j,i); pa,pb=(a,b_) if i<j else (b_,a)
            cells+=[[pa]+P[lo+1:hi+1]+[pb],[pb]+P[hi+1:]+P[:lo+1]+[pa]]; d+=f"M{f(a[0])} {f(a[1])}L{f(b_[0])} {f(b_[1])}"
    return rect(x,y,w,h,bg)+clip(f"M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}Z",line(d,ln+2.4,INK)+line(d,ln-1,c))+path(rr(x-fr/2,y-fr/2,w+fr,h+fr,1),"none",INK,fr+3)+path(rr(x-fr/2,y-fr/2,w+fr,h+fr,1),"none",c,fr-2)
def door(x,y,w,h,c=CIND,ring=True,frame=WDD,open_=0,inner="#2a211f",nails=False,pegs=True):
    b=rect(x,y,w,h,inner); q=w/2*(1-open_)
    for X,s in((x,1),(x+w,-1)): b+=path(f"M{f(X)} {f(y)}H{f(X+s*q)}V{f(y+h)}H{f(X)}Z",c,INK,4)+"".join(line(f"M{f(X+s*q*t)} {f(y+4)}V{f(y+h-4)}",1.6,INK,0.4) for t in(0.33,0.66))+(circle(X+s*q*0.84,y+h*0.52,w*0.035,BRASS,1,f'stroke="{INK}" stroke-width="2"')+path(f"M{f(X+s*q*0.84-w*0.03)} {f(y+h*0.54)}a{f(w*0.03)} {f(w*0.034)} 0 1 0 {f(w*0.06)} 0",stroke=INK,w=3) if ring else "")+("".join(circle(X+s*q*(0.2+0.3*i),y+h*(0.12+0.12*j),w*0.014,BRASS_L) for i in range(3) for j in range(7) if not(i==2 and j in(3,))) if nails else "")
    return b+shp(rr(x-w*0.07,y-w*0.1,w*1.14,w*0.12,2),frame,4)+shp(rr(x-w*0.07,y-2,w*0.08,h+2,1),frame,4)+shp(rr(x+w*0.99,y-2,w*0.08,h+2,1),frame,4)+shp(rr(x-w*0.09,y+h-w*0.05,w*1.18,w*0.08,1),mix(frame,INK,0.2),4)+("".join(circle(x+w*t,y-w*0.04,w*0.036,GAM,1,f'stroke="{INK}" stroke-width="2.4"') for t in(0.3,0.7)) if pegs else "")
def vtext(s,k,size,x,y,fill,gap=1.12): return "".join(text(ch,k,size,x,y+size*0.86+i*size*gap,fill) for i,ch in enumerate(s))
def couplet(x,y,w,h,s,c=CIN,fg=INK,k="kai"): n=len(s); sz=min(w*0.78,h/(n*1.12+0.3)); return shp(rr(x,y,w,h,2),c,2.6)+vtext(s,k,sz,x+w/2,y+(h-n*sz*1.12)/2,fg)
def lantern(x,y,s=1,c=CIN,lit=True,ch="",shape="round"):
    b=glow(0,40,150,"#ffb74a",0.55) if lit else ""; L=mix(c,"#ffd27a",0.35 if lit else 0)
    b+=line("M0 -30V0",3)+shp("M-20 0H20V10H-20Z",WDD,3)
    if shape=="round": b+=shp("M-20 10C-58 18 -58 72 -20 80H20C58 72 58 18 20 10Z",L,3.4)+line("M-9 10C-30 24 -30 66 -9 80M9 10C30 24 30 66 9 80M0 10V80",1.8,INK,0.45)
    else: b+=shp("M-26 10H26L32 84H-32Z",L,3.4)+line("M-9 10L-11 84M9 10L11 84M-28 34H28M-30 60H30",1.8,INK,0.4)
    return g(b+(text(ch,"ming",40,0,60,INK) if ch else "")+shp("M-20 80H20V90H-20Z" if shape=="round" else "M-34 84H34V93H-34Z",WDD,3)+line("M0 92V122M-6 96V116M6 96V116",2.6,c),f"translate({f(x)} {f(y)}) scale({f2(s)})")
def horsehead(x,y,w,h,steps=3,c=SH,tile=TIL,ln=4,win=True,cap=15):
    """Stepped fire gable of a Huizhou house: body w wide, eave height h, the steps climb to the middle."""
    n=steps; sw=w/(2*n-1); sh=w*0.115; P=[(x,y)]
    T=[(x+i*sw,y-h-min(i,2*n-2-i)*sh) for i in range(2*n-1)]; b=""; O=[(x,y)]
    for i,(a,q) in enumerate(T): O+=[(a,q),(a+sw,q)]
    O+=[(x+w,y)]; b=path(pt(O),c,INK,ln)
    for i,(a,q) in enumerate(T): e=cap*0.9; l=a-e if i<=n-1 else a+2; r_=a+sw+e if i>=n-1 else a+sw-2; b+=path(f"M{f(l)} {f(q-cap*0.2)}L{f(l-(cap*0.5 if i<=n-1 else 0))} {f(q-cap*(1.5 if i<=n-1 else 0.9))}Q{f(lerp(l,r_,0.3))} {f(q-cap*0.8)} {f(lerp(l,r_,0.5))} {f(q-cap*0.95)}Q{f(lerp(l,r_,0.7))} {f(q-cap*0.8)} {f(r_+(cap*0.5 if i>=n-1 else 0))} {f(q-cap*(1.5 if i>=n-1 else 0.9))}L{f(r_)} {f(q-cap*0.2)}Z",tile,INK,ln*0.9)+line(f"M{f(a+4)} {f(q+cap*0.45)}H{f(a+sw-4)}",2,BRKD,0.7)
    if win: b+="".join(shp(rr(x+w*t,y-h*v,w*0.085,w*0.1,1),TILD,2.6)+path(f"M{f(x+w*t-6)} {f(y-h*v-4)}h{f(w*0.085+12)}",stroke=TIL,w=6) for t,v in((0.3,0.84),(0.62,0.84),(0.46,0.5)))
    return b
