"""Build assets/memes from the files meme_fetch.py downloaded, library CC0 art and Fluent 3D emoji.
usage: meme_make.py workdir fontcache isnet.onnx emoji.json fluent_assets_dir"""
import sys, os, re, json, csv, math, random, zlib, io, collections, requests, numpy as np, onnxruntime as ort
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageEnhance
W,FC,MODEL,EMOJI,FLUENT=sys.argv[1:6]
ROOT="/home/user/material_library"; A=ROOT+"/assets"; M=A+"/memes"; os.makedirs(FC,exist_ok=True)
COL=[(200,243,29),(255,46,136),(18,200,245),(255,106,19),(122,60,240),(255,214,10)]
def font(kind,size):
    fam={"card":"Inter:wght@800","impact":"Anton","fun":"Bungee"}[kind]; p=f"{FC}/{kind}.ttf"
    if not os.path.exists(p):
        css=requests.get("https://fonts.googleapis.com/css2?family="+fam,timeout=60).text
        open(p,"wb").write(requests.get(re.search(r"url\((https://[^)]+\.ttf)\)",css).group(1),timeout=60).content)
    return ImageFont.truetype(p,size)
index=[]
MOODS={ # mood -> (culture values, suggested use)
 "celebrate":(["teamwork-and-community","excellence-and-achievement"],"wins, launches, shout-outs"),
 "happy":(["teamwork-and-community"],"greetings, thanks, positive replies"),
 "thinking":(["wisdom-and-learning","innovation-and-curiosity"],"brainstorms, questions, reviews"),
 "tired":(["resilience-and-endurance"],"deadlines, Mondays, long sprints"),
 "surprised":(["dialogue-and-collaboration","transformation-and-change"],"announcements, plan changes"),
 "skeptical":(["dialogue-and-collaboration","integrity-and-ethics"],"polite pushback, second opinions"),
 "confident":(["leadership-and-vision","freedom-and-ambition"],"ownership, going live, self-introductions"),
 "concerned":(["resilience-and-endurance","dialogue-and-collaboration"],"asking for help, flagging risk")}
def add(path,category,subject,mood,license,author,source,caption="",tags=(),attribution="",note=""):
    im=Image.open(path); n=getattr(im,"n_frames",1); cv,use=MOODS[mood]
    index.append(dict(file=os.path.relpath(path,M),category=category,subject=subject,caption=caption,mood=mood,
        tags=[category,mood]+list(tags),culture_values=cv,use=use,width=im.width,height=im.height,animated=n>1,frames=n,
        license=license,author=author,attribution=attribution,source=source,note=note))
def out(cat,name):
    d=f"{M}/{cat}"; os.makedirs(d,exist_ok=True); return f"{d}/{name}"
def slug(t,n=40): return re.sub(r"[^a-z0-9]+","_",t.lower()).strip("_")[:n] or "x"
def wrap(d,text,f,maxw):
    lines=[""]
    for w in text.split():
        t=(lines[-1]+" "+w).strip()
        if d.textlength(t,font=f)<=maxw or not lines[-1]: lines[-1]=t
        else: lines.append(w)
    return lines
# ---------- emoji ----------
E=json.load(open(EMOJI)); EI={e["unified"].lower().replace("-","_"):e for e in E}
EXTRA={"1f525","1f4af","2728","1f389","1f38a","1f3c6","1f680","1f4a1","1f440","1f4a5","1f4ab","1f4a4","2615","1f37f","1f382","1f973","1f4c8","1f4c9","1f48e","1f451","1f6a8","23f0","1f3b5","1f3a4","1f381","1f388","2764_fe0f","1f4e3","2705","274c","2753","2757","1f9e0","1fae1","26a1","1f31f"}
def wanted(k):
    e=EI.get(k)
    if not e: return False
    c,s=e["category"],e.get("subcategory","")
    if k in EXTRA: return True
    if c=="Smileys & Emotion": return s!="heart"
    if c=="People & Body": return s.startswith("hand") or s=="person-gesture"
    return c=="Animals & Nature" and s.startswith("animal")
def mood_of(k):
    e=EI[k]; s=e.get("subcategory",""); n=(e.get("name") or e["short_name"]).lower()
    if k in EXTRA or re.search(r"party|celebrat|clapping|raising hands|star-struck|partying",n): return "celebrate"
    if re.search(r"think|monocle|nerd|raised eyebrow|face with peeking|shush",n): return "thinking"
    if s in("face-sleepy","face-unwell"): return "tired"
    if re.search(r"astonish|surpris|open mouth|exploding|scream|hushed|flushed",n): return "surprised"
    if s in("face-neutral-skeptical",): return "skeptical"
    if s in("face-concerned","face-negative"): return "concerned"
    if s in("face-glasses","face-hat") or re.search(r"flexed|salut|smirk|victory|thumbs up|fist",n): return "confident"
    return "happy"
def name_of(k): e=EI[k]; return (e.get("name") or e["short_name"].replace("_"," ")).lower()
def noto():
    for f in sorted(os.listdir(W+"/noto")):
        k=f[:-5]
        if not wanted(k): continue
        im=Image.open(f"{W}/noto/{f}"); fr=[]; du=[]
        for i in range(0,im.n_frames,3):
            im.seek(i); im.load(); fr.append(im.convert("RGBA").resize((224,224),Image.LANCZOS)); du.append(3*(im.info.get("duration") or 40))
        p=out("animated-emoji",f"{k}_{slug(name_of(k))}.webp")
        fr[0].save(p,"WEBP",save_all=True,append_images=fr[1:],duration=du,loop=0,quality=55,method=4)
        add(p,"animated-emoji",name_of(k),mood_of(k),"CC BY 4.0","Google (Noto Emoji Animation)",
            f"https://fonts.gstatic.com/s/e/notoemoji/latest/{k}/512.webp",tags=["emoji",EI[k].get("subcategory","")],
            attribution="Noto Emoji Animation by Google, CC BY 4.0 (resized, frames reduced)")
def diecut(c,border,shadow=True):
    pad=border+14; base=Image.new("RGBA",(c.width+pad*2,c.height+pad*2),(0,0,0,0)); base.paste(c,(pad,pad),c)
    a=base.getchannel("A").point(lambda v:255 if v>90 else 0).filter(ImageFilter.GaussianBlur(border*0.6)).point(lambda v:255 if v>12 else 0).filter(ImageFilter.GaussianBlur(0.8))
    res=Image.new("RGBA",base.size,(0,0,0,0))
    if shadow:
        sh=Image.new("RGBA",base.size,(0,0,0,0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(5)).point(lambda v:int(v*0.4))); res.alpha_composite(sh,(4,6))
    white=Image.new("RGBA",base.size,(255,255,255,0)); white.putalpha(a); res.alpha_composite(white); res.alpha_composite(base); return res
def fluent():
    for k in sorted(EI):
        p0=f"{FLUENT}/{k.replace('_','-')}.webp"
        if k=="1f431" or not wanted(k) or not os.path.exists(p0): continue  # 1f431 is the same artwork as 1f63a
        c=Image.open(p0).convert("RGBA")
        p=out("3d-stickers",f"{k}_{slug(name_of(k))}.webp"); diecut(c,7).save(p,quality=88)
        add(p,"3d-stickers",name_of(k),mood_of(k),"MIT","Microsoft (Fluent Emoji)","npm @lobehub/fluent-emoji-3d 1.1.0",
            tags=["emoji","3d",EI[k].get("subcategory","")],attribution="Fluent Emoji (c) Microsoft Corporation, MIT licence (white border added)")
# ---------- photo and art reactions ----------
# photo number on the review sheet: (caption, mood, short sticker line or "" when the cut-out is not clean)
PHOTO={
0:("me walking into the office after a week off","happy","HI AGAIN"),2:("when someone says 'quick question'","skeptical","OH?"),
4:("the Monday meeting survivor","tired","I SURVIVED"),8:("me avoiding the group chat from up here","concerned",""),
12:("sneaking out at exactly 6:00","confident",""),13:("go on. I'm listening.","skeptical","GO ON"),
20:("loaf mode: activated","tired","LOAF MODE"),29:("I saw the calendar invite","surprised","I SAW THAT"),
30:("Friday, 4:59 pm","tired","DONE."),39:("do not talk to me during lunch","skeptical",""),
53:("POV: waiting for feedback","concerned","WAITING"),58:("out of office, out of mind","tired","DO NOT DISTURB"),
71:("so... about that deadline","concerned","SO..."),76:("battery at 2%","tired","LOW BATTERY"),
78:("side eye, but make it professional","skeptical","SIDE EYE"),83:("watching the drama from a safe distance","thinking",""),
89:("wait. we ship TODAY?","surprised",""),94:("holding on till Friday","tired","HANG IN THERE"),
95:("who scheduled this at 8am","skeptical",""),100:("main character walking into standup","confident","MAIN CHARACTER"),
110:("I am not asleep, I'm buffering","tired","BUFFERING"),117:("when the snacks are gone","concerned","NO SNACKS?"),
118:("me running to the free food","happy","ON MY WAY"),119:("monday.exe has stopped responding","tired",""),
121:("when they actually liked your idea","celebrate","YAY!"),133:("sorry, can you repeat that?","thinking","HUH?"),
137:("post-launch nap","tired","ZZZ"),142:("recharging, please hold","tired","RECHARGING"),
147:("dreaming of the long weekend","tired","5 MORE MIN"),154:("me and my work bestie being nosy","thinking","WHAT HAPPENED"),
157:("first in, coffee ready, no thoughts","happy","PRESENT"),160:("did someone say reorg?","surprised","EXCUSE ME?"),
162:("new hire, first day","happy","I'M NEW"),173:("respectfully, no","skeptical","NO THANKS"),
175:("the intern who loves their job","celebrate","LET'S GOOO"),182:("nap near the water cooler","tired",""),
186:("I put it in the ticket","concerned","IN THE TICKET"),189:("after the all-hands","tired","TOO MUCH INFO"),
190:("it's giving... done for the day","tired","IT'S GIVING DONE"),198:("big smile, inbox full","happy","ALL GOOD"),
206:("calm on top, paddling underneath","resilient","STAYING CALM"),207:("the team waiting for one approval","concerned","WE WAITING"),
210:("reading the terms and conditions","thinking","HMM"),218:("per my last email","skeptical","PER MY LAST EMAIL"),
223:("standing by for further instructions","confident","STANDING BY"),235:("I have reviewed your proposal","thinking","NOTED."),
254:("balancing priorities like a pro","resilient","BALANCE"),260:("you're muted","skeptical","YOU'RE MUTED"),
261:("corporate gull has a quick sync","confident","QUICK SYNC?"),266:("overseeing the project from above","confident","I'M WATCHING"),
267:("who left this in the break room","concerned","WHO DID THIS"),268:("floating through the meeting","happy","JUST VIBING"),
273:("circling back","confident","CIRCLING BACK"),277:("taking the last slice. no regrets.","confident","MINE"),
281:("when you hear 'there's cake'","surprised","CAKE??"),284:("me reading comments I wasn't tagged in","thinking","JUST LOOKING"),
299:("minding my own business (mostly)","happy","NOT ME"),303:("caught refreshing the dashboard","surprised",""),305:("fishing for compliments","happy","")}
ART={8:("when the group project actually comes together","celebrate"),10:("wait, what did you just say","surprised"),11:("me after one meeting","tired"),
12:("arriving fashionably early","confident"),13:("taking a moment for myself","happy"),14:("ready for the quarterly review","confident"),
15:("still thinking about that one email","thinking"),20:("when you remembered to reply all correctly","confident"),21:("watering my last two brain cells","tired"),
22:("waiting for the build to finish","thinking"),24:("you really said that?","surprised"),26:("so, about those meeting notes","skeptical"),
27:("the side eye, but make it classic","skeptical"),29:("per my last letter","skeptical"),34:("not to say I told you so","confident"),
35:("looking for the meeting link","concerned"),38:("meal prep era","happy"),40:("no because why is it due today","skeptical"),
41:("smiling through the quarterly planning","tired"),43:("it's giving main character","confident"),45:("I'll allow it","skeptical"),
46:("I'm fine. it's fine.","concerned"),52:("back to the grind","tired"),53:("quick camera check before the call","thinking"),
55:("unimpressed, but listening","skeptical"),56:("camera on, business on top","confident"),61:("no thoughts, just vibes","happy"),
67:("Monday me has entered the chat","tired"),72:("me before the first coffee","tired"),83:("smiling through it","happy"),85:("professional smile activated","happy"),
105:("locked in","confident"),106:("I have seen too many versions of this file","tired"),123:("end of year party mode","celebrate"),
134:("when the wifi drops mid-sentence","surprised"),137:("say that again, slowly","skeptical"),138:("deep in thought (about lunch)","thinking"),
139:("unbothered, moisturised, on schedule","happy"),149:("serene, because I muted notifications","happy"),151:("the boss when the demo works","celebrate"),
153:("contemplating the legacy codebase","thinking"),154:("looking up for answers","thinking")}
MOODS["resilient"]=MOODS["tired"]
SES=ort.InferenceSession(MODEL,providers=["CPUExecutionProvider"])
def matte(im):
    x=np.asarray(im.resize((1024,1024),Image.BILINEAR),np.float32)/255-0.5
    y=SES.run(None,{SES.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0]
    y=(y-y.min())/(y.max()-y.min()+1e-8); y=np.clip((y-0.08)/0.84,0,1)
    return Image.fromarray((y*255).astype(np.uint8)).resize(im.size,Image.BILINEAR)
def card(caption,fill,S=900):
    """caption band on top; fill(w,h) returns the picture."""
    d=ImageDraw.Draw(Image.new("RGB",(8,8))); size=54; f=font("card",size); lines=wrap(d,caption,f,S-70)
    band=44+len(lines)*int(size*1.22); im=Image.new("RGB",(S,S),(255,255,255)); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines): d.text((35,26+i*int(size*1.22)),l,font=f,fill=(12,12,14))
    im.paste(fill(S,S-band),(0,band)); return im
def impact(caption,fill,S=900):
    im=fill(S,S).copy(); d=ImageDraw.Draw(im); size=84; t=caption.upper()
    while True:
        f=font("impact",size); lines=wrap(d,t,f,S-60)
        if len(lines)<=2 or size<=48: break
        size-=4
    y=S-26-len(lines)*int(size*1.18)
    for l in lines: d.text((S/2,y),l,font=f,fill="white",stroke_width=6,stroke_fill="black",anchor="ma"); y+=int(size*1.18)
    return im
def focus_crop(im,box,w,h):
    bx0,by0,bx1,by1=box; asp=w/h
    cw=max((bx1-bx0)*1.18,(by1-by0)*1.18*asp,520); ch=cw/asp
    k=min(1,im.width/cw,im.height/ch); cw*=k; ch*=k
    x=min(max((bx0+bx1)/2-cw/2,0),im.width-cw); y=min(max((by0+by1)/2-ch/2,0),im.height-ch)
    return im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((w,h),Image.LANCZOS)
cutouts=[]
def photos():
    files=json.load(open(W+"/../ph.json")); cand={c["id"]:c for c in json.load(open(W+"/cand.json"))}
    for n,(i,(cap,mood,line)) in enumerate(sorted(PHOTO.items())):
        c=cand[os.path.basename(files[i])[:-4]]; im=ImageOps.exif_transpose(Image.open(files[i])).convert("RGB")
        m=matte(im); box=m.point(lambda v:255 if v>100 else 0).getbbox() or (0,0,im.width,im.height)
        if i in(8,39,83,89,95,303,305): box=(0,0,im.width,im.height) if i!=89 else box
        style=impact if n%4==3 else card
        p=out("reactions",f"{c['animal']}_{slug(cap)}.jpg"); style(cap,lambda w,h:focus_crop(im,box,w,h)).save(p,quality=84)
        lic=("CC0 1.0",c["author"],c["page"])
        add(p,"reactions",f"{c['animal']} reaction",mood,*lic,caption=cap,tags=[c["animal"],"photo","caption"])
        if line:
            cut=im.convert("RGBA"); cut.putalpha(m); cut=cut.crop(box); cut.thumbnail((430,380),Image.LANCZOS)
            if max(cut.size)<300:
                k=300/max(cut.size); cut=cut.resize((int(cut.width*k),int(cut.height*k)),Image.LANCZOS)
            st=diecut(cut,9); S=512; can=Image.new("RGBA",(S,S),(0,0,0,0))
            can.alpha_composite(st,((S-st.width)//2,max(0,(400-st.height)//2))) if st.width<=S else None
            d=ImageDraw.Draw(can); size=60
            while d.textlength(line,font=font("fun",size))>S-30: size-=3
            d.text((S/2,452),line,font=font("fun",size),fill=COL[n%6],stroke_width=7,stroke_fill=(16,16,20),anchor="mm")
            p=out("stickers",f"{c['animal']}_{slug(line)}.webp"); can.save(p,quality=86)
            add(p,"stickers",f"{c['animal']} sticker",mood,*lic,caption=line,tags=[c["animal"],"die-cut","transparent"])
            clean=cut.copy(); cutouts.append((c,clean,line,mood))
def art():
    sel=json.load(open(W+"/../art/sel.json")); cat={r["file"] if r["file"].startswith("assets/") else "assets/"+r["file"]:r for r in json.load(open(A+"/catalog.json"))}
    for n,(i,(cap,mood)) in enumerate(sorted(ART.items())):
        path=sel[i]; r=cat[path]; im=Image.open(ROOT+"/"+path).convert("RGB")
        sculpt=r["domain"]=="greek"
        if not sculpt: im=im.crop((int(im.width*.03),int(im.height*.03),int(im.width*.97),int(im.height*.97)))
        def fill(w,h,im=im,sculpt=sculpt):
            if sculpt:
                bg=im.getpixel((4,4)); c=ImageOps.contain(im,(w,h),Image.LANCZOS); o=Image.new("RGB",(w,h),bg); o.paste(c,((w-c.width)//2,(h-c.height)//2)); return o
            return ImageOps.fit(im,(w,h),Image.LANCZOS,centering=(0.5,0.18))
        style=impact if (n%3==2 and not sculpt) else card
        p=out("classic-art",f"{slug(cap)}.jpg"); style(cap,fill).save(p,quality=84)
        add(p,"classic-art",r["subject"],mood,"CC0 1.0",r.get("author","The Metropolitan Museum of Art"),r.get("source_page",path),caption=cap,
            tags=["classical-art","caption"],note="source image: "+path)
# ---------- animated ----------
def dance_bg(S,t,c):
    im=Image.new("RGB",(S,S),(22,20,30)); d=ImageDraw.Draw(im); dim=tuple(int(v*0.55) for v in c)
    for k in range(10):
        a=k/10*math.tau+t*math.tau/10; d.polygon([(S/2,S*0.62),(S/2+S*math.cos(a),S*0.62+S*math.sin(a)),(S/2+S*math.cos(a+0.3),S*0.62+S*math.sin(a+0.3))],fill=dim)
    d.ellipse([S*0.16,S*0.82,S*0.84,S*0.93],fill=c); return im
def dancing():
    picks=[x for x in cutouts if x[0]["animal"] in("cat","dog","raccoon","duck","goat","gull","alpaca")]
    moves=["bounce","wiggle","flip","punch"]; S,N=320,12; per=collections.Counter(); chosen=[]
    for x in picks:
        if per[x[0]["animal"]]<8: per[x[0]["animal"]]+=1; chosen.append(x)
    for n,(c,cut,line,mood) in enumerate(chosen):
        mv=moves[n%4]; st=diecut(cut,6,False); st.thumbnail((220,220),Image.LANCZOS); frames=[]
        for k in range(N):
            t=k/N; im=dance_bg(S,t,COL[(n+(k//3 if mv=="punch" else 0))%6]).convert("RGBA"); s=st; dx=dy=0
            if mv=="bounce":
                up=abs(math.sin(t*math.tau)); sq=1-0.16*(1-up)**3
                s=st.resize((int(st.width*(2-sq)),int(st.height*sq)),Image.BILINEAR); dy=-int(up*46)
            if mv=="wiggle": s=st.rotate(16*math.sin(t*math.tau*2),Image.BICUBIC,expand=True); dx=int(30*math.sin(t*math.tau))
            if mv=="flip":
                s=ImageOps.mirror(st) if (k//3)%2 else st; dy=-int(22*abs(math.sin(t*math.tau*2)))
            if mv=="punch":
                z=1+0.34*max(0,1-(k%6)/3); s=st.resize((int(st.width*z),int(st.height*z)),Image.BILINEAR); dx=(-1)**k*(8 if k%6<3 else 0)
            im.alpha_composite(s,(int((S-s.width)/2+dx),max(0,int(S*0.87-s.height+dy)))) if s.width<=S else im.alpha_composite(ImageOps.contain(s,(S,S)),(0,0))
            frames.append(im.convert("RGB"))
        p=out("dancing",f"{c['animal']}_{mv}_{slug(line)}.webp")
        frames[0].save(p,save_all=True,append_images=frames[1:],duration=85,loop=0,quality=60,method=4)
        add(p,"dancing",f"{c['animal']} {mv} loop","celebrate",  "CC0 1.0",c["author"],c["page"],tags=[c["animal"],"loop",mv])
TEXT=[("6 7","happy"),("NO WAY","surprised"),("PLOT TWIST","surprised"),("MAIN CHARACTER","confident"),("LOW KEY","thinking"),("HIGH KEY","celebrate"),
("IT'S GIVING","happy"),("LOCKED IN","confident"),("SO REAL","happy"),("BE SO FOR REAL","skeptical"),("BIG W","celebrate"),("SMALL L","tired"),
("ATE THAT","celebrate"),("WE'RE COOKED","concerned"),("LET HIM COOK","confident"),("SHIP IT","celebrate"),("BRB","tired"),("NOTED","thinking"),
("SLAY","celebrate"),("RESPECTFULLY, NO","skeptical"),("VIBE CHECK","happy"),("AURA +100","confident"),("GG","celebrate"),("SOFT LAUNCH","surprised")]
def words():
    S,N=360,10
    for n,(t,mood) in enumerate(TEXT):
        d0=ImageDraw.Draw(Image.new("RGB",(8,8))); size=130
        parts=t.split() if len(t)>7 or t=="6 7" else [t]
        if len(parts)>3: parts=[" ".join(parts[:2])," ".join(parts[2:])]
        while max(d0.textlength(x,font=font("fun",size)) for x in parts)>S-60: size-=4
        frames=[]
        for k in range(N):
            im=Image.new("RGBA",(S,S),(0,0,0,0))
            for j,x in enumerate(parts if t!="6 7" else ["6","7"]):
                f=font("fun",size if t!="6 7" else 170); tile=Image.new("RGBA",(S,220),(0,0,0,0)); d=ImageDraw.Draw(tile)
                d.text((S/2+8,118),x,font=f,fill=(16,16,20),stroke_width=12,stroke_fill=(16,16,20),anchor="mm")
                d.text((S/2,110),x,font=f,fill=COL[(n+j)%6],stroke_width=8,stroke_fill=(16,16,20),anchor="mm")
                ph=k/N*math.tau+j*math.pi
                if t=="6 7": im.alpha_composite(tile,(-80+160*j,int(70+46*math.sin(ph))))
                else:
                    r=tile.rotate(7*math.sin(ph),Image.BICUBIC)
                    im.alpha_composite(r,(0,int(S/2-110+(j-(len(parts)-1)/2)*size*1.15+10*math.sin(ph))))
            frames.append(im)
        p=out("word-stickers",f"{slug(t)}.webp")
        frames[0].save(p,save_all=True,append_images=frames[1:],duration=80,loop=0,quality=75,method=4)
        add(p,"word-stickers",f"'{t}' animated lettering",mood,"Original work made for this library","generated by tools/meme_make.py","",caption=t,tags=["lettering","loop","transparent"])
noto(); fluent(); photos(); art(); dancing(); words()
json.dump(index,open(M+"/memes.json","w"),indent=1)
with open(M+"/memes.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(index[0].keys())); w.writeheader()
    for r in index: w.writerow({k:";".join(v) if isinstance(v,list) else v for k,v in r.items()})
print(len(index),dict(collections.Counter(r["category"] for r in index)))
