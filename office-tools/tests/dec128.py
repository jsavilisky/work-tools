import cv2, numpy as np, sys
from reportlab.graphics.barcode import code128
P=code128._patterns
REF={ ''.join(str(ord(c.lower())-96) for c in P[i]): i for i in range(107)}
def runs(row):
    r=[]; cur=row[0]; n=1
    for v in row[1:]:
        if v==cur: n+=1
        else: r.append((cur,n)); cur=v; n=1
    r.append((cur,n)); return r
def decode_row(row):
    rs=runs(row); out=set()
    for s in range(len(rs)):
        if rs[s][0]!=1: continue  # must start with dark(1)
        for nrun in range(1,2):
            if s+6>len(rs): break
            w=[x[1] for x in rs[s:s+6]]; m=sum(w)/11.0
            if m<2: continue
            pat=''.join(str(int(round(x/m))) for x in w)
            if pat not in ('211214','211232'): continue
            # decode sequence
            codes=[REF[pat]]; i=s+6; ok=True
            while True:
                if i+6>len(rs): ok=False;break
                w=[x[1] for x in rs[i:i+6]]; p=''.join(str(int(round(x/m))) for x in w)
                if p in REF and REF[p]!=106 and sum(int(c) for c in p)==11: codes.append(REF[p]); i+=6; continue
                # stop pattern 7 runs
                if i+7<=len(rs):
                    w=[x[1] for x in rs[i:i+7]]; p=''.join(str(int(round(x/m))) for x in w)
                    if p=='2331112': break
                ok=False;break
            if not ok or len(codes)<3: continue
            body=codes[1:-1]; chk=codes[-1]; tot=codes[0]+sum(c*(k+1) for k,c in enumerate(body))
            if tot%103!=chk: out.add('BADCHECKSUM'); continue
            txt=''
            if codes[0]==104: txt=''.join(chr(c+32) for c in body)
            else: txt=''.join('%02d'%c for c in body)
            out.add(txt)
    return out
def decode_image(path):
    img=cv2.imread(path,0); _,b=cv2.threshold(img,128,1,cv2.THRESH_BINARY_INV)
    res=set()
    for y in range(0,b.shape[0],3):
        row=b[y]
        if row.sum()<20: continue
        res|=decode_row(list(row))
    return res
if __name__=='__main__':
    for p in sys.argv[1:]: print(p, sorted(decode_image(p)))
