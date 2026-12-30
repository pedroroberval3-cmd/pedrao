"""Capa 1080x1920 de cada vídeo, com o texto dentro da área que o feed em 3:4 não corta."""
import sys,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from cena import crop916
from edl import EDL,LOOK
from roteiros import V
from montagem import curve,vinheta
S='/tmp/claude-0/s/383307807710/scratchpad/'; C={'01':('205',270),'02':('035',560),'03':('191',560),'04':('141',420),'05':('060',300),'06':('107',290),'07':('123',900),'08':('012',1050),'09':('039',560),'10':('028',300)}
os.makedirs(sys.argv[1],exist_ok=True)
for v,(n,y) in C.items():
    x=next(q for b in EDL[v] for q in b if q['f'][:3]==n); im=cv2.resize(crop916(cv2.imread(S+'com/m/'+x['f']),x['x'],x['y']),(1080,1920),interpolation=cv2.INTER_AREA)
    im=cv2.multiply(cv2.LUT(im,curve(LOOK[v])),vinheta(),scale=1/255.); im=Image.fromarray(im[:,:,::-1]); ls=V[v]['capa'].split('|')
    F=[]
    for l in ls:
        z=150
        while ImageFont.truetype(S+'fonts/Cinzel-Bold.ttf',z).getlength(l)>900: z-=2
        F.append(ImageFont.truetype(S+'fonts/Cinzel-Bold.ttf',z))
    sh=Image.new('L',im.size,0); d=ImageDraw.Draw(sh); yy=y; P=[]
    for l,f in zip(ls,F): P.append((l,f,yy)); yy+=int(f.size*1.18)
    d.rectangle((60,y-10,1020,yy+20),fill=150); 
    sh=sh.filter(ImageFilter.GaussianBlur(70)); im=Image.composite(Image.new('RGB',im.size,(6,6,10)),im,sh); d=ImageDraw.Draw(im)
    for k,(l,f,q) in enumerate(P): d.text((540,q),l,font=f,fill=(255,255,255) if k==0 else (255,200,90),anchor='ma',stroke_width=2,stroke_fill=(15,15,18))
    im.save(f"{sys.argv[1]}/{v}.jpg",quality=92)
