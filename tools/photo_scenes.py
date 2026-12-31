"""Scenes for the photography kit: 12 lighting set-ups, 4 apertures, 5 focal lengths, 10 stages, 8 shadow layers.
usage: photo_scenes.py OUTDIR [--draft] [name ...]      1 scene unit = 25 cm."""
import functools, json, sys, time
from photo_render import *
U=250.0 # mm per unit
VASE=[(0.001,0),(0.2,0),(0.24,0.03),(0.36,0.25),(0.40,0.48),(0.30,0.72),(0.13,0.90),(0.12,1.0),(0.17,1.09),(0.155,1.09),(0.10,1.0),(0.1,0.9)]
PEAR=[(0.001,0.02),(0.12,0),(0.23,0.09),(0.27,0.22),(0.24,0.36),(0.16,0.49),(0.115,0.60),(0.085,0.68),(0.03,0.71),(0.001,0.695)]
GOBLET=[(0.001,0),(0.2,0),(0.205,0.012),(0.05,0.04),(0.022,0.1),(0.02,0.34),(0.05,0.40),(0.19,0.52),(0.235,0.70),(0.20,0.92),(0.192,0.92),(0.225,0.70),(0.18,0.535),(0.04,0.43),(0.001,0.42)]
def noise(n,seed,octs=((4,1),(8,.5),(16,.25),(32,.12),(64,.06),(128,.03)),ax=1.0):
    from scipy.ndimage import zoom
    r=np.random.default_rng(seed); o=np.zeros((n,n))
    for f,a in octs:
        g=r.normal(0,1,(max(2,int(f*ax))+3,f+3)); z=zoom(g,(n/(g.shape[0]-3)*1.0,n/(g.shape[1]-3)*1.0),order=3); o+=a*z[:n,:n]
    return (o-o.mean())/o.std()
def mixmap(t,cols): # t in 0..1 -> linear rgb through colour stops
    c=np.array([srgb(h) for h in cols]); x=np.clip(t,0,1)*(len(c)-1); i=np.minimum(x.astype(int),len(c)-2); f=(x-i)[...,None]; return (c[i]*(1-f)+c[i+1]*f).astype(np.float32)
def plaster(h,seed=3,k=0.035): n=noise(1024,seed); return np.clip(np.array(srgb(h))*(1+k*n)[...,None],0,1).astype(np.float32)
@functools.lru_cache
def marble(seed=5): # veins run one way, wander, and fade in and out
    n=2048; y,x=np.mgrid[0:n,0:n]/n; w=noise(n,seed,((2,1),(4,.55),(9,.3),(18,.16),(36,.09),(80,.05))); m=noise(n,seed+1,((2,1),(5,.6),(11,.35))); c=noise(n,seed+2,((2,1),(5,.6),(12,.4),(30,.2)))
    def vein(k,a,sh,gate): t=x*0.75+y*1.1+a*w; d=np.abs(((t*k+sh)%1)-0.5)*2/k; return d,np.clip((m if gate>0 else -m)*0.6+0.45,0,1)
    d1,g1=vein(3,0.085,0.2,1); d2,g2=vein(7,0.05,0.6,-1); v=np.exp(-d1*150)*g1*0.75+np.exp(-d1*22)*g1*0.22+np.exp(-d2*260)*g2*0.4
    return mixmap(np.clip(0.05+0.05*c+v,0,1),["#f4f2ee","#c6c4c1","#8c8c90","#606168"])
@functools.lru_cache
def wood(seed=7,cols=("#3a2012","#6f4526","#96673c","#b98a57"),boards=5,n=2048):
    r=np.random.default_rng(seed); y,x=np.mgrid[0:n,0:n]/n; out=np.zeros((n,n,3),np.float32)
    for b in range(boards):
        a=slice(int(b*n/boards),int((b+1)*n/boards)); w=noise(n,seed+b*3,((2,1),(3,.5),(6,.25),(9,.12)),ax=2.4)[a]; f=noise(n,seed+50+b,((3,1),(6,.8)),ax=90)[a]; v=(y[a]-b/boards-0.5/boards)*boards; c=r.uniform(-0.3,0.3)
        rings=np.sin((np.sqrt((v-c)**2*9+0.02)+0.16*w)*r.uniform(26,36)); t=0.5+0.2*rings+0.13*f+0.05*r.normal(); e=np.minimum(v+0.5,0.5-v)*n/boards; t=t*np.clip(e/5,0.15,1); out[a]=mixmap(t,cols)
    return out
def ground(bsdf,y=0,w=16,d=9,z=0): return {"type":"rectangle","to_world":T().translate([0,y,z]).rotate([1,0,0],-90).scale([w/2,d/2,1]),"bsdf":bsdf}
def wall(bsdf,z=-2.6,w=18,h=9,base=-0.5): return {"type":"rectangle","to_world":T().translate([0,h/2+base,z]).scale([w/2,h/2,1]),"bsdf":bsdf}
def tmap(arr,rx=1,ry=1,rough=None): # a painted surface: matt, or polished when rough is given
    t=tex(arr); t["to_uv"]=T().scale([rx,ry,1])
    return {"type":"twosided","bsdf":{"type":"diffuse","reflectance":t} if rough is None else {"type":"roughplastic","diffuse_reflectance":t,"alpha":rough,"nonlinear":True}}
def sun(az,el,power=5200,color="#fff1dc",r=0.2,D=40): # far away and small: hard-edged, slightly soft shadows, like the sun
    a,e=math.radians(az),math.radians(el); return bulb((D*math.cos(e)*math.sin(a),D*math.sin(e),D*math.cos(e)*math.cos(a)),r,power*(0.2/r)**2*4,color)
def mm(f): return 2*math.degrees(math.atan(18/f))
# ================= the still life =================
def still(): return [lathe("vase",VASE,glaze("#245a63"),(-0.78,0,-0.25),1.3),sphere(0.12,0.34,-0.1,0.34,matte("#e9e5dc")),box(0.98,0,-0.62,0.62,0.98,0.62,matte("#ded9cd"),27),
    lathe("pear",PEAR,satin("#b8ad3a",0.38),(-0.2,0,0.72),0.72),{"type":"cylinder","p0":[-0.2,0.49,0.72],"p1":[-0.165,0.59,0.70],"radius":0.012,"bsdf":matte("#4a3420")},sphere(0.72,0.17,0.42,0.17,metal("Au",0.16)),lathe("goblet",GOBLET,GLASS,(1.42,0,0.12),1.0)]
FLAME=[(0.0005,0),(0.010,0.006),(0.0185,0.022),(0.0215,0.042),(0.019,0.068),(0.0125,0.098),(0.0055,0.126),(0.0005,0.145)]
def candle(x,z,h=0.62,n=44): # wax that glows from inside near the flame, a wick and a teardrop flame
    wax=satin("#efe3c8",0.45); c=np.array(srgb("#ff9440")); glow=lambda t: [float(v*(0.04+0.96*t**3.4)) for v in(0.85,0.36,0.09)]; e=lambda v: {"type":"area","radiance":{"type":"rgb","value":v}}
    return [*[dict(cyl(f"wax{q}",x,h*q/n,z,0.062,h/n,wax,0.0002 if q<n-1 else 0.006),emitter=e(glow((q+1)/n))) for q in range(n)],
        {"type":"cylinder","p0":[x,h-0.01,z],"p1":[x+0.004,h+0.040,z],"radius":0.0042,"bsdf":matte("#111111")},dict(lathe("flame",FLAME[::-1],matte("#000000"),(x+0.002,h+0.018,z)),emitter=e((c*560).tolist()))]
CAM=dict(origin=[0.12,1.25,8.6],target=[0.17,0.60,0],fov=21)
L={ # name: (title, items, exposure, white balance, background, lights for the plan [(kind,x,z,label)], what it does)
"01-overcast":("Overcast sky",lambda:[soft((0,7,1),(0,0,0),9,9,0.95,"#eaf0f7"),fill(0.34,"#e6edf6")],0.35,"#a9aaa8",[("sky",0,0,"whole sky")],"Light from everywhere: soft, almost no shadow, true colour. Good for products, plants and details; flat for drama."),
"02-window":("Window light",lambda:[soft((-4.2,2.2,0.6),(0,0.5,0),2.6,3.4,5.4,"#eef3fb"),fill(0.03)],0.3,"#6e6d6a",[("panel",-4.2,0.6,"large window")],"One large source from the side: soft edges, a full range from light to dark. The most useful light there is."),
"03-midday-sun":("Midday sun",lambda:[sun(-28,63,5200),fill(0.34,"#a9c6ee")],-0.1,"#b9b5ac",[("sun",-1.6,2.6,"high sun")],"Small and far away: short, hard shadows and strong contrast. Blue light from the sky fills the shadows."),
"04-golden-hour":("Golden hour",lambda:[sun(-68,15,5200,"#ffb878"),fill(0.30,"#93abd2")],0.4,"#b3aca2",[("sun",-4.3,1.2,"low sun")],"The sun near the horizon: long shadows, warm light, cool shadows."),
"05-blue-hour-lamp":("Blue hour and a lamp",lambda:[fill(0.11,"#5f8ae0"),soft((3,6,3),(0,0,0),7,7,0.13,"#6f9bee"),bulb((-2.3,1.75,1.1),0.13,60,"#ffab60")],1.6,"#8f9298",[("lamp",-2.3,1.1,"tungsten lamp"),("sky",1.6,1.6,"dusk sky")],"Dusk outside and one warm lamp: two colours of light in one picture."),
"06-softbox-reflector":("Softbox and reflector",lambda:[soft((-2.9,3.1,3.0),(0.1,0.4,0),1.7,1.7,11.5),card((2.7,1.0,1.4),(0.1,0.4,0),2.2,2.2),fill(0.02)],0.1,"#85888c",[("panel",-2.9,3.0,"softbox, 45 degrees"),("card",2.7,1.4,"white card")],"The studio standard: main light at 45 degrees, a white card opposite lifts the shadows."),
"07-clamshell":("Clamshell",lambda:[soft((0,3.4,3.6),(0.1,0.5,0),2.4,1.5,8.5),card((0.1,0.14,4.0),(0.1,2.4,3.3),3.6,1.5),fill(0.03)],0.15,"#b7b4b1",[("panel",0,3.6,"softbox above"),("card",0.1,3.0,"card below")],"Light from the front, above and below: even and flattering, small shadow under each form."),
"08-low-key":("Low key",lambda:[soft((-2.7,2.5,-0.5),(0.1,0.4,0),1.0,1.8,26),fill(0.012)],0.6,"#2b2b2f",[("panel",-2.7,-0.5,"narrow softbox, slightly behind")],"One narrow light, a dark background and no fill. Shape comes from what stays black."),
"09-rim":("Rim light",lambda:[soft((-2.5,2.3,-2.1),(0,0.4,0),0.6,2.6,24),soft((2.8,2.3,-2.1),(0,0.4,0),0.6,2.6,24),fill(0.03)],0.75,"#1b1c20",[("panel",-2.5,-2.1,"strip light"),("panel",2.8,-2.1,"strip light")],"Two strip lights behind the subject draw its outline. Good for glass, metal and bottles."),
"10-high-key":("High key",lambda:[soft((-3.2,3.0,3.0),(0,0.4,0),2.8,2.8,4.4),soft((3.4,3.0,3.0),(0,0.4,0),2.8,2.8,3.0),fill(0.72)],0.75,"#f4f4f3",[("panel",-3.2,3.0,"softbox"),("panel",3.4,3.0,"softbox"),("sky",0,-1.6,"lit background")],"White background, light from all sides: clean and open, for catalogues."),
"11-candle":("Candlelight",lambda:candle(0.40,0.98)+[fill(0.022,"#5a78b0")],1.0,"#5d544c",[("lamp",0.4,0.98,"candle, close")],"A tiny warm light close by: it falls off fast, so near things glow and far things vanish."),
"12-two-gels":("Two colour gels",lambda:[soft((-3.2,1.9,1.5),(0,0.4,0),1.3,2.4,9.5,"#ff3fa6"),soft((3.4,1.9,1.1),(0,0.4,0),1.3,2.4,9.5,"#25b7ff"),fill(0.01)],0.2,"#7d7d84",[("panel",-3.2,1.5,"magenta gel"),("panel",3.4,1.1,"cyan gel")],"Two coloured lights from opposite sides: each shadow takes the colour of the other light.")}
# ================= lenses =================
def city(seed=4): # small lamps far behind, so that blur can be judged
    r=np.random.default_rng(seed); cols=["#ffb45a","#ffd9a0","#ff7a4a","#9fd0ff","#ffe9c8"]; return [bulb((r.uniform(-9,9),r.uniform(0.3,5.2),r.uniform(-20,-15)),0.05,r.uniform(24,60),cols[r.integers(5)]) for _ in range(46)]
def tablecloth(): return {"type":"cube","to_world":T().translate([0,-0.06,3.6]).scale([4.6,0.06,10.4]),"bsdf":tmap(wood(11,("#4a2b18","#80552f","#a87748","#c79b68"),7),1,2,0.16)}
def rowscene(): return [tablecloth(),lathe("v",VASE,glaze("#245a63"),(-0.55,0,0),1.1),lathe("p",PEAR,satin("#b8ad3a",0.38),(0.42,0,0.25),0.78),lathe("g",GOBLET,GLASS,(-1.25,0,1.15),0.95),lathe("v2",VASE,glaze("#b5533a"),(0.75,0,-2.6),1.2),lathe("v3",VASE,glaze("#e2dccd",0.12),(-1.95,0,-4.6),1.3),sphere(1.15,0.2,1.0,0.2,metal("Cu",0.14)),
    soft((-3.4,3.6,3.2),(0,0.4,-0.6),2.8,2.8,8.0,"#fff0dc"),fill(0.03,"#8fb0e0"),wall(matte("#22252c"),-22,70,50,-20)]+city()
def aperture(N,f=85): r=f/(2*N)/U; return lambda s: render(rowscene(),camera([0.05,1.15,7.4],[0,0.62,0],mm(f),s[0],s[1],ap=r,focus=7.35,spp=s[2]),0.6,bloom=0.05)
def focal(f): # walk back as the lens gets longer, so the vase keeps its size
    d=7.4*f/85; return lambda s: render(rowscene(),camera([0.05*d/7.4,0.62+0.53*min(1,d/7.4),d],[0,0.62,0],mm(f),s[0],s[1],ap=f/(2*16)/U,focus=d,spp=s[2]),0.6,bloom=0.05)
# ================= stages =================
def arch(x,z,w,h,d,bsdf,seg=40): # wall panel with an arched opening is heavy; this is a solid arch-topped slab
    pr=[(-w/2,0),(-w/2,h-w/2)]+[(-w/2*math.cos(t),h-w/2+w/2*math.sin(t)) for t in np.linspace(0,math.pi,seg)]+[(w/2,0)]; n=len(pr); V=np.array([[x+a,b,z+d/2] for a,b in pr]+[[x+a,b,z-d/2] for a,b in pr],np.float32); F=[[0,i+1,i] for i in range(1,n-1)]+[[n,n+i,n+i+1] for i in range(1,n-1)]; V2=[];F2=[]
    for t in F: k=len(V2); V2+=[V[i] for i in t]; F2.append([k,k+1,k+2])
    for i in range(n):
        j=(i+1)%n; k=len(V2); V2+=[V[i],V[j],V[n+j],V[i],V[n+j],V[n+i]]; F2+=[[k,k+1,k+2],[k+3,k+4,k+5]]
    V2=np.array(V2,np.float32); F2=np.array(F2,np.uint32); N=np.cross(V2[F2[:,1]]-V2[F2[:,0]],V2[F2[:,2]]-V2[F2[:,0]]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; c=np.array([x,h*0.4,z]); s=np.sign(((V2[F2].mean(1)-c)*N).sum(1)); N*=np.where(s==0,1,s)[:,None]; return ply("arch",V2,np.repeat(N,3,0).astype(np.float32),F2,bsdf)
def leaf(base,ang,L,w,tilt=0.0,bend=0.25,n=14): # one leaf blade as a mesh, for casting shadows
    t=np.linspace(0,1,n); wd=w*np.sin(np.pi*t**0.8)**0.9; ca,sa=math.cos(ang),math.sin(ang); cx=t*L; cy=-bend*L*t**2; V=[]
    for x,y,b in zip(cx,cy,wd):
        for s in(-1,1): px,py=x,y+s*b*math.cos(tilt); V.append([base[0]+px*ca-py*sa,base[1]+px*sa+py*ca,base[2]+s*b*math.sin(tilt)])
    F=[[2*i,2*i+1,2*i+2] for i in range(n-1)]+[[2*i+1,2*i+3,2*i+2] for i in range(n-1)]; V=np.array(V,np.float32); return V,np.array(F,np.uint32)
def foliage(parts): # many leaves joined into one mesh
    V=[];F=[];k=0
    for v,f in parts: V.append(v); F.append(f+k); k+=len(v)
    V=np.concatenate(V); return ply("leaves",V,np.tile(np.array([[0,0,1]],np.float32),(len(V),1)),np.concatenate(F),matte("#2e4a2c"))
def palm(base,ang,L,n=26,w=0.05,seed=1): # a frond: leaflets along a curved stem
    r=np.random.default_rng(seed); P=[leaf(base,ang,L,0.014,bend=0.12)]
    for i in range(n):
        t=0.1+0.88*i/n; x=t*L; y=-0.12*L*t*t; p=(base[0]+x*math.cos(ang)-y*math.sin(ang),base[1]+x*math.sin(ang)+y*math.cos(ang),base[2]+r.uniform(-.06,.06)); ll=L*0.42*math.sin(math.pi*min(1,t*0.8+0.16))
        for s in(-1,1): P.append(leaf(p,ang-0.2*t+s*(0.95-0.45*t)+r.normal(0,.05),ll*r.uniform(.9,1.1),w*L*0.35,r.uniform(-.7,.7),s*0.10))
    return P
def tree(cx,cy,z,n=420,R=2.6,s=0.17,seed=2):
    r=np.random.default_rng(seed); out=[]
    for _ in range(n): a=r.uniform(0,2*np.pi); q=R*math.sqrt(r.uniform(0,1)); out.append(leaf((cx+q*math.cos(a)*1.3,cy+q*math.sin(a),z+r.uniform(-1.6,1.6)),r.uniform(0,2*np.pi),s*r.uniform(.7,1.5),s*0.26,r.uniform(-1,1)))
    return out
def panes(x,y,z,w,h,nx,ny,t=0.07,bsdf=None,ry=0): # window frame with glazing bars
    b=bsdf or matte("#dddddd"); B=lambda px,py,sx,sy: {"type":"cube","to_world":T().translate([x,y,z]).rotate([0,1,0],ry).translate([px,py,0]).scale([sx/2,sy/2,t/2]),"bsdf":b}
    return [B(-w/2+i*w/nx,0,t*(1.6 if i in(0,nx) else 0.7),h+t) for i in range(nx+1)]+[B(0,-h/2+j*h/ny,w+t,t*(1.6 if j in(0,ny) else 0.7)) for j in range(ny+1)]
def surround(x,y,z,w,h,ry=0): b=matte("#777777"); B=lambda px,py,sx,sy: {"type":"cube","to_world":T().translate([x,y,z]).rotate([0,1,0],ry).translate([px,py,0]).scale([sx/2,sy/2,0.05]),"bsdf":b}; return [B(-w/2-6,0,12,40),B(w/2+6,0,12,40),B(0,h/2+6,w,12),B(0,-h/2-6,w,12)]
def cast(xw,yw,z,el,az,zw=0.0): # where to hold something at depth z so that its shadow falls at (xw,yw) on the wall at zw
    a,e=math.radians(az),math.radians(el); d=z-zw; return xw+d*math.tan(a),yw+d*math.tan(e)/math.cos(a),z
STCAM=lambda s,o=(0,1.35,8.8),t=(0,0.95,0),f=26,**k: camera(list(o),list(t),f,s[0],s[1],spp=s[2],**k)
P_=lambda h,k=2,s=3: tmap(plaster(h,s),k,k)
STAGES={
"ivory-arch":("Ivory arch and steps, low sun",lambda s: render([ground(P_("#e8dfd0",4)),wall(P_("#eadfce",3,4)),arch(0.9,-1.5,1.9,2.7,0.5,matte("#dccbb2")),box(-0.2,0,-0.2,2.6,0.34,1.7,P_("#e6d9c5",1,6)),box(-0.55,0.34,-0.35,1.3,0.36,1.1,P_("#e9ddcb",1,7)),sun(-52,30,5200,"#ffe0b5"),fill(0.36,"#cfdcf0")],STCAM(s),-0.1)),
"terracotta":("Terracotta drums, hard sun",lambda s: render([ground(P_("#c96f4a",4)),wall(P_("#cd7a55",3,4)),cyl("a",0,0,0,0.92,0.5,matte("#d98a63"),0.03),cyl("b",-1.45,0,-0.7,0.55,1.15,matte("#c4643f"),0.03),cyl("c",1.5,0,-0.9,0.44,1.75,matte("#dd9a72"),0.03),sun(-46,44,5200),fill(0.30,"#b9cdf0")],STCAM(s),-0.05)),
"sage-window":("Sage plinth in window sun",lambda s: render([ground(P_("#a7b49b",4)),wall(P_("#b1bda5",3,4)),cyl("a",0.15,0,-0.1,1.0,0.42,matte("#c4ceb8"),0.03),sun(-50,30,520000,"#fff0d4",2.0,400),fill(0.30,"#d5e2ee")]+panes(*cast(0.55,1.75,9.6,30,-50,-2.6),2.6,3.0,2,3,0.09)+surround(*cast(0.55,1.75,9.6,30,-50,-2.6),2.6,3.0),STCAM(s),0.55)),
"palm-shade":("Sand stage under a palm",lambda s: render([ground(P_("#dcc8a8",4)),wall(P_("#e4d2b4",3,4)),box(0.1,0,-0.2,2.1,0.4,1.5,P_("#e8d9bf",1,6)),sun(-40,40,5200,"#ffe9c6"),fill(0.36,"#cfe0f2"),foliage(palm((-5.05,3.3,1.5),0.5,3.4,seed=3)+palm((-5.05,2.8,1.8),-0.06,3.0,seed=5)+palm((-4.4,4.8,1.9),-0.35,3.0,seed=8))],STCAM(s),-0.05)),
"black-gloss":("Black gloss with a rim of light",lambda s: render([ground(glaze("#0b0b0d",0.03),d=14),wall(matte("#4a4e5a"),-4.5,30,14),cyl("a",0,0,0,1.05,0.36,glaze("#111114",0.06),0.025),soft((-3.0,2.6,-2.6),(0,0.3,0),0.5,3.2,16,"#dfe9ff"),soft((3.0,2.6,-2.6),(0,0.3,0),0.5,3.2,16,"#ffe6cc"),soft((0,5,-0.4),(0,0,0),2.6,0.9,9),soft((0,3.4,-3.2),(0,1.0,-4.5),5,0.5,5.0,"#b9c8e8"),fill(0.02)],STCAM(s),0.8,bloom=0.05)),
"white-high-key":("White on white",lambda s: render([sweep("#f3f3f2"),cyl("a",0,0,0,1.25,0.22,matte("#f7f7f6"),0.03),cyl("b",0,0.22,-0.05,0.85,0.22,matte("#f7f7f6"),0.03),soft((-3.6,3.6,3.2),(0,0.3,0),3.2,3.2,4.6),fill(0.55)],STCAM(s),0.35)),
"grey-seamless":("Grey seamless paper",lambda s: render([sweep("#8b8d90"),soft((-1.2,5.2,1.2),(0,0,-1),3.4,2.4,7.5),fill(0.07)],STCAM(s,(0,1.6,8.8),(0,1.2,0)),0.45)),
"walnut-table":("Walnut table, city lights behind",lambda s: render([{"type":"cube","to_world":T().translate([0,-0.1,0]).scale([7,0.1,2.6]),"bsdf":tmap(wood(21,("#3a2112","#6b4326","#8f6038","#b08152"),5),3,1,0.32)},soft((-4,4,2.5),(0,0,0),2.6,2.6,24,"#ffe6c8"),fill(0.05,"#8fb0e0"),wall(matte("#15171d"),-24,80,60,-25)]+city(9),camera([0,1.25,6.4],[0,0.62,0],30,s[0],s[1],ap=0.055,focus=4.6,spp=s[2]),0.45,bloom=0.07)),
"marble-counter":("Marble counter, soft daylight",lambda s: render([{"type":"cube","to_world":T().translate([0,-0.1,0]).scale([7,0.1,2.2]),"bsdf":tmap(marble(),1.0,1.0,0.05)},wall(P_("#d9d5cc",3,4),-4.2,22,12),soft((-4.6,3.2,1.0),(0,0,0),3.0,3.6,5.6,"#eef4ff"),fill(0.16)],camera([0,1.9,6.4],[0,0.42,0],30,s[0],s[1],ap=0.05,focus=6.0,spp=s[2]),0.1)),
"two-gels":("Magenta and cyan",lambda s: render([ground(P_("#b9b9c2",4)),wall(P_("#b9b9c2",3,4)),cyl("a",0,0,0,0.95,0.6,satin("#d5d5dc",0.3),0.03),sphere(-1.5,0.42,-0.5,0.42,satin("#d5d5dc",0.22)),box(1.55,0,-0.8,0.8,1.5,0.8,satin("#d5d5dc",0.3),24),soft((-4,2.4,1.6),(0,0.5,-0.6),1.4,3,8.5,"#ff3fa6"),soft((4,2.4,1.6),(0,0.5,-0.6),1.4,3,8.5,"#25b7ff"),fill(0.012)],STCAM(s),0.2))}
# ================= shadow layers: what a light casts on a white wall; lay over a picture with "multiply" =================
def shade(items,s,el=26,az=-38,r=0.2,fl=0.10): # the camera stands between the wall and whatever casts the shadow
    im=render([wall(matte("#ffffff"),0,40,24),sun(az,el,5200,"#ffffff",r),fill(fl)]+items,camera([0,2.2,1.6],[0,2.2,0],120,s[0],s[1],spp=s[2]),-1.0); a=np.asarray(im).astype(np.float32).mean(2)
    lo,hi=np.percentile(a,1),np.percentile(a,99.5); a=0.42+0.58*np.clip((a-lo)/(hi-lo),0,1); return Image.fromarray((np.repeat(a[...,None],3,2)*255+0.5).astype(np.uint8)) # lit wall = white, deepest shade = 42 %
BAR=matte("#666666")
SHADOWS={
"window-panes":("Window with glazing bars",lambda s: shade(panes(*cast(-0.3,2.2,3.0,26,-38),2.7,2.9,3,4,0.09)+surround(*cast(-0.3,2.2,3.0,26,-38),2.7,2.9),s)),
"tall-windows":("Two tall windows",lambda s: shade(panes(*cast(-1.2,2.4,4.2,32,-30),1.25,3.6,2,5,0.08)+panes(*cast(0.75,2.4,4.2,32,-30),1.25,3.6,2,5,0.08)+[o for x in(-3.75,-0.225,3.3) for o in[{"type":"cube","to_world":T().translate(list(cast(x,2.4,4.2,32,-30))).scale([1.8 if abs(x+0.225)>1 else 0.31,6,0.05]),"bsdf":BAR}]]+[{"type":"cube","to_world":T().translate(list(cast(-0.2,2.4+q*3.9,4.2,32,-30))).scale([4,2.1,0.05]),"bsdf":BAR} for q in(-1,1)],s,32,-30,0.26)),
"blinds":("Venetian blinds",lambda s: shade([{"type":"cube","to_world":T().translate(list(cast(-0.2,0.2+i*0.235,2.3,24,-34))).rotate([1,0,0],32).scale([2.3,0.10,0.006]),"bsdf":BAR} for i in range(20)]+[{"type":"cube","to_world":T().translate(list(cast(x,2.2,2.3,24,-34))).scale([0.014,4,0.014]),"bsdf":BAR} for x in(-1.7,1.2)],s,24,-34)),
"palm":("Palm fronds",lambda s: shade([foliage(palm(cast(-2.9,0.7,2.4,26,-38),0.62,3.9,seed=3)+palm(cast(-3.0,1.6,2.9,26,-38),0.12,3.4,seed=5)+palm(cast(-2.6,4.2,3.4,26,-38),-0.38,3.2,seed=8))],s)),
"tree":("Dappled tree shade",lambda s: shade([foliage(tree(*cast(-0.6,2.8,4.2,30,-34),1000,2.6,0.24,2)+tree(*cast(0.3,2.4,7.5,30,-34),420,3.0,0.28,6))],s,30,-34,0.42)),
"branch":("Olive branch",lambda s: shade([foliage((lambda B: sum([[leaf((B[0]+0.33*i,B[1]+0.155*i+0.05*math.sin(i),B[2]+0.05*(i%3)),0.42+sg*(0.75+0.1*(i%4)),0.66,0.10,0.3*sg,0.12) for sg in(-1,1)] for i in range(14)],[])+[leaf((B[0]-0.7,B[1]-0.3,B[2]),0.44,6.2,0.022,bend=0.0)])(cast(-2.6,0.9,2.2,26,-38)))],s)),
"lattice":("Chinese lattice window",lambda s: shade(lattice(*cast(0,2.2,2.8,26,-38),3.0,3.0)+surround(*cast(0,2.2,2.8,26,-38),3.0,3.0),s)),
"balusters":("Balusters",lambda s: shade([{"type":"cube","to_world":T().translate(list(cast(-3.2+i*0.46,1.0,2.2,22,-36))).scale([0.055,2.0,0.055]),"bsdf":BAR} for i in range(16)]+[{"type":"cube","to_world":T().translate(list(cast(0,3.05,2.2,22,-36))).scale([6,0.10,0.10]),"bsdf":BAR}],s,22,-36))}
def lattice(x,y,z,w,h,n=6,t=0.075): # stepped-square lattice of the kind used in garden windows
    B=lambda px,py,sx,sy: {"type":"cube","to_world":T().translate([x+px,y+py,z]).scale([sx/2,sy/2,t/2]),"bsdf":BAR}; u=w/n; out=[]
    for i in range(n+1): out+=[B(-w/2+i*u,0,t*(2 if i in(0,n) else .8),h+t)] if i in(0,n) else []; out+=[B(0,-h/2+i*u,w+t,t*2)] if i in(0,n) else []
    for i in range(n):
        for j in range(n):
            cx,cy=-w/2+(i+.5)*u,-h/2+(j+.5)*u
            if (i+j)%2: out+=[B(cx-u*.5,cy,t*.8,u),B(cx+u*.5,cy,t*.8,u),B(cx,cy,u,t*.8)]
            else: out+=[B(cx,cy-u*.5,u,t*.8),B(cx,cy+u*.5,u,t*.8),B(cx,cy,t*.8,u)]
    return out
JOBS={}
for k,(t,li,ev,bg,plan,why) in L.items(): JOBS["lighting/"+k]=(t,lambda s,li=li,ev=ev,bg=bg,k=k: render([sweep(bg)]+still()+li(),camera(W=s[0],H=s[1],spp=s[2],**CAM),ev,bloom=0.04 if k[:2] in("11","05","09") else 0.0,depth=14))
for N in(1.4,2.8,5.6,16): JOBS[f"lens/aperture-f{str(N).replace('.','_')}"]=(f"85 mm at f/{N:g}",aperture(N))
for f in(24,35,50,85,135): JOBS[f"lens/focal-{f}mm"]=(f"{f} mm, same subject size",focal(f))
for k,(t,fn) in STAGES.items(): JOBS["stages/"+k]=(t,fn)
for k,(t,fn) in SHADOWS.items(): JOBS["shadows/"+k]=(t,fn)
if __name__=="__main__":
    out=sys.argv[1]; draft="--draft" in sys.argv; want=[a for a in sys.argv[2:] if not a.startswith("--")]
    for k,(t,fn) in JOBS.items():
        if want and not any(k.startswith(w) for w in want): continue
        fn_=f"{out}/{k}.jpg"; os.makedirs(os.path.dirname(fn_),exist_ok=True)
        if os.path.exists(fn_) and not draft: continue
        big=k.startswith(("stages","shadows")); s=(480,320,24) if draft else (1920,1280,96) if big else (1500,1000,128); t0=time.time(); fn(s).save(fn_,quality=91,subsampling=0); print(k,round(time.time()-t0,1),flush=True)
