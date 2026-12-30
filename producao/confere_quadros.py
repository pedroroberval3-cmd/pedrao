"""Folha com o enquadramento 9:16 de cada plano, para revisão antes de renderizar."""
import sys,cv2,os,numpy as np
from cena import crop916
from edl import EDL
B='/tmp/claude-0/s/383307807710/scratchpad/com/'; w,h=150,267
rows=[]
for v in sys.argv[2:]:
    r=[]
    for bi,b in enumerate(EDL[v]):
        for x in b:
            p=B+'m/'+x['f']; p=p if os.path.exists(p) and os.path.getsize(p)>9999 else B+'th/'+x['f']; im=crop916(cv2.imread(p),x['x'],x['y'])
            if x['z']>1: H,W=im.shape[:2]; a,c=int(W/x['z']),int(H/x['z']); X,Y=int((W-a)*x['x']),int((H-c)*x['y']); im=im[Y:Y+c,X:X+a]
            im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA); cv2.rectangle(im,(0,0),(70,16),(0,0,0),-1); cv2.putText(im,f"{v}.{bi} {x['f'][:3]}",(1,12),0,.38,(0,255,255),1); r.append(im)
    r+= [np.zeros((h,w,3),np.uint8)]*(15-len(r)); rows.append(np.hstack(r))
cv2.imwrite(B+sys.argv[1],np.vstack(rows))
