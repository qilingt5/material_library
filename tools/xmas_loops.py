"""Animated WebP exports of the Christmas loops (8 s seamless cycle). usage: xmas_loops.py tmpdir"""
import sys, os, json, subprocess, shutil, glob
from PIL import Image
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","assets","christmas_kit"); T=sys.argv[1]; FPS=10; SEC=8
JS="""const {chromium}=require('playwright');const fs=require('fs');(async()=>{const [,,src,dir,n,fps]=process.argv;
const b=await chromium.launch();const p=await b.newPage({viewport:{width:960,height:540}});
await p.setContent('<style>body{margin:0}svg{width:960px;height:540px;display:block}</style>'+fs.readFileSync(src,'utf8'));
await p.evaluate(()=>document.querySelector('svg').pauseAnimations());
for(let i=0;i<+n;i++){await p.evaluate(t=>document.querySelector('svg').setCurrentTime(t),8+i/(+fps));await p.screenshot({path:dir+'/'+String(i).padStart(3,'0')+'.png'});}
await b.close();})();"""
os.makedirs(T,exist_ok=True); open(T+"/frames.js","w").write(JS)
index=json.load(open(K+"/kit.json"))
for r in index:
    if r["type"]!="loops": continue
    d=f"{T}/{r['name']}"; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    subprocess.run(["node",T+"/frames.js",os.path.join(K,r["file"]),d,str(FPS*SEC),str(FPS)],check=True)
    F=[Image.open(p).convert("RGB") for p in sorted(glob.glob(d+"/*.png"))]
    out=r["file"].replace(".svg",".webp"); F[0].save(os.path.join(K,out),save_all=True,append_images=F[1:],duration=1000//FPS,loop=0,quality=62,method=4)
    r["webp"]=out; print(out,len(F),os.path.getsize(os.path.join(K,out))//1024,"KB",flush=True)
json.dump(index,open(K+"/kit.json","w"),indent=1,ensure_ascii=False)
