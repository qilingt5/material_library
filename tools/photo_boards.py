"""Mood boards from the photographs in assets/photo: five pictures, a palette measured from them, and how to get the look.
usage: python tools/photo_boards.py [NAME ... | demo]   writes assets/photo_kit/boards/<name>.jpg; 'demo' (run photo_kit.py first) shows overlays before and after"""
import glob, json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A=os.path.join(ROOT,"assets"); F=os.path.join(ROOT,"filters","fonts","playfair-display")
# name: title, one sentence, five Highsmith numbers (first is the large one), lighting set-up, overlays, filters
BOARDS={
"storm-light":("Storm light","Dark sky, lit ground. Expose for the bright strip and let the cloud stay heavy.",["37583","34156","35417","11993","33677"],"01-overcast","grain-fine, vignette-soft"),
"window-morning":("Window morning","Daylight from a window does the work. A lamp may warm it, not lead it.",["43334","16912","17492","41487","46696"],"02-window","rays-window, motes"),
"blue-hour":("Blue hour","Twenty minutes after sunset: sky and lamps are equally bright.",["14248","22872","41467","24286","13098"],"05-blue-hour-lamp","bokeh-city, grain-fine"),
"red-rock":("Red rock","Hard sun on warm stone. The shadow carries the shape.",["17626","21021","04237","12852","43958"],"03-midday-sun","leak-amber, vignette-off-centre"),
"fog":("Fog","No black, no white. Three greys and one dark shape.",["22117","25634","36316","20729","23650"],"01-overcast","haze, grain-fine"),
"rust-and-work":("Rust and work","Low light from one side on iron, leather and wood.",["05914","27542","27406","27111","36679"],"08-low-key","grain-coarse, film-dust"),
"harvest":("Harvest","Food in the place it comes from: field, barn, cellar, table.",["33304","41517","16613","23715","40677"],"04-golden-hour","leak-amber, grain-fine"),
}
W,H,M,G=2400,1500,80,20; PAPER=(244,241,234); INK=(28,27,25); SOFT=(104,100,92)
def font(n,s): return ImageFont.truetype(os.path.join(F,f"PlayfairDisplay-{n}.ttf"),s)
def fit(im,w,h):
    s=max(w/im.width,h/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS); x=(im.width-w)//2; y=int((im.height-h)*0.45); return im.crop((x,y,x+w,y+h))
def palette(ims,n=6,seed=3):
    """n colours that really occur: k-means in Lab for n-1 of them, then the strongest accent the others miss; ordered from dark to light"""
    lab=np.concatenate([np.asarray(i.resize((90,60)).convert("LAB")).reshape(-1,3) for i in ims]); q=lab.astype(np.float32); q[:,1:]=(q[:,1:]+128)%256-128; q[:,0]*=0.55 # Pillow stores a and b as signed bytes
    far=lambda c: ((q[:,None]-c[None])**2).sum(-1); r=np.random.default_rng(seed); c=q[r.integers(len(q))][None]
    while len(c)<n-1: d=far(c).min(1); c=np.vstack([c,q[r.choice(len(q),p=d/d.sum())]])
    for _ in range(25): k=far(c).argmin(1); c=np.array([q[k==i].mean(0) if (k==i).any() else c[i] for i in range(n-1)])
    near=[int(((q-x)**2).sum(1).argmin()) for x in c]; score=np.hypot(q[:,1],q[:,2])*np.clip(np.sqrt(far(c).min(1))/25,0,1); near.append(int(np.argsort(score)[-max(4,len(q)//400)]))
    return [Image.fromarray(lab[i][None,None],"LAB").convert("RGB").getpixel((0,0)) for i in sorted(near,key=lambda i:lab[i][0])]
def board(name):
    title,line,nos,light,over=BOARDS[name]; files=[]
    for n in nos: files.append(glob.glob(f"{A}/photo/*/*_{n}.jpg")[0])
    ims=[Image.open(f).convert("RGB") for f in files]; cv=Image.new("RGB",(W,H),PAPER); d=ImageDraw.Draw(cv); big=(1340,894); sm=((W-2*M-big[0]-2*G)//2,(big[1]-G)//2)
    cv.paste(fit(ims[0],*big),(M,M))
    for i in range(4): cv.paste(fit(ims[i+1],*sm),(M+big[0]+G+(i%2)*(sm[0]+G),M+(i//2)*(sm[1]+G)))
    y=M+big[1]+G; pal=palette(ims); w=(W-2*M-5*G)//6
    for i,c in enumerate(pal):
        x=M+i*(w+G); d.rectangle((x,y,x+w,y+170),fill=c); t="#%02X%02X%02X"%c; d.text((x+16,y+126),t,font=font("Bold",28),fill=PAPER if sum(c)<390 else INK)
    y+=170+44; d.text((M,y),title,font=font("Black",104),fill=INK); d.text((M,y+142),line,font=font("Bold",34),fill=SOFT)
    x=M+big[0]+G; tags=[("Light",light),("Overlays",over),("Photographs","Highsmith "+", ".join(str(int(n)) for n in nos))]
    for i,(a,b) in enumerate(tags): d.text((x,y+22+i*58),a,font=font("Bold",28),fill=SOFT); d.text((x+190,y+22+i*58),b,font=font("Bold",28),fill=INK)
    d.text((M,H-62),"Photographs in the Carol M. Highsmith Archive, Library of Congress, Prints and Photographs Division",font=font("Bold",22),fill=SOFT)
    os.makedirs(A+"/photo_kit/boards",exist_ok=True); cv.save(f"{A}/photo_kit/boards/{name}.jpg","JPEG",quality=90,optimize=True,progressive=True); return ["#%02X%02X%02X"%c for c in pal]
DEMO=[("43334",["rays-window:0.55","motes:0.7"]),("12776",["leak-amber:0.6","grain-fine","vignette-soft:0.7"]),("23212",["snow:0.8","haze:0.35"]),("12970",["rain:0.7","grain-coarse"])]
def demo():
    """each row: a photograph as it is, and with overlays from the kit"""
    w,h=1100,620; cv=Image.new("RGB",(2*M+2*w+G,2*M+4*(h+70)),PAPER); d=ImageDraw.Draw(cv)
    for i,(n,layers) in enumerate(DEMO):
        f=glob.glob(f"{A}/photo/*/*_{n}.jpg")[0]; t=os.path.join(tempfile.mkdtemp(),"o.jpg"); subprocess.run(["node",ROOT+"/tools/photo_layer.mjs",f,t,*layers],check=True,stdout=subprocess.DEVNULL); y=M+i*(h+70)
        for x,g,cap in ((M,f,"Highsmith "+str(int(n))+", as it is"),(M+w+G,t,"with "+", ".join(l.replace(":"," at ") for l in layers))): cv.paste(fit(Image.open(g).convert("RGB"),w,h),(x,y)); d.text((x,y+h+8),cap,font=font("Bold",28),fill=INK)
    cv.save(A+"/photo_kit/boards/overlay-demo.jpg","JPEG",quality=90,optimize=True,progressive=True)
if __name__=="__main__":
    if sys.argv[1:]==["demo"]: demo(); sys.exit()
    out={n:board(n) for n in (sys.argv[1:] or BOARDS)}; p=A+"/photo_kit/boards/palettes.json"; old=json.load(open(p)) if os.path.exists(p) else {}; old.update(out); json.dump(old,open(p,"w"),indent=1); print(out)
