"""Original hip-hop design elements, backdrops and compositions in one shared palette (deterministic).
Fonts are fetched from Google Fonts (OFL / Apache) into a cache; they are not committed.
usage: hh_kit.py fontcache_dir"""
import sys, os, re, json, math, random, zlib, requests, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
ROOT="/home/user/material_library"; K=ROOT+"/assets/hiphop_kit"; FC=sys.argv[1]; os.makedirs(FC,exist_ok=True)
INK=(16,16,20); PAPER=(242,239,230); LIME=(200,243,29); MAGENTA=(255,46,136); CYAN=(18,200,245); ORANGE=(255,106,19); VIOLET=(122,60,240)
PAL={"lime":LIME,"magenta":MAGENTA,"cyan":CYAN,"orange":ORANGE,"violet":VIOLET}
FONTS={"marker":"Permanent+Marker","spray":"Rubik+Spray+Paint","wet":"Rubik+Wet+Paint","tag":"Sedgwick+Ave+Display","block":"Bungee","poster":"Anton"}
def font(k,size):
    p=f"{FC}/{k}.ttf"
    if not os.path.exists(p):
        css=requests.get("https://fonts.googleapis.com/css2?family="+FONTS[k],timeout=60).text
        open(p,"wb").write(requests.get(re.search(r"url\((https://[^)]+\.ttf)\)",css).group(1),timeout=60).content)
    return ImageFont.truetype(p,size)
index=[]
def rng(name): 
    s=zlib.crc32(name.encode()); return random.Random(s), np.random.default_rng(s)
def save(img,folder,name,subject,features,tags,use,trim=True):
    d=f"{K}/{folder}"; os.makedirs(d,exist_ok=True)
    if trim and img.mode=="RGBA":
        b=img.getchannel("A").point(lambda v:255 if v>6 else 0).getbbox()
        if b: img=img.crop(b)
    ext="jpg" if img.mode=="RGB" else "webp"
    img.save(f"{d}/{name}.{ext}",quality=90)
    index.append(dict(file=f"{folder}/{name}.{ext}",category=folder,subject=subject,features=features,tags=tags,use=use,width=img.width,height=img.height,
        origin="generated",license="Original work made for this library; no third-party image content",source=""))
# ---------- primitives ----------
def blur(a,r): return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),np.float32)/255
def noise(w,h,cell,g):
    small=g.random((max(2,h//cell+2),max(2,w//cell+2))).astype(np.float32)
    return np.asarray(Image.fromarray((small*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),np.float32)/255
def spray(mask,g,over=14,amount=0.55):
    """mask: L image -> alpha array with soft edge and overspray speckle."""
    m=np.asarray(mask,np.float32)/255; core=blur(m,1.4); halo=blur(m,over)
    dots=(g.random(m.shape)<halo*amount*0.35).astype(np.float32)
    dots=np.maximum(dots,blur((g.random(m.shape)<halo*0.012).astype(np.float32),1.2)*3)
    grain=0.9+0.1*g.random(m.shape)
    return np.clip(np.maximum(core*grain,np.clip(dots,0,1)*0.85*(1-core)),0,1)
def layer(alpha,col):
    a=(alpha*255).astype(np.uint8); im=Image.new("RGBA",(a.shape[1],a.shape[0]),col+(0,)); im.putalpha(Image.fromarray(a)); return im
def drips(d,r,pts,n,length,width):
    for _ in range(n):
        x,y=r.choice(pts); L=r.uniform(*length); w=r.uniform(*width)
        d.polygon([(x-w,y-6),(x+w,y-6),(x+w*0.55,y+L),(x-w*0.55,y+L)],fill=255)
        d.ellipse([x-w*0.95,y+L-w,x+w*0.95,y+L+w*1.2],fill=255)
# ---------- shapes ----------
def splat(name,col):
    r,g=rng(name); S=900; m=Image.new("L",(S,S),0); d=ImageDraw.Draw(m); c=S/2
    pts=[]
    for i in range(72):
        t=i/72*math.tau; rad=170*(1+0.22*r.random()+(0.5*r.random() if r.random()<0.14 else 0))
        pts.append((c+math.cos(t)*rad,c+math.sin(t)*rad*0.92))
    d.polygon(pts,fill=255)
    for _ in range(r.randint(40,70)):
        t=r.random()*math.tau; dist=r.uniform(200,390); s=max(3,(420-dist)*r.uniform(0.03,0.13))
        x,y=c+math.cos(t)*dist,c+math.sin(t)*dist; d.ellipse([x-s,y-s,x+s,y+s],fill=255)
        if r.random()<0.35: d.line([(c+math.cos(t)*150,c+math.sin(t)*150),(x,y)],fill=255,width=int(max(2,s*0.6)))
    drips(d,r,[p for p in pts if p[1]>c+110],r.randint(3,7),(40,190),(6,13))
    return layer(spray(m,g,18,0.4),col)
def dripbar(name,col):
    r,g=rng(name); W,H=1600,500; m=Image.new("L",(W,H),0); d=ImageDraw.Draw(m)
    top=[(x,60+r.uniform(-14,14)) for x in range(60,1560,60)]; bot=[(x,150+r.uniform(-22,30)) for x in range(1540,40,-60)]
    d.polygon(top+bot,fill=255); drips(d,r,bot,r.randint(14,24),(30,280),(7,19))
    return layer(spray(m,g,16,0.45),col)
def stroke(kind,name,col):
    r,g=rng(name); W,H=1400,520; m=Image.new("L",(W,H),0); d=ImageDraw.Draw(m)
    def path(pts,w):
        for i in range(len(pts)-1):
            (x0,y0),(x1,y1)=pts[i],pts[i+1]; n=int(math.hypot(x1-x0,y1-y0)/4)+1
            for k in range(n):
                u=(i+k/n)/(len(pts)-1); s=w*(0.45+0.55*math.sin(math.pi*min(1,u*0.9+0.05)))
                x,y=x0+(x1-x0)*k/n,y0+(y1-y0)*k/n; d.ellipse([x-s,y-s,x+s,y+s],fill=255)
    if kind=="underline": path([(120+i*29,300-60*math.sin(i/40*math.pi)+r.uniform(-4,4)) for i in range(41)],26)
    if kind=="zigzag": path([(140+i*140,170 if i%2 else 360) for i in range(9)],22)
    if kind=="loop": path([(700+560*math.cos(t/60*math.tau*1.12),260+170*math.sin(t/60*math.tau*1.12)+r.uniform(-4,4)) for t in range(61)],16)
    if kind=="wave": path([(120+i*19,260+90*math.sin(i/9)) for i in range(62)],24)
    if kind=="slash":
        for k in range(3): path([(250+k*260,420),(520+k*260,90+r.uniform(-20,20))],36)
    ys,xs=np.nonzero(np.asarray(m)); low=[(int(xs[i]),int(ys[i])) for i in range(0,len(xs),97) if ys[i]>250]
    if low: drips(d,r,low,4,(20,90),(4,8))
    return layer(spray(m,g,15,0.6),col)
ICON={
 "crown":[(100,620),(70,220),(260,400),(400,120),(540,400),(730,220),(700,620)],
 "star":[(400+(330 if i%2==0 else 140)*math.cos(-math.pi/2+i*math.pi/5),420+(330 if i%2==0 else 140)*math.sin(-math.pi/2+i*math.pi/5)) for i in range(10)],
 "bolt":[(440,60),(170,440),(370,440),(270,760),(650,330),(440,330),(590,60)],
 "arrow":[(60,320),(470,320),(470,170),(750,410),(470,650),(470,500),(60,500)],
 "heart":[(400+20*16*math.sin(t/80*math.tau)**3,380-20*(13*math.cos(t/80*math.tau)-5*math.cos(2*t/80*math.tau)-2*math.cos(3*t/80*math.tau)-math.cos(4*t/80*math.tau))) for t in range(80)],
 "bubble":[(400+340*math.cos(t/60*math.tau),340+250*math.sin(t/60*math.tau)) if not 17<=t<=22 else {17:(330,585),18:(270,640),19:(160,760),20:(210,620),21:(190,540),22:(150,520)}[t] for t in range(60)],
 "burst":[(400+(370 if i%2==0 else 240)*math.cos(i*math.pi/14),400+(370 if i%2==0 else 240)*math.sin(i*math.pi/14)) for i in range(28)],
 "diamond":[(180,220),(620,220),(740,380),(400,740),(60,380)],
 "cross":[(160,70),(400,310),(640,70),(730,160),(490,400),(730,640),(640,730),(400,490),(160,730),(70,640),(310,400),(70,160)]}
def icon(kind,name,col):
    r,g=rng(name); S=900; off=50
    pts=[(x+off+r.uniform(-7,7),y+off+r.uniform(-7,7)) for x,y in ICON[kind]]
    m=Image.new("L",(S,S),0); d=ImageDraw.Draw(m); d.polygon(pts,fill=255)
    drips(d,r,[p for p in pts if p[1]>500] or pts,3,(40,120),(7,12))
    fat=m.filter(ImageFilter.MaxFilter(31))
    shadow=Image.new("L",(S,S),0); shadow.paste(fat,(22,26))
    out=layer(np.asarray(shadow,np.float32)/255*0.5,(0,0,0)); out.alpha_composite(layer(blur(np.asarray(fat,np.float32)/255,1.2),INK))
    out.alpha_composite(layer(spray(m,g,6,0.2),col))
    hi=Image.new("L",(S,S),0); ImageDraw.Draw(hi).line([(pts[i][0]*0.86+450*0.14,pts[i][1]*0.86+450*0.14) for i in range(len(pts)//2+1)],fill=255,width=13,joint="curve")
    hi=ImageChops.multiply(hi,m); out.alpha_composite(layer(blur(np.asarray(hi,np.float32)/255,1.5)*0.85,(255,255,255)))
    return out
def textmask(text,fk,size,pad,strokew=0):
    f=font(fk,size); l,t,r,b=f.getbbox(text,stroke_width=strokew)
    m=Image.new("L",(r-l+pad*2,b-t+pad*2),0); ImageDraw.Draw(m).text((pad-l,pad-t),text,font=f,fill=255,stroke_width=strokew,stroke_fill=255); return m
def tag(text,style,name,col):
    r,g=rng(name)
    if style=="spray":
        m=textmask(text,"tag",300,90); ys,xs=np.nonzero(np.asarray(m))
        d=ImageDraw.Draw(m); drips(d,r,[(int(xs[i]),int(ys[i])) for i in range(0,len(xs),211) if ys[i]>m.height*0.55],5,(20,80),(3,7))
        return layer(spray(m,g,13,0.5),col).rotate(r.uniform(-6,6),Image.BICUBIC,expand=True)
    core=textmask(text,"block",230,100); fat=textmask(text,"block",230,100,18).resize(core.size) if False else core.filter(ImageFilter.MaxFilter(25))
    wide=fat.filter(ImageFilter.MaxFilter(17))
    ex=Image.new("L",core.size,0)
    for k in range(1,29,2): ex=ImageChops.lighter(ex,ImageChops.offset(wide,k,k))
    out=layer(np.asarray(ex,np.float32)/255,INK); out.alpha_composite(layer(blur(np.asarray(wide,np.float32)/255,1),PAPER)); out.alpha_composite(layer(blur(np.asarray(fat,np.float32)/255,1),INK))
    h=core.height; grad=np.linspace(0,1,h,dtype=np.float32)[:,None,None]
    c2=np.array([MAGENTA if col!=MAGENTA else VIOLET],np.float32)
    rgb=np.array(col,np.float32)*(1-grad)+c2[0]*grad
    fill=Image.fromarray(np.repeat(rgb,core.width,axis=1).astype(np.uint8)).convert("RGBA"); fill.putalpha(core); out.alpha_composite(fill)
    dots=Image.new("L",core.size,0); dd=ImageDraw.Draw(dots)
    for y in range(0,h//2+40,16):
        for x in range((y//16%2)*8,core.width,16): s=max(0,4.2*(1-y/(h/2+40))); dd.ellipse([x-s,y-s,x+s,y+s],fill=170)
    out.alpha_composite(layer(np.asarray(ImageChops.multiply(dots,core),np.float32)/255,(255,255,255)))
    return out.rotate(r.uniform(-4,4),Image.BICUBIC,expand=True)
def torn(name,w,h,col,text=None,tcol=INK,alpha=1.0):
    r,g=rng(name); m=Image.new("L",(w+80,h+80),0); d=ImageDraw.Draw(m)
    left=[(40+r.uniform(-16,16),40+h*i/14) for i in range(15)]; right=[(40+w+r.uniform(-16,16),40+h*i/14) for i in range(14,-1,-1)]
    d.polygon([left[0]]+[(40+w*i/20,40+r.uniform(-3,3)) for i in range(1,20)]+right[::-1]+[(40+w*i/20,40+h+r.uniform(-3,3)) for i in range(19,0,-1)]+left[::-1],fill=255)
    a=np.asarray(m,np.float32)/255
    tex=0.9+0.1*noise(w+80,h+80,3,g)+0.06*(noise(w+80,h+80,40,g)-0.5)
    rgb=np.clip(np.array(col,np.float32)*tex[...,None],0,255)
    out=Image.fromarray(rgb.astype(np.uint8)).convert("RGBA"); out.putalpha(Image.fromarray((a*255*alpha).astype(np.uint8)))
    if text:
        f=font("poster",int(h*0.66)); d2=ImageDraw.Draw(out)
        while d2.textlength(text,font=f)>w*0.86: f=font("poster",f.size-4)
        d2.text((out.width/2,out.height/2),text,font=f,fill=tcol+(255,),anchor="mm")
    sh=layer(blur(a,9)*0.4,(0,0,0)); base=Image.new("RGBA",(w+100,h+100),(0,0,0,0)); base.alpha_composite(sh,(10,14)); base.alpha_composite(out,(0,0)); return base
# ---------- rendered props ----------
def vinyl(name,col,title):
    r,g=rng(name); S=1000; c=S/2
    y,x=np.mgrid[0:S,0:S].astype(np.float32); rad=np.hypot(x-c,y-c); ang=np.arctan2(y-c,x-c)
    base=np.full((S,S),17,np.float32)+ (g.random(S)[np.clip(rad,0,S-1).astype(int)]*13)
    for gap in (300,362,420): base[np.abs(rad-gap)<2.2]=9
    sheen=(np.abs(np.cos(ang-0.75))**14*62+np.abs(np.cos(ang+0.55))**30*30)*np.clip((rad-190)/60,0,1)
    v=np.clip(base+sheen,0,255); rgb=np.stack([v,v,v*1.04],-1)
    rgb[rad<176]=col; rgb[(rad>160)&(rad<166)]=INK; rgb[rad<13]=(205,205,200)
    a=np.clip(478-rad,0,1); rgb[(rad>470)&(rad<478)]=(52,52,58)
    im=Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).convert("RGBA"); d=ImageDraw.Draw(im)
    d.text((c,c-78),title,font=font("block",44 if len(title)<9 else 30),fill=INK,anchor="mm"); d.text((c,c+72),"33⅓ RPM  ·  SIDE A",font=font("poster",30),fill=INK,anchor="mm")
    d.ellipse([c-14,c-14,c+14,c+14],fill=(12,12,14,255)); im.putalpha(Image.fromarray((a*255).astype(np.uint8))); return im
def spraycan(name,col,word):
    r,g=rng(name); W,H=520,1100
    x=np.linspace(-1,1,320,dtype=np.float32)
    shade=np.clip(0.30+0.78*np.sqrt(np.clip(1-((x+0.22)*0.86)**2,0,1)),0,1.1); spec=np.exp(-((x+0.42)/0.07)**2)*0.9+np.exp(-((x-0.62)/0.05)**2)*0.3
    def cyl(colr,h):
        rgb=np.clip(np.array(colr,np.float32)[None,:]*shade[:,None]+255*spec[:,None],0,255)
        return Image.fromarray(np.repeat(rgb[None],h,0).astype(np.uint8)).convert("RGBA")
    def rounded(im,rad):
        m=Image.new("L",im.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,im.width-1,im.height-1],rad,fill=255); im.putalpha(m); return im
    out=Image.new("RGBA",(W,H),(0,0,0,0))
    out.alpha_composite(rounded(cyl((190,192,198),740),34),(100,285))
    lab=cyl(col,520); out.alpha_composite(lab,(100,385))
    txt=Image.new("RGBA",(320,520),(0,0,0,0)); d=ImageDraw.Draw(txt)
    f=font("marker",110)
    t=Image.new("RGBA",(520,160),(0,0,0,0)); ImageDraw.Draw(t).text((260,80),word,font=f,fill=INK+(255,),anchor="mm"); t=t.rotate(90,expand=True)
    txt.alpha_composite(t,(80,0)); d.rectangle([20,40,34,480],fill=PAPER+(235,)); d.text((276,490),"400 ml",font=font("poster",30),fill=INK,anchor="mm")
    out.alpha_composite(txt,(100,385))
    dome=cyl((200,202,208),110); m=Image.new("L",(320,110),0); ImageDraw.Draw(m).pieslice([0,0,319,219],180,360,fill=255); dome.putalpha(m); out.alpha_composite(dome,(100,190))
    d=ImageDraw.Draw(out)
    for yy,hh in ((283,16),(1004,24)): out.alpha_composite(rounded(cyl((168,170,178),hh),7).resize((332,hh)),(94,yy))
    stem=cyl((150,152,160),60).resize((86,60)); out.alpha_composite(stem,(217,146))
    cap=rounded(cyl(col,82).resize((124,82)),16); out.alpha_composite(cap,(198,74))
    d=ImageDraw.Draw(out); d.ellipse([214,100,238,124],fill=INK+(255,))
    return out
def cassette(name,col,title):
    W,H=1100,720; out=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(out)
    d.rounded_rectangle([30,40,1074,696],40,fill=(0,0,0,110)); out=out.filter(ImageFilter.GaussianBlur(10)); d=ImageDraw.Draw(out)
    d.rounded_rectangle([20,20,1060,672],40,fill=(34,34,40,255),outline=(84,84,94,255),width=5)
    d.rounded_rectangle([80,70,1000,500],26,fill=PAPER+(255,)); d.rectangle([80,150,1000,440],fill=col+(255,))
    for i,c2 in enumerate((INK,PAPER,INK)): d.rectangle([80,382+i*18,1000,392+i*18],fill=c2+(255,))
    d.text((540,110),title,font=font("marker",58),fill=INK,anchor="mm"); d.text((124,110),"A",font=font("block",50),fill=INK,anchor="mm")
    d.rounded_rectangle([250,200,830,360],80,fill=(20,20,24,255),outline=PAPER+(255,),width=6)
    for cx in (340,740):
        d.ellipse([cx-62,218,cx+62,342],fill=PAPER+(255,)); d.ellipse([cx-34,246,cx+34,314],fill=(20,20,24,255))
        for k in range(6):
            t=k*math.tau/6; d.line([(cx+math.cos(t)*18,280+math.sin(t)*18),(cx+math.cos(t)*36,280+math.sin(t)*36)],fill=PAPER+(255,),width=11)
    d.rectangle([450,240,630,320],fill=(70,48,40,255),outline=(110,110,118,255),width=4)
    d.polygon([(230,672),(290,530),(790,530),(850,672)],fill=(26,26,31,255),outline=(84,84,94,255))
    for x0 in (330,440,640,750): d.ellipse([x0-20,590,x0+20,630],fill=(8,8,10,255))
    for x0,y0 in ((55,55),(1025,55),(55,637),(1025,637),(540,560)): d.ellipse([x0-13,y0-13,x0+13,y0+13],fill=(150,150,158,255)); d.line([(x0-8,y0),(x0+8,y0)],fill=INK,width=4)
    return out
# ---------- backdrops ----------
def brick(name,col,w=1920,h=1080):
    r,g=rng(name); im=Image.new("RGB",(w,h),tuple(int(c*0.45) for c in col)); d=ImageDraw.Draw(im); bw,bh=190,72
    for j in range(h//bh+2):
        for i in range(-1,w//bw+2):
            x=i*bw+(j%2)*bw//2; y=j*bh; k=r.uniform(0.72,1.14)
            d.rounded_rectangle([x+6,y+6,x+bw-4,y+bh-4],6,fill=tuple(min(255,int(c*k)) for c in col))
    a=np.asarray(im,np.float32); tex=0.72+0.34*noise(w,h,3,g)+0.3*(noise(w,h,90,g)-0.5)
    return Image.fromarray(np.clip(a*tex[...,None]*vignette(w,h),0,255).astype(np.uint8))
def vignette(w,h):
    y,x=np.mgrid[0:h,0:w].astype(np.float32); return (1-0.45*np.clip((((x-w/2)/(w/2))**2+((y-h/2)/(h/2))**2)/2,0,1))[...,None]
def concrete(name,col,w=1920,h=1080):
    r,g=rng(name)
    tex=1+0.22*(noise(w,h,260,g)-0.5)+0.16*(noise(w,h,40,g)-0.5)+0.14*(noise(w,h,4,g)-0.5)
    tex=np.where(g.random((h,w))<0.004,tex*0.72,tex)
    return Image.fromarray(np.clip(np.array(col,np.float32)*tex[...,None]*vignette(w,h),0,255).astype(np.uint8))
def spraywall(name,c1,c2,w=1920,h=1080):
    r,g=rng(name); base=concrete(name,(40,40,46),w,h).convert("RGBA")
    for col,cx in ((c1,0.2),(c2,0.82),(c1,0.6)):
        m=Image.new("L",(w,h),0); d=ImageDraw.Draw(m)
        for _ in range(7):
            x=w*cx+r.uniform(-260,260); y=r.uniform(0,h); s=r.uniform(90,240); d.ellipse([x-s,y-s,x+s,y+s],fill=int(r.uniform(120,220)))
        m=m.filter(ImageFilter.GaussianBlur(120)); al=np.asarray(m,np.float32)/255
        al=np.clip(al*(0.75+0.5*g.random(al.shape))+(g.random(al.shape)<al*0.05),0,1)
        base.alpha_composite(layer(al,col))
    return base.convert("RGB")
def halftone_bg(name,bg,dot,w=1920,h=1080):
    r,g=rng(name); S=2; im=Image.new("RGB",(w*S,h*S),bg); d=ImageDraw.Draw(im); step=34*S
    for j,y in enumerate(range(0,h*S+step,step//2)):
        for x in range((j%2)*step//2,w*S+step,step):
            t=max(0,min(1,(x/(w*S)*0.7+y/(h*S)*0.6-0.25))); s=step*0.42*t
            if s>1: d.ellipse([x-s,y-s,x+s,y+s],fill=dot)
    a=np.asarray(im.resize((w,h),Image.LANCZOS),np.float32)*(0.95+0.1*noise(w,h,3,g))[...,None]
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
# ---------- build ----------
BG="story and slide backgrounds, login screens"; OV="overlay on photos, posters and slides"
def build():
    for i in range(6):
        for cn,c in PAL.items(): save(splat(f"splat{i}",c),"splats",f"splat_{i+1}_{cn}",f"{cn} paint splat {i+1}","Spray splat with flying dots and drips",["splat","spray",cn],OV)
    for i in range(4):
        for cn,c in PAL.items(): save(dripbar(f"drip{i}",c),"drips",f"drip_{i+1}_{cn}",f"{cn} dripping paint band {i+1}","Horizontal paint band with long drips",["drip","spray",cn],"headers, section dividers, top edges")
    for kind in ("underline","zigzag","loop","wave","slash"):
        for cn,c in PAL.items(): save(stroke(kind,"s"+kind,c),"strokes",f"{kind}_{cn}",f"{cn} spray {kind}","Spray-can stroke with overspray",["stroke",kind,cn],"underline or circle headings and buttons")
    for kind in ICON:
        for cn in ("lime","magenta","cyan","orange"): save(icon(kind,"i"+kind,PAL[cn]),"icons",f"{kind}_{cn}",f"{cn} street {kind}","Thick ink outline, spray fill, drips and highlight",["icon",kind,cn],"bullets, badges, stickers")
    words=["BEAT","FLOW","CREW","CYPHER","BREAK","MIC CHECK","RESPECT","UNITY","CREATE","NEXT UP","ONE LOVE","REMIX"]
    cols=list(PAL.items())
    for i,w in enumerate(words):
        slug=w.lower().replace(" ","_")
        cn,c=cols[i%5]; save(tag(w,"spray","tg"+w,c),"tags",f"tag_{slug}_{cn}",f"{w} spray tag","Handstyle lettering with overspray and drips",["tag","lettering",slug,cn],"headlines and overlays on dark backgrounds")
        cn,c=cols[(i+2)%5]; save(tag(w,"throwup","tu"+w,c),"tags",f"throwup_{slug}_{cn}",f"{w} block piece","Gradient block letters with outline, extrusion and halftone",["throwup","lettering",slug,cn],"hero headlines")
    labels=["LIVE ON STAGE","OPEN CYPHER","BLOCK PARTY","NEW DROP","THE CREW","ALL ELEMENTS","SIDE A","FRESH"]
    for i,t in enumerate(labels):
        col=[PAPER,LIME,MAGENTA,CYAN,ORANGE,PAPER,LIME,CYAN][i]
        save(torn("l"+t,760,170,col,t),"labels",f"label_{t.lower().replace(' ','_')}",f"{t} torn-paper label","Torn paper strip with condensed lettering",["label","paper","typography"],"captions, buttons, lower thirds")
    for i,(cn,c) in enumerate([("kraft",(196,160,112)),("white",PAPER),("lime",LIME),("black",(30,30,34))]):
        save(torn("tp"+cn,620,130,c,alpha=0.86),"labels",f"tape_{cn}",f"{cn} tape strip","Semi-opaque tape with torn ends",["tape",cn],"hold stickers and photos on a layout")
    for i,(cn,c) in enumerate(cols):
        save(vinyl("v"+cn,c,["BREAKS","CYPHER","BLOCK PARTY","B-SIDE","REMIX"][i]),"props",f"vinyl_{cn}",f"Vinyl record with {cn} label","Rendered record with grooves and light sheen",["vinyl","dj",cn],"DJ and music themes; spin in animation")
    for i,(cn,c) in enumerate(cols+[("paper",PAPER)]):
        save(spraycan("c"+cn,c,["FLOW","BOLD","FRESH","LOUD","KING","WHITE"][i]),"props",f"spraycan_{cn}",f"{cn} spray can","Rendered aerosol can with metallic shading; invented label",["spray-can","graffiti",cn],"graffiti themes and art-making moments")
    for i,(cn,c) in enumerate(cols):
        save(cassette("k"+cn,c,["MIXTAPE VOL.1","BLOCK JAMS","CYPHER TAPE","NIGHT RIDE","BOOM BAP"][i]),"props",f"cassette_{cn}",f"{cn} mixtape cassette","Rendered compact cassette with handwritten label",["cassette","mixtape",cn],"playlists, chapter markers")
    B=[]
    def bg(im,n,subj,feat,tags): save(im,"backdrops",n,subj,feat,tags,BG); B.append(n)
    for n,c in (("brick_red",(150,66,48)),("brick_charcoal",(78,76,80)),("brick_white",(208,204,196))): bg(brick(n,c),n,n.replace("_"," ")+" wall","Brick wall with grime and vignette",["brick","wall"])
    for n,c in (("concrete_grey",(142,139,133)),("concrete_dark",(52,52,58)),("concrete_light",(204,201,193))): bg(concrete(n,c),n,n.replace("_"," ")+" wall","Mottled concrete with pits and vignette",["concrete","wall"])
    for a,b in (("magenta","violet"),("cyan","violet"),("lime","cyan"),("orange","magenta"),("violet","orange")): bg(spraywall("w"+a+b,PAL[a],PAL[b]),f"spraywall_{a}_{b}",f"{a} and {b} sprayed wall","Dark wall washed with two spray colours",["spray","gradient",a,b])
    for cn,c in cols: bg(halftone_bg("h"+cn,INK,c),f"halftone_{cn}",f"{cn} halftone field","Diagonal halftone dot gradient on ink black",["halftone","pattern",cn])
    compose()
def compose():
    cuts=json.load(open(K+"/.cutouts.json"))
    heroes=[c for c in cuts if c["score"]>=8]
    walls=sorted(f for f in os.listdir(K+"/backdrops") if re.match(r"(spraywall|halftone|concrete_dark|brick_charcoal|brick_red)",f))
    words=["BEAT","FLOW","CREW","CYPHER","BREAK","RESPECT","UNITY","CREATE","REMIX","NEXT UP"]
    subs=["LIVE ON STAGE","OPEN CYPHER","BLOCK PARTY","NEW DROP","THE CREW","ALL ELEMENTS","SIDE A","FRESH"]
    def fit(im,mw,mh):
        k=min(mw/im.width,mh/im.height); return im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.LANCZOS)
    cols=list(PAL.values())
    for i in range(30):
        portrait=i>=20; name=f"{'mobile' if portrait else 'screen'}_{i-19 if portrait else i+1:02d}"
        r,g=rng(name); W,H=(1080,1920) if portrait else (1920,1080)
        c=heroes[(i*3)%len(heroes)]; wall=Image.open(f"{K}/backdrops/{walls[(i*5)%len(walls)]}").convert("RGB")
        k=max(W/wall.width,H/wall.height); wall=wall.resize((int(wall.width*k)+1,int(wall.height*k)+1),Image.LANCZOS)
        im=wall.crop(((wall.width-W)//2,(wall.height-H)//2,(wall.width-W)//2+W,(wall.height-H)//2+H)).convert("RGBA")
        col=cols[i%5]; col2=cols[(i+2)%5]
        hx,hy=(W//2,int(H*0.56)) if portrait else (int(W*0.70),H//2)
        def put(x,cx,cy): im.alpha_composite(x,(int(cx-x.width/2),int(cy-x.height/2)))
        put(fit(splat(name+"a",col),1100,1100),hx,hy)
        cut=Image.open(f"{K}/stickers/{c['stem']}.webp").convert("RGBA")
        put(fit(cut,860 if portrait else 940,900 if portrait else 860).rotate(r.uniform(-7,7),Image.BICUBIC,expand=True),hx,hy)
        word=words[i%len(words)]
        t=fit(tag(word,"throwup" if i%2==0 else "spray",name+"t",PAPER if i%2 else col2),940 if portrait else 1000,320)
        put(t,W/2 if portrait else W*0.29,H*0.17 if portrait else H*0.30)
        lab=fit(torn(name+"l",760,170,PAPER if i%3 else LIME,subs[i%len(subs)]),520,150).rotate(r.uniform(-4,4),Image.BICUBIC,expand=True)
        put(lab,W/2 if portrait else W*0.25,H*0.85 if portrait else H*0.80)
        for j,(px,py) in enumerate([(0.10,0.34),(0.90,0.78)] if portrait else [(0.93,0.14),(0.50,0.86)]):
            kind=list(ICON)[(i+j*4)%len(ICON)]
            put(fit(icon(kind,name+str(j),cols[(i+j+3)%5]),150,150).rotate(r.uniform(-20,20),Image.BICUBIC,expand=True),W*px,H*py)
        save(im.convert("RGB"),"compositions",name,f"{word} {'mobile' if portrait else 'screen'} layout with {c['subject']}",
             "Backdrop, splat, die-cut object, lettering and label; "+("room for a form in the lower third" if portrait else "room for a form on the left"),
             ["composition","mobile" if portrait else "landscape",word.lower()],"login screens, event slides, story title cards")
        index[-1]["source"]=c["source"]; index[-1]["origin"]="composite"
        index[-1]["license"]="Original layout with a CC0 Smithsonian object photograph"
build()
json.dump(index,open(K+"/.generated.json","w"),indent=1)
import collections; print(len(index),dict(collections.Counter(x["category"] for x in index)))
