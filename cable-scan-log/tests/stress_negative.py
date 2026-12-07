"""200 pictures with no barcode (random bars, text, fences, grids, noise) for t_decoder.js. Every one must read as nothing.
Run: python3 stress_negative.py [output folder]   then   node t_decoder.js [output folder]
"""
import os, sys, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import make_barcodes as mb
random.seed(5); rng=np.random.default_rng(5)
import tempfile
out=sys.argv[1] if len(sys.argv)>1 else os.path.join(tempfile.gettempdir(),'csl-negative'); os.makedirs(out,exist_ok=True)
for f in os.listdir(out): os.remove(os.path.join(out,f))
cases=[]
font=ImageFont.load_default()
for i in range(200):
    kind=i%5
    if kind==0:   # random bar patterns, many widths, with and without quiet zones
        w=[random.choice([1,1,2,2,3,4]) for _ in range(random.randint(40,200))]
        img=mb.render(w,random.uniform(2,4),angle=random.choice([0,0,90,180]),noise=random.choice([0,6]),blur=random.choice([0,0.8]))
    elif kind==1: # lines of text
        img=Image.new('RGB',(1280,720),(235,235,235)); d=ImageDraw.Draw(img)
        for y in range(80,640,38):
            d.text((random.randint(40,200),y),''.join(random.choice('ILl1|!iT-_.0O8B') for _ in range(random.randint(30,70))),fill=(20,20,20),font=font)
        img=img.resize((1280,720))
    elif kind==2: # venetian blinds / fences
        a=np.full((720,1280),235,np.uint8); x=0
        while x<1280:
            w=random.choice([4,6,8,10]); a[:,x:x+w//2]=30; x+=w
        img=Image.fromarray(a).convert('RGB').rotate(random.uniform(-8,8),fillcolor=(235,235,235))
    elif kind==3: # checkerboard / grid
        a=np.full((720,1280),235,np.uint8); s=random.choice([6,10,16])
        for y in range(0,720,s):
            for x in range(0,1280,s):
                if ((x//s)+(y//s))%2==0: a[y:y+s,x:x+s]=40
        img=Image.fromarray(a).convert('RGB')
    else:         # soft noise with a gradient
        a=rng.normal(120,35,(720,1280))+np.linspace(-40,40,1280)[None,:]
        img=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGB')
    name='n%03d_k%d'%(i,kind); img.save(os.path.join(out,name+'.png')); cases.append({'name':name,'expect':None})
json.dump(cases,open(os.path.join(out,'cases.json'),'w'))
