"""Drawing primitives for the Sisyphus collection (SVG strings): a poseable figure in the manner of Attic vase painting,
boulders, hills, borders and props. Deterministic. Figures face right and are 100 units tall; y grows downwards."""
import math, random, itertools
TAU=math.tau
_ids=itertools.count()
def reset():
    global _ids; _ids=itertools.count()
def uid(): return f"s{next(_ids)}"
def f(v):
    s=f"{v:.1f}"; s=s[:-2] if s.endswith(".0") else s
    return "0" if s=="-0" else s
def lerp(a,b,t): return a+(b-a)*t
def mix(a,b,t):
    a,b=[int(a[i:i+2],16) for i in (1,3,5)],[int(b[i:i+2],16) for i in (1,3,5)]
    return "#"+"".join(f"{int(round(x+(y-x)*max(0,min(1,t)))):02x}" for x,y in zip(a,b))
def stops(S): return "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in S)
def lin(S,x1=0,y1=0,x2=0,y2=1,extra=""):
    i=uid(); return f"url(#{i})", f'<defs><linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" {extra}>{stops(S)}</linearGradient></defs>'
def rad(S,cx=0.5,cy=0.5,r=0.5,extra=""):
    i=uid(); return f"url(#{i})", f'<defs><radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}" {extra}>{stops(S)}</radialGradient></defs>'
def rect(x,y,w,h,fill,rx=0,op=1,extra=""): return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{fill}" fill-opacity="{op}" {extra}/>'
def circle(x,y,r,fill,op=1,extra=""): return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}" fill-opacity="{op}" {extra}/>'
def path(d,fill="none",stroke="none",w=1,op=1,extra=""): return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w:.2f}" opacity="{op}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def poly(P,fill,op=1,extra=""): return f'<polygon points="{" ".join(f"{f(x)},{f(y)}" for x,y in P)}" fill="{fill}" fill-opacity="{op}" {extra}/>'
def g(body,tr="",extra=""): return f'<g transform="{tr}" {extra}>{body}</g>'
def glow(x,y,r,col,op=0.8):
    u,d=rad([(0,col,op),(0.4,col,op*0.4),(1,col,0)]); return d+circle(x,y,r,u)
# ---------------- vectors and curves ----------------
def add(a,b,k=1): return (a[0]+b[0]*k,a[1]+b[1]*k)
def sub(a,b): return (a[0]-b[0],a[1]-b[1])
def norm(v): l=math.hypot(*v) or 1; return (v[0]/l,v[1]/l)
def perp(v): return (-v[1],v[0])
def rot(p,deg,c=(0,0)):
    a=math.radians(deg); x,y=p[0]-c[0],p[1]-c[1]; return (c[0]+x*math.cos(a)-y*math.sin(a),c[1]+x*math.sin(a)+y*math.cos(a))
def smooth(P,closed=True,k=0.5,dec=f):
    """Catmull-Rom spline through the points, as SVG cubic segments."""
    n=len(P); d=f"M{dec(P[0][0])} {dec(P[0][1])}"
    for i in range(n if closed else n-1):
        p0=P[(i-1)%n] if closed or i>0 else P[0]; p1=P[i]; p2=P[(i+1)%n]; p3=P[(i+2)%n] if closed or i+2<n else P[n-1]
        c1=(p1[0]+(p2[0]-p0[0])*k/3,p1[1]+(p2[1]-p0[1])*k/3); c2=(p2[0]-(p3[0]-p1[0])*k/3,p2[1]-(p3[1]-p1[1])*k/3)
        d+=f"C{dec(c1[0])} {dec(c1[1])} {dec(c2[0])} {dec(c2[1])} {dec(p2[0])} {dec(p2[1])}"
    return d+("Z" if closed else "")
def f2(v):
    s=f"{v:.2f}".rstrip("0").rstrip("."); return "0" if s in("-0","") else s
def sm(P,closed=True,k=1.0): return smooth(P,closed,k,f2)
def ik(a,b,l1,l2,side):
    """Joint between a and b for two bones; side=+1/-1 picks the bend. Returns (joint, reachable end)."""
    d=sub(b,a); L=math.hypot(*d); m=(l1+l2)*0.9985
    if L>m: b=add(a,norm(d),m); d=sub(b,a); L=m
    L=max(L,abs(l1-l2)+0.01); x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(0,l1*l1-x*x)); u=norm(d)
    return add(add(a,u,x),perp(u),h*side), b
# ---------------- the figure ----------------
BLACK=dict(skin="#17110d",line="#d9824a",cloth="#7d1f17",hair="#17110d",accent="#8c2a1d",w=0.55)     # black-figure on clay
RED=dict(skin="#d0713a",line="#17110d",cloth="#d0713a",hair="#17110d",accent="#8c2a1d",w=0.6)          # red-figure on gloss
WHITE_SKIN="#f1e4cb"
T_UP,T_FO,T_TH,T_SH=17.5,16.5,25,24.5                                                                  # upper arm, forearm, thigh, shank
def limb(A,J,B,pa,pb,outer,ends=(1,1)):
    """Closed outline of a two-bone limb. pa/pb: (t, outer width, inner width) along each bone; outer=+1/-1 is the side the joint points to."""
    u1,u2=norm(sub(J,A)),norm(sub(B,J)); n1,n2=perp(u1),perp(u2); L1=math.dist(A,J); L2=math.dist(J,B)
    n1=(n1[0]*outer,n1[1]*outer); n2=(n2[0]*outer,n2[1]*outer); bend=max(0,1-(u1[0]*u2[0]+u1[1]*u2[1])); nb=norm(add(n1,n2)); jo,ji=pa[-1][1],pa[-1][2]
    O=[add(add(A,u1,L1*t),n1,o) for t,o,_ in pa[:-1]]+[add(J,nb,jo*(1+0.12*bend))]+[add(add(J,u2,L2*t),n2,o) for t,o,_ in pb]
    I=[add(add(A,u1,L1*t),n1,-i) for t,_,i in pa[:-1] if t<1-0.35*bend]+[add(J,nb,-ji*(1+0.5*bend))]+[add(add(J,u2,L2*t),n2,-i) for t,_,i in pb if t>0.3*bend]
    return O+I[::-1]
THIGH=[(-0.02,5.0,6.0),(0.2,7.2,8.5),(0.5,6.7,6.8),(0.8,4.7,4.9),(1,4.1,3.8)]
SHANK=[(0.12,3.7,4.5),(0.32,3.3,6.0),(0.55,2.8,4.8),(0.8,2.2,2.6),(0.98,2.0,2.1)]
UPARM=[(-0.1,3.6,3.4),(0.12,4.4,3.9),(0.45,3.6,4.0),(0.8,2.7,2.9),(1,2.7,2.5)]
FOARM=[(0.15,3.0,2.7),(0.38,2.9,2.6),(0.75,2.0,1.9),(1,1.6,1.6)]
def foot(an,ang,flip=1):
    P=[(-2.0,-2.6),(-3.0,0.6),(-3.5,2.9),(-2.2,4.0),(1.5,3.6),(5.0,4.0),(9.2,4.1),(10.8,3.3),(10.2,2.2),(6.6,0.7),(3.4,-1.4),(2.0,-2.8)]
    return [add(an,rot((x*flip,y),ang)) for x,y in P]
def hand(w,d,kind="open"):
    """d: unit direction the fingers point in."""
    n=perp(d); Q={"open":[(-0.6,-1.7),(2.4,-2.3),(6.6,-1.5),(8.4,-0.4),(6.8,0.7),(3.6,1.5),(3.0,3.4),(1.6,3.7),(0.6,2.2),(-0.6,1.7)],
                  "fist":[(-0.6,-1.7),(1.6,-2.5),(4.2,-2.3),(5.2,-0.2),(4.4,2.1),(2.0,2.6),(-0.6,1.7)]}[kind]
    return [add(add(w,d,a),n,b) for a,b in Q]
# default pose values; angles in degrees, lean = torso tilt forward from vertical
POSE=dict(hip=(0,-52),lean=6,bend=0,head=0,hand1=None,hand2=None,a1=(10,20),a2=(-15,10),foot1=(4,0),foot2=(-6,0),fa1=0,fa2=0,look=1,elbow=1,knee1=1,knee2=1,grip="open")
def skeleton(p):
    p={**POSE,**p}; hip=p["hip"]; a=math.radians(p["lean"]); up=(math.sin(a),-math.cos(a)); fr=(math.cos(a),math.sin(a))
    neck=add(hip,up,31); ctrl=add(add(hip,up,15.5),fr,-p["bend"])
    def ax(t): u=1-t; return (u*u*hip[0]+2*u*t*ctrl[0]+t*t*neck[0],u*u*hip[1]+2*u*t*ctrl[1]+t*t*neck[1])
    def tg(t): return norm((2*(1-t)*(ctrl[0]-hip[0])+2*t*(neck[0]-ctrl[0]),2*(1-t)*(ctrl[1]-hip[1])+2*t*(neck[1]-ctrl[1])))
    sh=ax(0.85); S=dict(p=p,hip=hip,neck=neck,sh=sh,ax=ax,tg=tg)
    for k in "12":
        h=p["hand"+k]
        if h is None:                                                                                  # arm angles: from straight down, forwards positive; then elbow flex
            s,e=p["a"+k]; s+=0; J=add(sh,(math.sin(math.radians(s)),math.cos(math.radians(s))),T_UP); W=add(J,(math.sin(math.radians(s+e)),math.cos(math.radians(s+e))),T_FO)
        else: J,W=ik(sh,h,T_UP,T_FO,p["elbow"])
        S["el"+k],S["wr"+k]=J,W
        fa=p["fa"+k]; an=add(add(p["foot"+k],(7,0)),rot((-7,-4),fa)) if fa>0 else add(add(p["foot"+k],(-3,0)),rot((3,-4),fa)); K,an=ik(hip,an,T_TH,T_SH,-p["knee"+k]); S["kn"+k],S["an"+k]=K,an
    return S
def torso_pts(S,female=False):
    ax,tg=S["ax"],S["tg"]; F=[(0.0,6.0),(0.14,6.1),(0.33,5.0),(0.52,6.6),(0.7,8.3),(0.84,7.6),(0.95,4.6),(1.03,2.9)]
    B=[(1.03,-3.0),(0.95,-5.0),(0.85,-7.0),(0.7,-7.4),(0.52,-6.0),(0.33,-4.9),(0.14,-7.0),(0.0,-8.0),(-0.08,-7.0)]
    if female: F=[(0.0,6.4),(0.14,6.0),(0.33,4.4),(0.52,5.6),(0.68,8.0),(0.82,6.4),(0.95,3.6),(1.03,2.2)]; B=[(t,b*0.88) for t,b in B]
    out=[]
    for t,v in F+B: u=tg(min(1,max(0,t))); n=(-u[1],u[0]); out.append(add(add(ax(min(1,max(0,t))),u,(t-min(1,max(0,t)))*31),n,v))
    return out
def head_paths(S,female=False,beard=True):
    """Profile head in the archaic manner. Returns dict of point lists in figure space."""
    p=S["p"]; base=add(S["neck"],S["tg"](1),3.2); a=p["lean"]*0.45+p["head"]; c=add(base,rot((1.2,-6.6),a)); m=p["look"]
    def T(P): return [add(c,rot((x*m,y),a)) for x,y in P]
    face=[(4.7,-3.9),(5.3,-2.2),(6.2,-0.4),(7.5,1.5),(6.6,2.1),(6.0,2.3),(6.7,2.9),(6.1,3.6),(6.6,4.3),(5.6,5.0),(5.5,6.3),(3.6,7.2),(0.4,6.0),(-1.5,7.5),(-4.4,7.2),(-6.1,2.6),(-6.0,-2.0),(-3.4,-5.9),(0.8,-6.8),(3.6,-5.7)]
    hair=[(4.8,-4.1),(4.4,-2.8),(2.6,-2.5),(0.9,-1.7),(0.5,0.6),(-0.4,2.4),(-1.0,5.2),(-1.6,8.3),(-4.2,9.4),(-6.6,8.0),(-6.8,3.0),(-6.5,-2.2),(-3.7,-6.5),(0.8,-7.4),(4.0,-6.2)]
    if female: hair=[(4.8,-4.1),(4.3,-2.6),(2.4,-2.1),(0.6,-0.6),(-0.6,1.6),(-3.0,3.4),(-5.4,5.4),(-8.6,5.2),(-9.6,2.6),(-7.4,0.4),(-6.4,-2.2),(-3.7,-6.5),(0.8,-7.4),(4.0,-6.2)]
    B=[(0.3,0.8),(1.6,2.5),(3.6,2.6),(5.2,2.0),(6.6,2.2),(5.6,3.0),(6.4,4.0),(7.6,6.4),(8.3,10.6),(5.4,10.2),(2.4,8.2),(0.2,5.2)]
    eye=[(1.7,-0.5),(3.2,-1.5),(4.9,-0.9),(3.4,-0.1)]; brow=[(1.5,-2.0),(3.3,-2.9),(5.0,-2.1)]; fil=[(4.6,-4.3),(0.4,-4.5),(-6.3,-1.2)]; ear=[(-0.4,-0.6),(-1.5,-1.0),(-1.9,0.6),(-0.8,1.7),(-0.1,0.6)]
    out=dict(face=T(face),hair=T(hair),eye=T(eye),brow=T(brow),fillet=T(fil),ear=T(ear),pupil=T([(3.4,-0.8)])[0],mouth=T([(5.9,3.55),(4.4,3.4)]),c=c,a=a)
    if beard and not female: out["beard"]=T(B)
    nk=S["neck"]; u=S["tg"](1); n=(-u[1],u[0]); out["neckp"]=[add(add(nk,u,-2),n,4.2),add(add(nk,u,4),n,3.0),add(c,rot((2.6*m,3.4),a)),add(c,rot((-3.4*m,3.4),a)),add(add(nk,u,3),n,-3.0),add(add(nk,u,-2),n,-4.6)]
    return out
def figure(pose,st=BLACK,cloth="loin",hair_only=False,female=False,beard=True,skin=None,front="",mid="",cracks=True,fillet=True):
    """SVG for a figure. st: colours and incision width. cloth: None | loin. front/mid: extra SVG drawn in front of all / between far arm and torso."""
    S=skeleton(pose); sk=skin or st["skin"]; L=st["line"]; w=st["w"]; p=S["p"]; out=""
    def shape(parts,fill,line=L,ww=None):
        ww=ww or w; return "".join(path(sm(q),"none",line,ww*2.3) for q in parts)+"".join(path(sm(q),fill) for q in parts)
    def arm(k): J,W=S["el"+k],S["wr"+k]; hd=p.get("hd"+k); d=norm(sub(W,J)) if hd is None else (math.cos(math.radians(hd)),math.sin(math.radians(hd))); return [limb(S["sh"],J,W,UPARM,FOARM,p["elbow"]),hand(W,d,p["grip"])]
    def leg(k): return [limb(S["hip"],S["kn"+k],S["an"+k],THIGH,SHANK,-p["knee"+k]),foot(S["an"+k],p["fa"+k])]
    out+=shape(arm("2"),sk)+shape(leg("2"),sk)+mid+shape([torso_pts(S,female)],sk)
    H=head_paths(S,female,beard); out+=shape([H["neckp"],H["face"]],sk)+path(sm(H["neckp"]),sk)
    if cracks:                                                                                         # incised anatomy
        ax,tg=S["ax"],S["tg"]
        def at(t,v): u=tg(t); return add(ax(t),(-u[1],u[0]),v)
        out+=path(sm([at(0.82,7.2),at(0.66,7.4),at(0.6,4.0),at(0.64,0.5)],False),stroke=L,w=w)+path(sm([at(0.52,6.2),at(0.4,3.2),at(0.24,3.4),at(0.12,5.6)],False),stroke=L,w=w*0.8)+path(sm([at(0.46,5.6),at(0.44,3.6)],False),stroke=L,w=w*0.8)+path(sm([at(0.33,4.8),at(0.32,3.3)],False),stroke=L,w=w*0.8)
    out+=shape(leg("1"),sk)
    if cracks:
        for k in ("1",):
            K,A,Hh=S["kn"+k],S["an"+k],S["hip"]; u=norm(sub(K,Hh)); n=perp(u); o=-p["knee"+k]; u2=norm(sub(A,K)); n2=perp(u2)
            out+=path(sm([add(add(Hh,u,6),n,o*4.2),add(add(Hh,u,14),n,o*1.6),add(add(Hh,u,21),n,o*1.4)],False),stroke=L,w=w*0.9)
            out+=path(sm([add(add(K,u2,3.5),n2,-o*2.2),add(add(K,u2,9),n2,-o*1.4),add(add(K,u2,15),n2,-o*2.4)],False),stroke=L,w=w*0.8)+path(sm([add(add(K,u,-2.2),n,o*1.9),add(K,n,o*0.8),add(add(K,u2,2.4),n2,o*1.8)],False),stroke=L,w=w*0.8)
            out+=path(sm([add(A,rot((-1,-1.2),p["fa"+k])),add(A,rot((0.6,0.2),p["fa"+k]))],False),stroke=L,w=w*0.8)
    if cloth=="loin": out+=wrap(S,st["cloth"],L,w)
    out+=path(sm(H["hair"]),st["hair"],L,w)
    if fillet: out+=path(sm(H["fillet"],False),stroke=st["accent"],w=w*3.0)
    if not female:
        for i in range(4): t=(i+1)/5; q=H["hair"]; a_,b_=q[4],q[10]; s_=(lerp(a_[0],b_[0],t),lerp(a_[1],b_[1],t)); e0,e1=q[7],q[9]; e_=(lerp(e0[0],e1[0],t),lerp(e0[1],e1[1],t)); out+=path(f"M{f2(s_[0])} {f2(s_[1])}L{f2(e_[0])} {f2(e_[1])}",stroke=L,w=w*0.6)
    if "beard" in H: out+=path(sm(H["beard"]),st["accent"] if st is BLACK or st.get("redbeard") else st["hair"],L,w*0.9)
    ec=L if sk!=WHITE_SKIN else "#5a1a12"; out+=path(sm(H["eye"]),stroke=ec,w=w*0.9)+circle(H["pupil"][0],H["pupil"][1],0.75,ec)+path(sm(H["brow"],False),stroke=ec,w=w*0.9)+path(sm(H["ear"]),sk,ec,w*0.8)
    if "beard" not in H: out+=path(sm(H["mouth"],False),stroke=ec,w=w*0.8)
    out+=shape(arm("1"),sk)
    if cracks:
        J,W=S["el1"],S["wr1"]; u=norm(sub(J,S["sh"])); n=perp(u); e=p["elbow"]
        out+=path(sm([add(add(S["sh"],u,3),n,e*3.4),add(add(S["sh"],u,8.5),n,0.2*e),add(add(S["sh"],u,12),n,e*2.0)],False),stroke=L,w=w*0.8)
        u2=norm(sub(W,J)); n2=perp(u2); out+=path(sm([add(add(J,u2,2),n2,-e*0.8),add(add(J,u2,9),n2,e*0.2)],False),stroke=L,w=w*0.7)
    return out+front
def wrap(S,col,L,w,length=13.5,t0=0.24):
    """Short pleated wrap from the waist over both thighs. A strongly bent thigh gets its own sleeve of cloth."""
    ax,tg,hip=S["ax"],S["tg"],S["hip"]; q=tg(t0); n=(-q[1],q[0]); wf,wb=add(ax(t0),n,6.0),add(ax(t0),n,-6.6); dot=lambda a,b: a[0]*b[0]+a[1]*b[1]
    T=[norm(sub(S["kn"+k],hip)) for k in "12"]; vf,vb=(T[0],T[1]) if dot(T[0],n)>=dot(T[1],n) else (T[1],T[0]); out=""
    def side(v,s):                                                                                      # normal of the thigh on the front (s=1) or back (s=-1) of the body
        m=perp(v); fr=(n[0]+q[0]*0.8*max(0,dot(v,n)),n[1]+q[1]*0.8*max(0,dot(v,n))); return m if dot(m,fr)*s>0 else (-m[0],-m[1])
    def sleeve(v,k=1.0):
        a,b=side(v,1),side(v,-1); P=[add(add(hip,v,-3),a,7.0),add(add(hip,v,6),a,8.0),add(add(hip,v,length*k),a,7.8),add(hip,v,length*k+1.4),add(add(hip,v,length*k),b,8.4),add(add(hip,v,3),b,9.0),add(add(hip,v,-5),b,8.6),add(ax(0.16),n,-8.6),add(ax(0.24),n,-6.6),add(ax(0.22),n,3.0)]
        s=path(sm(P,k=0.9),col,L,w*1.2)
        for i in range(1,6): u=i/6; e=add(add(hip,v,length*k+1.2*math.sin(u*3.14)),a,lerp(7.6,-8.2,u)); c0=add(ax(0.23),n,lerp(3,-6.4,u)); s+=path(sm([c0,add(add(hip,v,length*0.45),a,lerp(6.6,-7.6,u)),e],False),stroke=L,w=w*0.8)
        return s
    if dot(vf,n)>0.62:
        if dot(vb,n)<0.62: out+=sleeve(vb,0.95)
        out+=sleeve(vf)
    else:
        nf,nb=side(vf,1),side(vb,-1); hf,hb=add(add(hip,vf,length),nf,7.6),add(add(hip,vb,length),nb,8.6); back=add(hip,n,-10.0)
        mid=add(((hf[0]+hb[0])/2,(hf[1]+hb[1])/2),norm(add(vf,vb)),2.2); C=[wf,add(add(hip,vf,3),nf,7.2),hf,mid,hb,back,wb]; out+=path(sm(C,k=0.9),col,L,w*1.2)
        for i in range(1,6):
            u=i/6; a=(lerp(wf[0],wb[0],u),lerp(wf[1],wb[1],u)); v=1-u; b=(v*v*hf[0]+2*u*v*(2*mid[0]-(hf[0]+hb[0])/2)+u*u*hb[0],v*v*hf[1]+2*u*v*(2*mid[1]-(hf[1]+hb[1])/2)+u*u*hb[1])
            out+=path(sm([a,add(((a[0]+b[0])/2,(a[1]+b[1])/2),n,1.2*(1-2*u)),b],False),stroke=L,w=w*0.8)
    return out+path(sm([wf,add(ax(t0),q,-0.7),wb],False),stroke=L,w=w*2.2)
# ---------------- robed figures ----------------
def robed(pose,st=BLACK,skin=None,robe="#17110d",over="#7d1f17",female=False,beard=True,seated=False,hem=3,pattern="dots",front="",back="",mantle=True,hair=None,crown=None):
    """Figure in a long robe with a mantle. back/front: extra SVG behind / before the figure."""
    S=skeleton(pose); sk=skin or st["skin"]; L=st["line"]; w=st["w"]; p=S["p"]; ax,tg,hip=S["ax"],S["tg"],S["hip"]; out=back
    def shape(parts,fill): return "".join(path(sm(q),"none",L,w*2.3) for q in parts)+"".join(path(sm(q),fill) for q in parts)
    def arm(k): J,W=S["el"+k],S["wr"+k]; hd=p.get("hd"+k); d=norm(sub(W,J)) if hd is None else (math.cos(math.radians(hd)),math.sin(math.radians(hd))); return [limb(S["sh"],J,W,UPARM,FOARM,p["elbow"]),hand(W,d,p.get("grip"+k,p["grip"]))]
    def at(t,v): u=tg(t); return add(ax(t),(-u[1],u[0]),v)
    out+=shape(arm("2"),sk)+shape([foot(S["an2"],p["fa2"])],sk)+shape([foot(S["an1"],p["fa1"])],sk)
    H=head_paths(S,female,beard); out+=shape([H["neckp"],H["face"]],sk)+path(sm(H["neckp"]),sk)
    a1,a2=S["an1"],S["an2"]; fx,bx=max(a1[0],a2[0]),min(a1[0],a2[0]); gy=max(a1[1],a2[1])+4-hem; k1=S["kn1"]
    if seated: F=[at(1.0,2.6),at(0.86,6.6),at(0.66,8.0),at(0.4,5.6),add(hip,(8,-7)),add(k1,(1,-6.4)),add(k1,(6.2,-1)),(fx+5.4,gy-12),(fx+7,gy)]; B=[(bx-6,gy),(bx-4.5,gy-10),add(k1,(-7.5,8)),add(hip,(0,9.5)),add(hip,(-8.6,6)),add(hip,(-8.8,-3)),at(0.4,-5.4),at(0.7,-7.6),at(0.88,-6.4),at(1.0,-3.0)]
    else: F=[at(1.0,2.6),at(0.86,6.6),at(0.68,8.4),at(0.36,5.6 if not female else 4.8),at(0.05,7.4),add(k1,(5.6,0)),(fx+6,gy-9),(fx+8,gy)]; B=[(bx-7,gy),(bx-6,gy-9),add(hip,(-9,10)),at(0.04,-8.8),at(0.36,-5.4),at(0.7,-7.8),at(0.88,-6.4),at(1.0,-3.0)]
    R=F+B; out+=path(sm(R,k=0.92),robe,L,w*1.2); c=uid(); inner=""
    line=L if robe!="#f1e4cb" else "#7d1f17"
    n=7
    for i in range(1,n):                                                                                # hanging folds
        u=i/n; top=(lerp(F[5 if seated else 4][0],B[4 if seated else 3][0],u),lerp(F[5 if seated else 4][1],B[4 if seated else 3][1],u)); bot=(lerp(F[-1][0],B[0][0],u),gy+1)
        if seated: top=(lerp(k1[0]+3,k1[0]-7,u),k1[1]+lerp(-2,6,u))
        inner+=path(sm([top,((top[0]+bot[0])/2+1.0*math.sin(i*2.1),(top[1]+bot[1])/2),bot],False),stroke=line,w=w*0.75)
    inner+=rect(bx-14,gy-6.2,fx-bx+30,4.6,over if pattern!="plain" else robe)+"".join(path(f"M{f2(bx-14)} {f2(gy-y)}H{f2(fx+16)}",stroke=line,w=w*0.8) for y in (6.4,1.6))
    x=bx-12
    while x<fx+14: inner+=path(f"M{f2(x)} {f2(gy-2.6)}v-2.6h2.6v1.7h-1.2",stroke=line,w=w*0.75); x+=4.2
    if pattern=="dots":
        rnd=random.Random(5)
        for i in range(60):
            q=(rnd.uniform(bx-10,fx+12),rnd.uniform(ax(0.9)[1],gy-9)); inner+="".join(circle(q[0]+dx,q[1]+dy,0.42,"#f1e4cb" if robe!="#f1e4cb" else over) for dx,dy in((0,-.8),(.75,.4),(-.75,.4)))
    out+=f'<defs><clipPath id="{c}"><path d="{sm(R,k=0.92)}"/></clipPath></defs><g clip-path="url(#{c})">{inner}</g>'
    if mantle:                                                                                          # himation: over the near shoulder, across the hip
        if seated: M=[at(0.97,3.2),at(0.8,4.5),at(0.45,-0.5),add(hip,(7,-8.6)),add(k1,(3,-7.0)),add(k1,(6.8,0)),(k1[0]+4.5,k1[1]+15),(k1[0]-3,k1[1]+17),add(k1,(-9,8)),add(hip,(-2,10.4)),add(hip,(-9.6,5)),at(0.35,-6.4),at(0.75,-8.4),at(0.97,-4.2)]
        else: M=[at(0.98,3.0),at(0.8,3.0),at(0.5,3.0),at(0.22,6.8),add(hip,(8.6,3)),add(hip,(10,17)),add(hip,(4,21)),add(hip,(-6,26)),add(hip,(-10.4,14)),at(0.05,-9.6),at(0.4,-6.6),at(0.75,-8.6),at(0.98,-4.0)]
        out+=path(sm(M,k=0.9),over,L,w*1.2); m=uid(); fo=""
        a_=at(0.96,-1)
        for i in range(7): e=M[[4,5,6,7,8,9,10][i]] ; q=((a_[0]+e[0])/2+(3-i)*0.5,(a_[1]+e[1])/2+2.0); fo+=path(sm([a_,q,e],False),stroke=L,w=w*0.75)
        out+=f'<defs><clipPath id="{m}"><path d="{sm(M,k=0.9)}"/></clipPath></defs><g clip-path="url(#{m})">{fo}</g>'
    hc=hair or st["hair"]; out+=path(sm(H["hair"]),hc,L,w); 
    if crown: out+=crown(H)
    else: out+=path(sm(H["fillet"],False),stroke=st["accent"],w=w*3.0)
    if "beard" in H: out+=path(sm(H["beard"]),hc if hair else st["accent"],L,w*0.9)
    ec=L if sk!=WHITE_SKIN else "#5a1a12"; out+=path(sm(H["eye"]),stroke=ec,w=w*0.9)+circle(H["pupil"][0],H["pupil"][1],0.75,ec)+path(sm(H["brow"],False),stroke=ec,w=w*0.9)
    if not female: out+=path(sm(H["ear"]),sk,ec,w*0.8)
    else: q=H["ear"][2]; out+=circle(q[0]+1.2,q[1]+1.8,0.9,"#d9a441")
    if "beard" not in H: out+=path(sm(H["mouth"],False),stroke=ec,w=w*0.8)
    out+=shape(arm("1"),sk)
    J=S["el1"]; u=norm(sub(J,S["sh"])); nn=perp(u); out+=path(sm([add(add(S["sh"],u,-3),nn,5.4),add(add(S["sh"],u,7.5),nn,5.2),add(add(S["sh"],u,8.6),nn,0),add(add(S["sh"],u,7.5),nn,-5.2),add(add(S["sh"],u,-3),nn,-5.4)]),over if mantle else robe,L,w*1.1)
    return out+front
def polos(H,col="#8c2a1d",line="#d9824a"):                                                              # tall crown for gods of the underworld
    a,b=H["fillet"][0],H["fillet"][2]; u=norm(perp(sub(a,b))); u=u if u[1]<0 else (-u[0],-u[1]); return path("M"+"L".join(f"{f2(x)} {f2(y)}" for x,y in [a,b,add(add(b,u,7.5),sub(b,a),0.1),add(add(a,u,7.0),sub(a,b),0.06)])+"Z",col,line,0.55)+"".join(circle(lerp(a[0],b[0],i/4)+u[0]*3.6,lerp(a[1],b[1],i/4)+u[1]*3.6,0.6,"#f1e4cb") for i in range(5))
def rays(H,col="#d9a441",n=7):
    c=H["c"]; return path(sm(H["fillet"],False),stroke=col,w=1.8)+"".join(path(f"M{f2(c[0]+7.4*math.cos(a))} {f2(c[1]+7.4*math.sin(a))}L{f2(c[0]+12*math.cos(a))} {f2(c[1]+12*math.sin(a))}",stroke=col,w=0.9) for a in [math.radians(-170+i*160/(n-1)) for i in range(n)])
def petasos(H,col="#8c2a1d",line="#d9824a"):
    c,a=H["c"],H["a"]; T=lambda P:[add(c,rot(q,a)) for q in P]; return path(sm(T([(-9.5,-3.6),(-4,-5.4),(-3.4,-8.6),(0.6,-10.2),(4,-8.4),(4.6,-5.6),(10.5,-4.8),(4,-3.6),(-3,-2.8)])),col,line,0.55)+path(sm(T([(-3.8,-5.2),(0.6,-4.6),(4.6,-5.4)]),False),stroke=line,w=0.6)
def helmet(H,col="#17110d",line="#d9824a",crest="#8c2a1d"):
    c,a=H["c"],H["a"]; T=lambda P:[add(c,rot(q,a)) for q in P]
    cr=[(5.6,-9.6),(1.5,-14.0),(-5,-14.4),(-11,-10),(-14.4,-1),(-15.2,10),(-12.2,11.5),(-10.4,2),(-8,-4.6),(-3,-9),(2.4,-9.4)]; out=path(sm(T(cr)),crest,line,0.55)
    I=T(cr); out+="".join(path(f"M{f2(I[i][0])} {f2(I[i][1])}L{f2(I[j][0])} {f2(I[j][1])}",stroke=line,w=0.45) for i,j in((1,10),(2,9),(3,8),(4,7)))
    hm=[(4.2,-7.0),(5.7,-3.6),(6.9,-0.2),(7.8,3.4),(6.3,3.5),(5.6,5.6),(7.0,10.2),(2.8,10.0),(-1.4,8.0),(-5.6,9.4),(-7.5,7.4),(-7.0,-1.0),(-4.6,-6.8),(0.4,-9.0)]
    return out+path(sm(T(hm)),col,line,0.7)+path(sm(T([(1.8,-0.2),(3.8,-1.7),(6.0,-0.7),(5.4,1.0),(3.2,1.1)])),line)+circle(*T([(4.2,-0.3)])[0],0.9,col)+path(sm(T([(-6.6,2.4),(-2.6,-2.2),(4.8,-3.6)]),False),stroke=line,w=0.6)
def wing(o,s=1.0,col="#17110d",line="#d9824a",accent="#8c2a1d",white="#f1e4cb",flip=1,ang=0,n=8):
    """Recurved archaic wing springing from o, sweeping back and up, with separate feathers."""
    T=lambda P:[add(o,rot((x*flip*s,y*s),ang*flip)) for x,y in P]; out=""
    for i in range(n):                                                                                  # flight feathers, lowest first
        u=i/(n-1); bx,by=lerp(-9,-19,u),lerp(4,-15,u); a=lerp(16,68,u**0.9); L=lerp(24,46,math.sin(u*1.75)); W=lerp(3.1,3.6,u); d=(-math.cos(math.radians(a)),-math.sin(math.radians(a))+0.12); d=norm(d); m=perp(d); m=m if m[1]<0 else (-m[0],-m[1]); curl=L*0.20
        c=lambda t_,v: (bx+d[0]*L*t_+m[0]*(curl*t_*t_+v),by+d[1]*L*t_+m[1]*(curl*t_*t_+v))
        P=[c(0,-W*0.7),c(0.4,-W),c(0.8,-W*0.95),c(1.0,-W*0.1),c(0.86,W*0.7),c(0.4,W*0.8),c(0,W*0.7)]; out+=path(sm(T(P)),accent if i%2 else col,line,0.55)+path(sm(T([c(0.06,0),c(0.5,0),c(0.9,-W*0.1)]),False),stroke=line,w=0.4)
    out+=path(sm(T([(-6,7),(-12,5.6),(-20,-3),(-24,-14),(-21,-20),(-17.5,-17),(-13,-7),(-6,-1)])),white,line,0.55)+"".join(path(sm(T([(x,y),(x-3.6,y+2.6)]),False),stroke=col,w=0.5) for x,y in((-9,2.4),(-13,-1.6),(-16,-6.4),(-18.4,-11.6)))
    out+=path(sm(T([(2,4),(-6,4.6),(-12,-0.6),(-16,-10),(-17,-17),(-11.5,-14),(-5,-8),(2,-7)])),col,line,0.6)
    for x,y in((-2.4,-1.6),(-5.6,1.2),(-6.2,-3.6),(-9.4,-1.6),(-9.8,-6.6),(-12.4,-6.4),(-12.8,-11)): out+=path(sm(T([(x+1.5,y-1.5),(x-1.3,y-0.7),(x-0.7,y+1.6)]),False),stroke=line,w=0.5)
    return out
# ---------------- props ----------------
def staff(x,y0,y1,col="#17110d",top="knob",line="#d9824a",lean=0):
    x1=x+lean; out=path(f"M{f2(x)} {f2(y0)}L{f2(x1)} {f2(y1)}",stroke=line,w=2.2)+path(f"M{f2(x)} {f2(y0)}L{f2(x1)} {f2(y1)}",stroke=col,w=1.4)
    if top=="knob": out+=circle(x1,y1-1.4,2.0,col,1,f'stroke="{line}" stroke-width="0.5"')
    if top=="bident": out+=path(f"M{f2(x1-3.6)} {f2(y1-12)}Q{f2(x1-4)} {f2(y1)} {f2(x1)} {f2(y1)}Q{f2(x1+4)} {f2(y1)} {f2(x1+3.6)} {f2(y1-12)}",stroke=col,w=1.5)
    if top=="lotus": out+=path(sm([(x1,y1),(x1-3,y1-4),(x1-3.4,y1-9),(x1-1.2,y1-6),(x1,y1-10.5),(x1+1.2,y1-6),(x1+3.4,y1-9),(x1+3,y1-4)]),"#8c2a1d",line,0.5)
    if top=="herald": out+="".join(f'<ellipse cx="{f2(x1)}" cy="{f2(y1-c_)}" rx="{r_}" ry="{r_}" fill="none" stroke="{col}" stroke-width="1.2"/>' for c_,r_ in((3,3),))+path(f"M{f2(x1-3.4)} {f2(y1-12)}Q{f2(x1-3)} {f2(y1-6)} {f2(x1)} {f2(y1-6)}Q{f2(x1+3)} {f2(y1-6)} {f2(x1+3.4)} {f2(y1-12)}",stroke=col,w=1.2)
    if top=="spear": out+=path(f"M{f2(x1-1.9)} {f2(y1)}Q{f2(x1-1.6)} {f2(y1-6)} {f2(x1)} {f2(y1-11)}Q{f2(x1+1.6)} {f2(y1-6)} {f2(x1+1.9)} {f2(y1)}Z",col,line,0.4)
    return out
def throne(x,y,col="#17110d",line="#d9824a",white="#f1e4cb",accent="#8c2a1d"):
    """Seat top is at y-26; sitter faces right with hips at x."""
    out="".join(path(f"M{f2(x+a)} {f2(y-25)}L{f2(x+a-0.8)} {f2(y-12)}L{f2(x+a+2)} {f2(y-9)}L{f2(x+a)} {f2(y)}H{f2(x+a+5)}L{f2(x+a+4)} {f2(y-9)}L{f2(x+a+6.6)} {f2(y-12)}L{f2(x+a+5)} {f2(y-25)}Z",col,line,0.55) for a in(-14,13))
    out+=rect(x-15,y-14.5,34,2.6,col,extra=f'stroke="{line}" stroke-width="0.4"')+rect(x-16,y-25.4,36,4.4,accent,1,extra=f'stroke="{line}" stroke-width="0.6"')+"".join(circle(x-13+i*4.3,y-23.2,0.9,white) for i in range(8))
    return out+path(f"M{f2(x-15)} {f2(y-24)}C{f2(x-15)} {f2(y-44)} {f2(x-14)} {f2(y-54)} {f2(x-20)} {f2(y-64)}C{f2(x-23)} {f2(y-68)} {f2(x-27)} {f2(y-64)} {f2(x-24)} {f2(y-61)}C{f2(x-18)} {f2(y-52)} {f2(x-19)} {f2(y-40)} {f2(x-19)} {f2(y-24)}Z",col,line,0.6)
def chain(P,r=2.2,col="#17110d",line="#d9824a"):
    """Links along a polyline."""
    out=""; run=0; k=0; step=r*1.75
    for a,b in zip(P,P[1:]):
        L=math.dist(a,b); u=norm(sub(b,a)); an=math.degrees(math.atan2(u[1],u[0]))
        while run<L:
            c=add(a,u,run); ry=r*0.68 if k%2==0 else r*0.26; e=f'<ellipse cx="{f2(c[0])}" cy="{f2(c[1])}" rx="{f2(r*1.15)}" ry="{f2(ry)}" transform="rotate({f2(an)} {f2(c[0])} {f2(c[1])})" fill="none" stroke="'; out+=e+f'{line}" stroke-width="{f2(r*0.72)}"/>'+e+f'{col}" stroke-width="{f2(r*0.44)}"/>'; run+=step; k+=1
        run-=L
    return out
def lyre(x,y,s=1.0,ang=0,col="#17110d",line="#d9824a",white="#f1e4cb"):
    b=path(sm([(-6,6),(-7.5,0),(-4,-4),(4,-4),(7.5,0),(6,6),(0,9)]),col,line,0.6)+path(sm([(-3.6,4),(-4.4,0.6),(0,-1.4),(4.4,0.6),(3.6,4),(0,5.4)]),white,line,0.4)
    b+=path("M-5 -3C-11 -9 -9 -18 -5.5 -22C-4 -24 -6 -26 -8 -25M5 -3C11 -9 9 -18 5.5 -22C4 -24 6 -26 8 -25",stroke=col,w=2.0)+path("M-9 -19.5H9",stroke=col,w=1.6)+"".join(path(f"M{f2(i*1.5)} -19.5L{f2(i*1.0)} 3",stroke=white,w=0.35) for i in range(-3,4))
    return g(b,f"translate({f2(x)} {f2(y)}) rotate({ang}) scale({s})")
def bolt(x,y,ang=0,s=1.0,col="#17110d",line="#d9824a",accent="#8c2a1d"):
    P=[(0,-3),(3.4,-7),(2.4,-13),(0,-18),(-2.4,-13),(-3.4,-7)]; b=path(sm(P),col,line,0.5)+path(sm([(-x_,-y_) for x_,y_ in P]),col,line,0.5)
    for q in(-1,1): b+=path(f"M0 {-3*q}C{6*q} {-6*q} {7*q} {-11*q} {5*q} {-15*q}M0 {-3*q}C{-6*q} {-6*q} {-7*q} {-11*q} {-5*q} {-15*q}",stroke=accent,w=1.1)
    return g(b+rect(-2,-3,4,6,accent,1),f"translate({f2(x)} {f2(y)}) rotate({ang}) scale({s})")
def eagle(x,y,s=1.0,col="#17110d",line="#d9824a",white="#f1e4cb",accent="#8c2a1d"):
    b=wing((3,-2),0.72,col,line,accent,white,1,46,7)
    for k in range(4): b+=path(sm([(-9,1+k*0.5),(-20,0+k*2.6),(-25,1+k*3.2),(-24,3.4+k*3.0),(-9,3.6+k*0.5)]),col if k%2 else accent,line,0.45)
    b+=path(sm([(-11,3),(-5,-2.4),(4,-5),(11,-7.4),(14.4,-9.8),(18,-9.6),(20.4,-7.4),(23.4,-5.4),(22.6,-3.0),(21.0,-4.6),(18,-4.2),(15,-1.0),(9,3.6),(0,6.4),(-8,6)]),col,line,0.6)+path(sm([(20.2,-7.4),(23.6,-5.4),(22.6,-2.8),(21,-4.6),(18.6,-4.8)]),white,line,0.4)
    b+="".join(path(sm([(x_,y_-1.3),(x_-1.4,y_+0.2),(x_,y_+1.5)],False),stroke=line,w=0.45) for x_,y_ in((9,-3),(5,-1),(1,0.6),(-3,2),(6,2),(2,3.6),(11,-0.4)))
    return g(b+wing((5,-3),0.82,col,line,accent,white,1,14,8)+circle(17.4,-7.4,0.85,line)+path("M1 6.4l-3 4.4m0 0l-3.4 .6m3.4 -.6l-.6 3m.6 -3l2.4 1.8M6 5l-1.6 5m0 0l-3 1.4m3 -1.4l.2 3m-.2 -3l2.8 1.4",stroke=col,w=1.1),f"translate({f2(x)} {f2(y)}) scale({s})")
def boat(x,y,s=1.0,col="#17110d",line="#d9824a",accent="#8c2a1d",white="#f1e4cb"):
    b=path("M-52 -14C-58 -26 -54 -36 -46 -40C-50 -32 -47 -22 -40 -12C-20 -6 22 -6 42 -12C50 -18 54 -28 50 -38C60 -32 62 -18 56 -8C48 6 30 10 0 10C-30 10 -46 4 -52 -14Z",col,line,0.7)
    b+=path("M-47 -5C-20 2 24 2 51 -5",stroke=accent,w=2.2)+path("M-44 0C-20 6 24 6 47 0",stroke=line,w=0.5)+path(sm([(46,-5),(49,-7),(53,-5),(49,-3)]),white,line,0.5)+circle(49.4,-5,1.1,col)
    return g(b,f"translate({f2(x)} {f2(y)}) scale({s})")
def hydria(x,y,s=1.0,col="#17110d",line="#d9824a",accent="#8c2a1d"):
    b=path("M-5 0L-4 -3C-14 -9 -15 -22 -7 -27C-4 -29 -4 -31 -4 -34L-7 -37H7L4 -34C4 -31 4 -29 7 -27C15 -22 14 -9 4 -3L5 0Z",col,line,0.7)+path("M-12 -14H12",stroke=accent,w=2.4)+path("M-11 -20H11",stroke=line,w=0.5)
    return g(b+path("M7 -25C14 -28 13 -35 6 -35",stroke=col,w=2),f"translate({f2(x)} {f2(y)}) scale({s})")
def column(x,y,h,w=9,col="#17110d",line="#d9824a",white="#f1e4cb"):
    b=path(f"M{f2(x-w*0.5)} {f2(y)}L{f2(x-w*0.4)} {f2(y-h+8)}H{f2(x+w*0.4)}L{f2(x+w*0.5)} {f2(y)}Z",white,"#17110d",0.6)+"".join(path(f"M{f2(x+w*0.5*k)} {f2(y)}L{f2(x+w*0.4*k)} {f2(y-h+8)}",stroke="#17110d",w=0.4) for k in(-0.5,0,0.5))
    return b+path(f"M{f2(x-w*0.42)} {f2(y-h+8)}C{f2(x-w*0.6)} {f2(y-h+5)} {f2(x-w*0.8)} {f2(y-h+4)} {f2(x-w*0.85)} {f2(y-h+3)}H{f2(x+w*0.85)}C{f2(x+w*0.8)} {f2(y-h+4)} {f2(x+w*0.6)} {f2(y-h+5)} {f2(x+w*0.42)} {f2(y-h+8)}Z",col,line,0.5)+rect(x-w*0.95,y-h,w*1.9,3.4,col)
def waves(x0,x1,y,s=6,col="#17110d",rows=1,fill=None,depth=20):
    """Running-spiral water."""
    out=rect(x0,y,x1-x0,depth,fill) if fill else ""
    for r_ in range(rows):
        x=x0-s; d=""
        while x<x1+s: d+=f"M{f2(x)} {f2(y+r_*s*1.5)}C{f2(x+s*0.4)} {f2(y+r_*s*1.5-s*1.1)} {f2(x+s*1.3)} {f2(y+r_*s*1.5-s)} {f2(x+s*1.15)} {f2(y+r_*s*1.5-s*0.35)}C{f2(x+s*1.05)} {f2(y+r_*s*1.5)} {f2(x+s*0.65)} {f2(y+r_*s*1.5-s*0.1)} {f2(x+s*0.8)} {f2(y+r_*s*1.5-s*0.45)}M{f2(x)} {f2(y+r_*s*1.5)}H{f2(x+s*1.6)}"; x+=s*1.6
        out+=path(d,stroke=col,w=s*0.17)
    return out
# ---------------- named poses ----------------
# slope poses are drawn on level ground; place() tilts the ground, the figure stays upright through lean
POSES={
 "push":   dict(hip=(-8,-47),lean=48,bend=2,head=-34,hand1=(34,-62),hand2=(33,-74),hd1=-62,hd2=-70,foot1=(8,0),foot2=(-38,0),fa1=0,fa2=24),
 "push-b": dict(hip=(-9,-45),lean=50,bend=2,head=-36,hand1=(34,-62),hand2=(33,-74),hd1=-62,hd2=-70,foot1=(-36,0),foot2=(6,0),fa1=24,fa2=0),
 "brace":  dict(hip=(-13,-40),lean=62,bend=-4,head=-26,hand1=(31,-34),hand2=(33,-52),hd1=-40,hd2=-60,foot1=(2,0),foot2=(-46,0),fa1=0,fa2=30),
 "press":  dict(hip=(-2,-50),lean=20,bend=1,head=-24,hand1=(26,-86),hand2=(22,-98),hd1=-70,hd2=-80,foot1=(12,0),foot2=(-22,0),fa1=0,fa2=14),
 "stand":  dict(),
 "watch":  dict(hip=(0,-52),lean=-4,head=6,a1=(-10,18),hand2=(18,-104),hd2=-20,foot1=(6,0),foot2=(-8,0)),
 "walk":   dict(hip=(0,-51.5),lean=5,head=4,a1=(-24,16),a2=(22,24),foot1=(17,0),foot2=(-19,-1),fa1=-10,fa2=26),
 "sit":    dict(hip=(0,-26),lean=14,bend=3,head=10,hand1=(20,-34),hand2=(22,-30),foot1=(26,0),foot2=(16,0),grip="open"),
 "stride": dict(hip=(0,-50),lean=8,head=0,a1=(-20,40),hand2=(26,-92),foot1=(22,0),foot2=(-24,0),fa1=0,fa2=20),
}

def pusher(bx,R,ph=0.1,strain=0.0,reach=46,sink=0.93):
    """Pose for pushing a stone of radius R centred at bx, in the frame of the slope (uphill = +x). ph: step phase 0..1. strain 0..1 lowers and leans."""
    c=(bx,-R*sink); hip=(bx-R-reach+4*strain,-47+7*strain+1.4*math.cos(ph*2*TAU)); hd=lambda a: (c[0]+R*0.97*math.cos(math.radians(a)),c[1]+R*0.97*math.sin(math.radians(a)))
    F=[]
    for q in(ph%1,(ph+0.5)%1):
        d=0.62; xf,xb=15,-31
        if q<d: s=q/d; F.append(((hip[0]+lerp(xf,xb,s),0),max(0,(s-0.62)/0.38)*26))
        else: s=(q-d)/(1-d); e=s*s*(3-2*s); F.append(((hip[0]+lerp(xb,xf,e),-9*math.sin(math.pi*s)),lerp(26,0,min(1,s*1.5))))
    return dict(hip=hip,lean=47+13*strain,bend=2,head=-30-8*strain,hand1=hd(188+4*strain),hand2=hd(214),hd1=-84,hd2=-60,foot1=F[0][0],foot2=F[1][0],fa1=F[0][1],fa2=F[1][1])
STRIDE=(15+31)/0.62                                                                                     # ground covered in one full step cycle
# ---------------- boulders ----------------
ROCKS={"limestone":("#fbf1dc","#d9c7a3","#8f7a58"),"basalt":("#6c7078","#34373d","#121317"),"marble":("#ffffff","#dfe2e6","#9aa3ad"),"granite":("#d6b6a6","#a07a6c","#4d3830"),
 "moss":("#a9bf6a","#6a7f45","#2f3a22"),"gold":("#fff0b4","#dba52f","#6b430a"),"obsidian":("#8a93b0","#23273a","#07080f"),"terracotta":("#f0a878","#c05f34","#5c2412"),"moon":("#fffbe9","#cfd3da","#6d7587"),"ember":("#ffd27a","#d2431c","#2c0906")}
_hull={}
def hull(seed,n=40,squash=0.12):
    """Triangles of a rough convex stone (unit size) as 3D points with outward normals."""
    if (seed,n) in _hull: return _hull[(seed,n)]
    rnd=random.Random(seed*31+7); V=[]; axes=(1.0,rnd.uniform(0.86,0.93),0.95)
    while len(V)<n:
        z=rnd.uniform(-1,1); a=rnd.uniform(0,TAU); r=math.sqrt(1-z*z); q=(r*math.cos(a),r*math.sin(a),z)
        if all(sum((q[i]-o[i])**2 for i in range(3))>rnd.uniform(0.05,0.2) for o in V): V.append(q)
    V=[tuple(q[i]*axes[i]*k for i in range(3)) for q in V for k in (rnd.uniform(1-squash,1.03),)]
    T=[]
    for a,b,c in itertools.combinations(range(n),3):
        A,B,C=V[a],V[b],V[c]; u=[B[i]-A[i] for i in range(3)]; v=[C[i]-A[i] for i in range(3)]; N=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]); l=math.sqrt(sum(q*q for q in N))
        if l<1e-9: continue
        N=[q/l for q in N]; d=sum(N[i]*A[i] for i in range(3)); s=0
        for i,P in enumerate(V):
            if i in(a,b,c): continue
            e=sum(N[j]*P[j] for j in range(3))-d
            if abs(e)<1e-9: continue
            if s==0: s=1 if e>0 else -1
            elif (e>0)!=(s>0): break
        else: T.append(((A,B,C),[-q*s for q in N]))
    _hull[(seed,n)]=T; return T
def boulder(cx,cy,R,seed=1,rock="limestone",roll=0,light=(-0.45,-0.7,0.55),edge=None,ew=0.8,veins=None,n=40,grain=True):
    """Faceted stone lit from the upper left. roll turns the stone while the light stays put. edge: outline colour. veins: gold-repair colour."""
    hi,mid,lo=ROCKS[rock] if isinstance(rock,str) else rock; a=math.radians(roll); ca,sa=math.cos(a),math.sin(a); l=math.sqrt(sum(q*q for q in light)); Lx=[q/l for q in light]; out=""; seg={}; rnd=random.Random(seed*7+1)
    for (A,B,C),N in hull(seed,n):
        if N[2]<=0.015: continue
        N2=(N[0]*ca-N[1]*sa,N[0]*sa+N[1]*ca,N[2]); s=sum(N2[i]*Lx[i] for i in range(3)); s=(s+0.35)/1.35+rnd.uniform(-0.05,0.05); col=mix(mid,hi,(s-0.45)/0.55) if s>0.45 else mix(lo,mid,max(0,s)/0.45)
        P=[(cx+R*(q[0]*ca-q[1]*sa),cy+R*(q[0]*sa+q[1]*ca)) for q in(A,B,C)]; out+=f'<path d="M{f2(P[0][0])} {f2(P[0][1])}L{f2(P[1][0])} {f2(P[1][1])}L{f2(P[2][0])} {f2(P[2][1])}Z" fill="{col}" stroke="{col}" stroke-width="{f2(R*0.012)}" stroke-linejoin="round"/>'
        for i in range(3): k=tuple(sorted(((round(P[i][0],2),round(P[i][1],2)),(round(P[(i+1)%3][0],2),round(P[(i+1)%3][1],2))))); seg[k]=seg.get(k,0)+1
    if grain:
        gr=random.Random(seed+99)
        for _ in range(46):
            r_,b_=R*0.74*math.sqrt(gr.random()),gr.uniform(0,TAU)+a; x_,y_=cx+r_*math.cos(b_),cy+r_*math.sin(b_); out+=circle(x_,y_,R*gr.uniform(0.006,0.022),lo if gr.random()<0.6 else hi,round(gr.uniform(0.25,0.6),2))
    rim=[k for k,v in seg.items() if v==1]
    if edge:
        d="".join(f"M{f2(a_[0])} {f2(a_[1])}L{f2(b_[0])} {f2(b_[1])}" for a_,b_ in rim); out+=path(d,stroke=edge,w=ew)
        d="".join(f"M{f2(a_[0])} {f2(a_[1])}L{f2(b_[0])} {f2(b_[1])}" for (a_,b_),v in sorted(seg.items()) if v==2 and random.Random(repr((round(math.hypot(a_[0]-cx,a_[1]-cy)/R,1),round(math.hypot(b_[0]-cx,b_[1]-cy)/R,1),seed))).random()<0.5); out+=path(d,stroke=edge,w=ew*0.5,op=0.75)
    if veins:
        inner=[k for k,v in sorted(seg.items()) if v==2]; adj={}
        for k in inner:
            for q in k: adj.setdefault(q,[]).append(k)
        start=max(adj,key=lambda q:q[0]*0.3-q[1]); used=set()
        for branch in range(4):
            q=start if branch==0 else rnd.choice(sorted(adj)); d=f"M{f2(q[0])} {f2(q[1])}"
            for _ in range(7):
                E=[k for k in adj.get(q,[]) if k not in used]
                if not E: break
                k=rnd.choice(E); used.add(k); q=k[0] if k[1]==q else k[1]; d+=f"L{f2(q[0])} {f2(q[1])}"
            out+=path(d,stroke=mix(veins,"#000000",0.35),w=R*0.05)+path(d,stroke=veins,w=R*0.032)
    return out
def outline(cx,cy,R,seed=1,roll=0,n=40):
    """Silhouette of the same stone as one polygon."""
    a=math.radians(roll); P=[(R*(q[0]*math.cos(a)-q[1]*math.sin(a)),R*(q[0]*math.sin(a)+q[1]*math.cos(a))) for (T,N) in hull(seed,n) for q in T]; P=sorted(set((round(x,3),round(y,3)) for x,y in P)); 
    def half(Q):
        H=[]
        for q in Q:
            while len(H)>1 and (H[-1][0]-H[-2][0])*(q[1]-H[-2][1])-(H[-1][1]-H[-2][1])*(q[0]-H[-2][0])<=0: H.pop()
            H.append(q)
        return H[:-1]
    return [(cx+x,cy+y) for x,y in half(P)+half(P[::-1])]
# ---------------- ornament ----------------
def meander(x0,y,w,s,col,n=None,th=None):
    """Greek key band of height s, fitted to a whole number of units."""
    n=n or max(1,round(w/(s*1.25))); u=w/n; th=th or s*0.13; d=""
    for i in range(n): x=x0+i*u; k=u/5; h=s/4; d+=f"M{f(x)} {f(y+s)}H{f(x+k*0.5)}V{f(y)}H{f(x+k*4.5)}V{f(y+h*3)}H{f(x+k*2)}V{f(y+h*1.6)}H{f(x+k*3)}M{f(x+k*0.5)} {f(y+s)}H{f(x+u)}" if False else f"M{f(x)} {f(y+s)}V{f(y)}H{f(x+k*4)}V{f(y+h*3)}H{f(x+k*1.6)}V{f(y+h*1.5)}H{f(x+k*2.8)}M{f(x+k*4)} {f(y+h*3)}M{f(x)} {f(y+s)}H{f(x+u)}"
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{f(th)}" stroke-linecap="square" stroke-linejoin="miter"/>'
def tongues(x0,y,w,h,cols,n=None,line="#17110d"):
    n=n or round(w/(h*0.42)); u=w/n; return "".join(path(f"M{f(x0+i*u+u*0.08)} {f(y)}V{f(y+h*0.7)}Q{f(x0+i*u+u*0.5)} {f(y+h*1.12)} {f(x0+i*u+u*0.92)} {f(y+h*0.7)}V{f(y)}Z",cols[i%len(cols)],line,max(1,h*0.03)) for i in range(n))
def palmettes(x0,y,w,h,col,accent,n=None,line=None):
    """Lotus and palmette chain."""
    n=n or max(2,round(w/(h*1.5))); u=w/n; out=""
    for i in range(n):
        x=x0+(i+0.5)*u; b=y+h*0.8
        for k in range(-3,4): a=math.radians(k*24); L=h*(0.72-0.035*abs(k)); q=[(0,0),(-L*0.10,-L*0.55),(0,-L),(L*0.10,-L*0.55)]; out+=path(sm([add((x,b-h*0.04),rot(p_,math.degrees(a))) for p_ in q]),col if k%2 else accent)
        out+=circle(x,b,h*0.09,col)
        lx=x0+i*u; out+=path(f"M{f(lx)} {f(b)}C{f(lx-u*0.22)} {f(b-h*0.25)} {f(lx-u*0.2)} {f(b-h*0.6)} {f(lx-u*0.13)} {f(b-h*0.72)}C{f(lx-u*0.1)} {f(b-h*0.4)} {f(lx)} {f(b-h*0.75)} {f(lx)} {f(b-h*0.75)}C{f(lx)} {f(b-h*0.75)} {f(lx+u*0.1)} {f(b-h*0.4)} {f(lx+u*0.13)} {f(b-h*0.72)}C{f(lx+u*0.2)} {f(b-h*0.6)} {f(lx+u*0.22)} {f(b-h*0.25)} {f(lx)} {f(b)}Z",col)
        for a_,b_ in((lx,x),(x,lx+u)): out+=path(f"M{f(a_)} {f(b)}Q{f((a_+b_)/2)} {f(b+h*0.34)} {f(b_)} {f(b)}",stroke=col,w=h*0.045)
    return out
def rosette(x,y,r,col,n=8): return "".join(circle(x+r*0.68*math.cos(TAU*i/n),y+r*0.68*math.sin(TAU*i/n),r*0.22,col) for i in range(n))+circle(x,y,r*0.26,col)
GLYPH={"A":"M0 10L4 0L8 10M1.4 6.6L6.8 5.4","Γ":"M1 10V0H6.5","Δ":"M0 10L4 0L8 10Z","E":"M1 10.4V0L7 1.4M1 5L6 6.2M1 10L7 11","Θ":"M4 0.6A4.4 4.6 0 1 0 4.1 0.6M4 3V7M2 5H6","I":"M2 0V10","K":"M1 0V10M7 0L1 5.4L7 10","Λ":"M0 10L4 0L8 10","M":"M0 10.6L1 0L4.4 5.6L7.6 0.4L8.6 10","N":"M0.4 10.6L1 0L6.4 8.4L7 0","O":"M4 1A4 4 0 1 0 4.1 1","Π":"M1 10V0H7V6.6","P":"M1 10V0Q7.4 0.4 7 3.2Q6.6 5.8 1 5.4","Σ":"M7 0.4L1 1.6L5.4 5L1 8.6L7 10","T":"M0 0.4H8M4 0.4V10","Y":"M0 0L4 5L8 0M4 5V10","Φ":"M4 1.6A3.8 3.4 0 1 0 4.1 1.6M4 -0.6V10.6","H":"M1 0V10M7 0V10M1 5H7","Z":"M1 0.4H7L1 9.6H7","Ω":"M0.6 10H3Q0.4 7 1 3.4Q2.4 0 4.6 0.2Q7.4 0.6 7.6 4Q7.6 7.4 5.6 10H8","B":"M1 0V10M1 0.2Q6 0 5.4 2.6Q5 4.6 1 4.8Q7.4 5 6.6 7.8Q6 10.2 1 9.8"}
def inscribe(s,x,y,h,col,dx=0,dy=0,w=None,back=False):
    """Painted name in archaic letters, centred on x. dy tilts the line."""
    k=h/10; adv=lambda c:(4.5 if c=="I" else 5 if c==" " else 10.6)*k; W=sum(adv(c) for c in s); out=""; px=x-W/2
    for c in s:
        if c!=" ": out+=g(path(GLYPH[c],stroke=col,w=(w or 1.15)),f"translate({f2(px)} {f2(y+(px-x)*dy)}) scale({f2(k)})")
        px+=adv(c)
    return out
def speckle(w,h,seed,n,cols,r=(0.6,2.4),op=(0.05,0.22)):
    rnd=random.Random(seed); return "".join(circle(rnd.uniform(0,w),rnd.uniform(0,h),rnd.uniform(*r),rnd.choice(cols),round(rnd.uniform(*op),2)) for _ in range(n))
