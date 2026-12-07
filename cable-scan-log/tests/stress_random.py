"""300 random barcodes (Code 128 and Code 39, noise, blur, tilt, sideways, upside down, uneven light) for t_decoder.js.
Run: python3 stress_random.py [output folder]   then   node t_decoder.js [output folder]
The reader must never give a wrong value; a miss on a heavily blurred picture is acceptable.
"""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_barcodes as mb
random.seed(11)
import tempfile
out=sys.argv[1] if len(sys.argv)>1 else os.path.join(tempfile.gettempdir(),'csl-random'); os.makedirs(out,exist_ok=True)
for f in os.listdir(out): os.remove(os.path.join(out,f))
B=[chr(c) for c in range(32,127)]
S39='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-. $/+%'
cases=[]
for i in range(300):
    kind=random.choice(['128B','128B','128C','39','mix'])
    if kind=='128B':
        t=''.join(random.choice(B[1:]) for _ in range(random.randint(3,18))); t=t.strip() or 'AB-12'
        w=mb.widths128([('B',t)])
    elif kind=='128C':
        t=''.join(random.choice('0123456789') for _ in range(2*random.randint(2,9))); w=mb.widths128([('C',t)])
    elif kind=='39':
        t=''.join(random.choice(S39) for _ in range(random.randint(3,14))).strip() or 'AB-12'
        w=mb.widths39(t, random.choice([2.0,2.5,3.0]))
    else:
        a=''.join(random.choice('ABCDEFGHJKLMNPQRSTUVWXYZ') for _ in range(random.randint(2,4)))
        n=''.join(random.choice('0123456789') for _ in range(2*random.randint(2,6)))
        t=a+n; w=mb.widths128([('B',a),('C',n)])
    total=sum(w)+24
    mod=random.uniform(2.0,4.0)
    noise=random.choice([0,5,10,14]); blur=random.choice([0,0.6,1.0,1.4])
    ang=random.choice([0,0,random.uniform(-15,15),random.uniform(-15,15),90,180,270])
    grad=random.choice([None,None,(0.45,1.0),(1.0,0.5)])
    mod=min(mod,0.74*(720 if ang in (90,270) else 1280)/total)  # keep the whole barcode inside the frame
    cy=random.uniform(0.38,0.62); cx=random.uniform(0.4,0.6)
    if ang in (90,270): cx=random.uniform(0.48,0.52)  # shift is along the long side before rotating, keep it small
    img=mb.render(w,mod,angle=ang,noise=noise,blur=blur,gradient=grad,cx=cx,cy=cy,bar_h=random.uniform(0.2,0.35))
    name='z%03d_%s_m%.1f_n%d_b%.1f_a%d'%(i,kind,mod,noise,blur,round(ang))
    img.save(os.path.join(out,name+'.png')); cases.append({'name':name,'expect':t})
json.dump(cases,open(os.path.join(out,'cases.json'),'w'))
print(len(cases),'fuzz images')
