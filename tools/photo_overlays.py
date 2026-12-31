"""Photographic overlays drawn from numbers: film grain, light leaks, bokeh, flare, sun rays, dust, haze, rain, snow, vignettes.
Glow is added in linear light, then coded as sRGB, so "screen" blending looks close to real light on film.
usage: python tools/photo_overlays.py OUTDIR [name prefixes]    (needs numpy, scipy, Pillow)"""
import math, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, zoom, map_coordinates
W,H=1920,1280; Y,X=np.mgrid[0:H,0:W].astype(np.float32); U,V=(X-W/2)/(H/2),(Y-H/2)/(H/2)
def rgb(h): c=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]); return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4).astype(np.float32)
def srgb(a): a=np.clip(a,0,1); return np.where(a<=0.0031308,a*12.92,1.055*a**(1/2.4)-0.055)
def noise(seed,cells,octaves=4,aspect=1.0): # smooth random clouds, 0..1
    r=np.random.default_rng(seed); o=np.zeros((H,W),np.float32); a=1
    for k in range(octaves):
        n=cells*2**k; g=r.random((max(4,int(n*H/W*aspect))+3,n+3)); o+=a*map_coordinates(g,[Y/H*(g.shape[0]-3)+1,X/W*n+1],order=3,mode="nearest").astype(np.float32); a*=0.5
    o-=o.min(); return o/o.max()
def light(img,seed=0): # linear light -> 8 bit, with a grain-size dither so that slow gradients do not band
    s=srgb(1-np.exp(-np.maximum(img,0)*1.15))*255; d=np.random.default_rng(seed).normal(0,0.75,(H,W,1)); return np.where(s<0.3,0,np.clip(s+d*np.clip(s/6,0,1),0,255)).round().astype(np.uint8)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------- grain: grey 50 %, blend "overlay" ----------
def grain(seed,size,amount,colour=0.0):
    r=np.random.default_rng(seed)
    def layer(): n=0.75*G(r.normal(0,1,(H,W)),size)*size*3.54+0.25*G(r.normal(0,1,(H,W)),size*2.4)*size*8.5; return n/n.std()
    m=layer(); a=np.stack([(1-colour)*m+colour*layer() for _ in range(3)],-1); return np.clip(127.5+a/a.std()*amount*127.5,0,255).round().astype(np.uint8)
# ---------- light leaks: "screen" ----------
def leak(seed,parts):
    o=np.zeros((H,W,3),np.float32); w=noise(seed,3,3)-0.5; w2=noise(seed+9,5,2)-0.5
    for x,ang,width,col,p in parts:
        d=(U+0.55*w-x)*math.cos(ang)+(V+0.3*w2)*math.sin(ang); o+=(np.exp(-(np.abs(d)/width)**1.6)*(0.65+0.7*noise(seed+3,2,2))*p)[...,None]*rgb(col)
    return light(o,seed)
# ---------- bokeh: discs of a lens with n blades ----------
def disc(o,cx,cy,R,col,p,blades=0,rot=0.0,ring=0.35,eye=0.0):
    x0,x1,y0,y1=max(0,int(cx-R-3)),min(W,int(cx+R+4)),max(0,int(cy-R-3)),min(H,int(cy+R+4))
    if x0>=x1 or y0>=y1: return
    x,y=X[y0:y1,x0:x1]-cx,Y[y0:y1,x0:x1]-cy; d=np.hypot(x,y)
    if blades: a=np.arctan2(y,x)+rot; k=np.cos(math.pi/blades)/np.cos((a%(2*math.pi/blades))-math.pi/blades); d=d/(0.45+0.55*k) # rounded polygon
    m=np.clip(R-d,0,1)*(1-ring+ring*np.clip(d/R,0,1)**6)
    if eye: ex,ey=(cx-W/2)/(W/2),(cy-H/2)/(W/2); m*=np.clip(R*1.04-np.hypot(x+ex*eye*R,y+ey*eye*R),0,1) # the barrel cuts discs near the corners
    o[y0:y1,x0:x1]+=(m*p)[...,None]*rgb(col)
def bokeh(seed,n,cols,Rm,Rs,blades,band=None,p=0.5):
    r=np.random.default_rng(seed); o=np.zeros((H,W,3),np.float32)
    for _ in range(n):
        R=Rm*math.exp(r.normal(0,Rs)); cy=r.uniform(0,H) if band is None else H*(band[0]+band[1]*r.normal()); disc(o,r.uniform(-40,W+40),cy,R,cols[r.integers(len(cols))],p*math.exp(r.normal(-0.3,0.65)),blades,0.3,eye=0.38)
    return light(G(o,(0.9,0.9,0))+0.10*G(o,(40,40,0)),seed)
# ---------- flare ----------
def flare(sx,sy,ghosts,seed=1,blades=8):
    o=np.zeros((H,W,3),np.float32); x,y=X-sx,Y-sy; d=np.hypot(x,y)/H; a=np.arctan2(y,x); r=np.random.default_rng(seed)
    o+=(0.0022/(d*d+0.0016))[...,None]*rgb("#fff1d6")*0.75+(np.exp(-d*3.6)*0.12)[...,None]*rgb("#ffc98a")
    st=np.zeros_like(d)
    for k in range(blades): t=np.abs(np.angle(np.exp(1j*(a-(2*math.pi*k/blades+0.21))))); st+=np.exp(-(t*d/0.0042)**1.1)*np.exp(-d*(3.6+1.8*r.random()))
    o+=(st*0.55)[...,None]*rgb("#fff0d8")
    for k,R,c,p in ghosts: # reflections between the glass surfaces lie on the line through the middle of the picture
        disc(o,W/2+(sx-W/2)*k,H/2+(sy-H/2)*k,R,c,p,6,0.4,0.6)
    ring=np.exp(-((d-0.46)/0.012)**2)*np.clip(0.55+0.45*np.cos(a-math.atan2(H/2-sy,W/2-sx)),0,1)
    for i,c in enumerate(("#ff6a4a","#66ff88","#5a8cff")): o+=(np.exp(-((d-0.47+0.012*i)/0.013)**2)*np.clip(np.cos(a-math.atan2(H/2-sy,W/2-sx)),0,1)**2*0.045)[...,None]*rgb(c)
    return light(G(o,(1.2,1.2,0)),seed)
def anamorphic():
    o=np.zeros((H,W,3),np.float32)
    for sx,sy,p,c in((640,560,1.0,"#5aa0ff"),(1430,610,0.6,"#62b4ff"),(1130,585,0.22,"#7cc0ff")):
        x,y=np.abs(X-sx)/W,np.abs(Y-sy); o+=(p*np.exp(-x*4.2)*(np.exp(-(y/2.2)**1.4)*0.85+np.exp(-(y/11)**1.2)*0.20))[...,None]*rgb(c); d2=((X-sx)/1.0)**2+((Y-sy)/1.9)**2; o+=(p*90/(d2+60))[...,None]*rgb("#f3f8ff")+(p*np.exp(-np.sqrt(d2)/120)*0.18)[...,None]*rgb(c)
    return light(o,4)
# ---------- rays ----------
def rays(sx,sy,a0,spread,seed,bars=None,col="#ffe2ae",p=0.75,fall=1.5):
    x,y=X-sx*W,Y-sy*H; a=np.degrees(np.arctan2(y,x)); d=np.hypot(x,y)/W; t=(a-a0)/spread
    if bars: m=sum(smooth(c-w/2-0.05*(0.3+d),c-w/2+0.05*(0.3+d),t)*(1-smooth(c+w/2-0.05*(0.3+d),c+w/2+0.05*(0.3+d),t)) for c,w in bars)
    else:
        r=np.random.default_rng(seed); g=0.35*np.clip(G(r.normal(0,1,2400),16)*9,0,None)+np.clip(G(r.normal(0,1,2400),44)*16,0,None)+0.12; m=np.interp(t,np.linspace(-1,1,2400),g/g.max())*np.clip(1-np.abs(t)**3,0,1)
    m=m*np.exp(-d*fall)*(0.55+0.75*noise(seed+5,4,4))*smooth(0,0.12,d+0.06); return light(m[...,None]*rgb(col)*p,seed)
# ---------- particles ----------
def motes(seed=3,n=420):
    r=np.random.default_rng(seed); o=np.zeros((H,W,3),np.float32); beam=smooth(0.0,0.75,1-np.abs((U*0.62+V*0.78)-0.05))
    for _ in range(n):
        x,y=r.uniform(0,W),r.uniform(0,H); R=0.9*math.exp(abs(r.normal(0,1.05))); b=beam[int(y),int(x)]
        if R<24 and b>0.02: disc(o,x,y,max(R,1.1),"#ffe9c6",b*min(1.6,5.5/(R**1.15))*r.uniform(0.35,1),0,ring=0.2)
    return light(G(o,(0.7,0.7,0)),seed)
def haze(seed=6): n=noise(seed,3,5,0.6); n2=noise(seed+1,6,5,0.5); return light(((0.25+0.9*n*n2*1.6)*smooth(-0.75,0.95,V+0.35*(n-0.5))*0.34)[...,None]*rgb("#dfe8f2"),seed)
def streak(o,x,y,L,ang,w,p,col="#ffffff"): # one soft line with thin ends
    dx,dy=math.sin(ang),math.cos(ang); x0,x1=sorted((x,x+dx*L)); y0,y1=y,y+dy*L; m=int(3*w+2); xa,xb,ya,yb=max(0,int(x0)-m),min(W,int(x1)+m+1),max(0,int(y0)-m),min(H,int(y1)+m+1)
    if xa>=xb or ya>=yb: return
    px,py=X[ya:yb,xa:xb]-x,Y[ya:yb,xa:xb]-y; t=(px*dx+py*dy)/L; e=np.abs(px*dy-py*dx); o[ya:yb,xa:xb]+=(np.exp(-(e/w)**2)*np.clip(np.sin(np.clip(t,0,1)*math.pi),0,1)**0.5*p)[...,None]*rgb(col)
def rain(seed=8):
    r=np.random.default_rng(seed); o=np.zeros((H,W,3),np.float32)
    for n,L,w,p in((1500,46,0.65,0.10),(420,105,1.0,0.13),(60,250,2.4,0.085)):
        for _ in range(n): streak(o,r.uniform(-60,W),r.uniform(-200,H),L*r.uniform(0.6,1.4),0.10+r.normal(0,0.012),w,p*r.uniform(0.4,1.3),"#dfeaf5")
    return light(o,seed)
def snow(seed=12):
    r=np.random.default_rng(seed); o=np.zeros((H,W,3),np.float32)
    for n,R,p in((1500,1.5,0.75),(330,4.2,0.42),(70,13,0.15),(16,36,0.055)):
        for _ in range(n): disc(o,r.uniform(0,W),r.uniform(0,H),R*r.uniform(0.6,1.5),"#eef4fb",p*r.uniform(0.35,1.2),0,ring=0.05)
    return light(G(o,(0.9,0.9,0)),seed)
def specks(seed=5): # dust and hairs on a scanned negative print as white
    r=np.random.default_rng(seed); o=np.zeros((H,W),np.float32)
    for _ in range(520): x,y=r.integers(4,W-4),r.integers(4,H-4); s=1+int(abs(r.normal(0,1.1))); o[y:y+s,x:x+1+int(abs(r.normal(0,1.3)))]=r.uniform(0.25,1)
    for _ in range(15):
        x,y,a,c=r.uniform(0,W),r.uniform(0,H),r.uniform(0,6.3),r.normal(0,0.035)
        for _ in range(int(r.uniform(40,190))):
            x+=math.cos(a); y+=math.sin(a); a+=c+r.normal(0,0.05)
            if 1<x<W-2 and 1<y<H-2: o[int(y),int(x)]=max(o[int(y),int(x)],0.6)
    return light(np.repeat((G(o,0.6)*1.7)[...,None],3,2),seed)
def scratches(seed=7):
    r=np.random.default_rng(seed); o=np.zeros((H,W),np.float32)
    for _ in range(26):
        x=r.uniform(0,W); y0=r.uniform(-0.4,0.8)*H; L=r.uniform(0.15,1.3)*H; ys=np.arange(max(0,int(y0)),min(H,int(y0+L)))
        if len(ys)<9: continue
        xs=x+np.cumsum(r.normal(0,0.05,len(ys)))+r.normal(0,0.004)*(ys-ys[0]); k=np.clip(xs.astype(int),0,W-1); o[ys,k]+=r.uniform(0.12,0.65)*np.clip(G(r.normal(0.6,0.9,len(ys)),6)*1.6,0,1)
    return light(np.repeat((G(o,(1.2,0.55))*1.5)[...,None],3,2),seed)
# ---------- vignettes: white, blend "multiply" ----------
def vignette(power,strength,cx=0.0,cy=0.0):
    d=np.hypot(U/1.5-cx,V-cy)/math.sqrt(2)*1.0; m=1-strength*smooth(0.12,1.02,d)**power; a=srgb(np.clip(m,0,1))*255+np.random.default_rng(2).normal(0,0.7,(H,W)); return np.repeat(np.clip(a,0,255).round().astype(np.uint8)[...,None],3,2)
def cos4(): # natural fall-off of a 24 mm lens on full frame: cos^4 of the angle, times barrel shading in the corners
    r=np.hypot((X-W/2),(Y-H/2))*36/W; m=np.cos(np.arctan(r/24))**4*(1-0.35*smooth(15,23,r)); a=srgb(m)*255+np.random.default_rng(3).normal(0,0.7,(H,W)); return np.repeat(np.clip(a,0,255).round().astype(np.uint8)[...,None],3,2)
WARM=["#ffb35c","#ffd08a","#ff8a4a","#ffe3b8"]; CITY=["#ffb35c","#ff5a4a","#6fd0ff","#ffe3b8","#6affc0","#ff7ac0"]; COOL=["#7fc4ff","#a8dcff","#d6f0ff","#8fa8ff"]
JOBS={ # name: (title, blend mode, suggested strength, function)
"grain-fine":("Film grain, fine (ISO 100 look)","overlay",0.5,lambda:grain(1,0.62,0.11)),
"grain-coarse":("Film grain, coarse (ISO 3200 look)","overlay",0.4,lambda:grain(2,1.15,0.20)),
"grain-colour":("Film grain, colour negative","overlay",0.5,lambda:grain(3,0.85,0.14,0.55)),
"leak-amber":("Light leak, amber edge","screen",0.8,lambda:leak(11,[(-1.62,0.12,0.42,"#ff7a1f",1.3),(-1.5,0.12,0.16,"#ffd36a",0.9)])),
"leak-red":("Light leak, red band","screen",0.8,lambda:leak(23,[(1.12,-0.2,0.30,"#ff2a12",1.0),(1.22,-0.2,0.10,"#ffb44a",0.8)])),
"leak-dusk":("Light leak, rose and violet","screen",0.7,lambda:leak(37,[(-0.7,1.05,0.55,"#ff4f7a",0.55),(1.3,0.7,0.5,"#6a4bff",0.45)])),
"bokeh-warm":("Bokeh, warm lights","screen",0.8,lambda:bokeh(5,64,WARM,62,0.45,0)),
"bokeh-city":("Bokeh, city street at night","screen",0.8,lambda:bokeh(8,130,CITY,34,0.45,7,(0.52,0.13),0.75)),
"bokeh-cool":("Bokeh, cool and large","screen",0.7,lambda:bokeh(14,26,COOL,140,0.35,9,None,0.22)),
"flare-sun":("Lens flare, sun in the corner","screen",0.8,lambda:flare(400,260,[(0.55,26,"#ffb060",0.10),(0.25,60,"#6affb0",0.035),(-0.25,38,"#ff7a5a",0.06),(-0.55,110,"#7a9cff",0.028),(-0.95,170,"#ffb878",0.022),(-0.7,18,"#c0ff90",0.12)])),
"flare-anamorphic":("Lens flare, blue streaks of a cinema lens","screen",0.8,anamorphic),
"rays-window":("Sun rays through a window","screen",0.8,lambda:rays(-0.22,-0.42,38,17,3,[(-0.72,0.26),(-0.36,0.26),(0.0,0.26),(0.36,0.26),(0.72,0.26)])),
"rays-canopy":("Sun rays through leaves","screen",0.8,lambda:rays(0.62,-0.35,98,46,9,None,"#fff0c4",1.15,1.2)),
"motes":("Dust in a sunbeam","screen",0.8,motes),"haze":("Ground haze","screen",0.8,haze),"rain":("Rain","screen",0.8,rain),"snow":("Falling snow","screen",0.9,snow),
"film-dust":("Dust and hairs on a negative","screen",0.8,specks),"film-scratches":("Scratches on a negative","screen",0.6,scratches),
"vignette-soft":("Vignette, soft","multiply",1.0,lambda:vignette(1.2,0.72)),"vignette-off-centre":("Vignette, light from the upper left","multiply",1.0,lambda:vignette(1.0,0.85,-0.38,-0.36)),
"vignette-24mm":("Natural fall-off of a 24 mm lens","multiply",1.0,cos4)}
if __name__=="__main__":
    out=sys.argv[1]; pre=tuple(sys.argv[2:]); os.makedirs(out,exist_ok=True)
    for k,(t,mode,s,fn) in JOBS.items():
        if pre and not k.startswith(pre): continue
        Image.fromarray(fn()).save(f"{out}/{k}.jpg",quality=92,subsampling=0,optimize=True); print(k,os.path.getsize(f"{out}/{k}.jpg")//1024,"KB",flush=True)
