"""Monta o vídeo final: planos nos tempos da narração + cor + partículas + legendas + áudio."""
import sys,json,subprocess,os,cv2,numpy as np
from cena import photo_frames,W,H,FPS,crop916
from edl import EDL,LOOK
from roteiros import V
B='/tmp/claude-0/s/383307807710/scratchpad/'; OFF=.25
cv2.setNumThreads(1)
def curve(look):
    x=np.arange(256)/255.; s=x+(.10*look.get('c',1))*(np.sin((x-.5)*np.pi)*.5+.5-x)*2; s=np.clip(s,0,1)**look.get('g',1.0); l=np.zeros((256,1,3),np.uint8)
    sh,hi=np.array(look['sh']),np.array(look['hi'])   # BGR nas sombras / luzes
    for c in range(3): l[:,0,c]=np.clip((s+sh[c]*(1-s)**2*.9+hi[c]*s**1.5*(1-s*.4))*255,0,255)
    return l
def vinheta():
    y,x=np.mgrid[0:H,0:W].astype(np.float32); r=np.sqrt(((x-W/2)/(W*.78))**2+((y-H*.47)/(H*.70))**2); v=1-.55*np.clip(r-.35,0,1)**1.6
    v*=1-.20*np.exp(-((y-1240)/210)**2)     # apoio discreto para a leitura da legenda
    return cv2.merge([(v*255).astype(np.uint8)]*3)
def apoio():   # escurece de leve a faixa do gancho escrito
    y=np.arange(H,dtype=np.float32)[:,None]; g=1-.42*np.exp(-((y-515)/170)**2); return cv2.merge([np.repeat((g*255).astype(np.uint8),W,1)]*3)
class Part:
    def __init__(s,kind,seed):
        s.k=kind; r=s.r=np.random.default_rng(seed); n={'poeira':42,'brasas':46,'chuva':110,'nada':0}[kind]; s.p=np.c_[r.random(n)*W/2,r.random(n)*H/2,r.random(n),r.random(n)*6.28]
    def draw(s,f,i):
        if s.k=='nada': return f
        L=np.zeros((H//2,W//2,3),np.uint8)
        for q in s.p:
            z=q[2]
            if s.k=='chuva': q[1]+=26+26*z; q[0]-=1.5; c=int(26+34*z); cv2.line(L,(int(q[0]),int(q[1])),(int(q[0]+1.5),int(q[1]-18-22*z)),(c,c,int(c*.9)),1,cv2.LINE_AA)
            else:
                v=(.35+.9*z) if s.k=='poeira' else (1.2+2.4*z); q[1]-=v*.5 if s.k=='poeira' else v; q[0]+=np.sin(i*.03+q[3])*(.35+.5*z); tw=.55+.45*np.sin(i*.11+q[3]*3)
                c=(120*tw*(.4+.6*z)); col=(c*.75,c*.9,c) if s.k=='poeira' else (c*.35,c*1.05,c*2.1); cv2.circle(L,(int(q[0]*4),int(q[1]*4)),int(4*(1.0+1.7*z)),tuple(map(float,np.clip(col,0,255))),-1,cv2.LINE_AA,2)
            if q[1]<-10: q[1]=H/2+5; q[0]=s.r.random()*W/2
            if q[1]>H/2+45: q[1]=-5; q[0]=s.r.random()*W/2
            q[0]%=W/2
        L=cv2.GaussianBlur(L,(0,0),1.3 if s.k!='chuva' else .7); return cv2.add(f,cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR))
def video_frames(path,dur,fx,t0,speed):
    n=int(round(dur*FPS)); vf=f"setpts=(PTS-STARTPTS)/{speed},fps={FPS},crop='min(iw,ih*9/16)':ih:'(iw-ow)*{fx}':0,scale={W}:{H}:flags=lanczos"
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(t0),'-i',path,'-an','-vf',vf,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-threads','2','-'],stdout=subprocess.PIPE); last=None
    for _ in range(n):
        b=p.stdout.read(W*H*3)
        if len(b)==W*H*3: last=np.frombuffer(b,np.uint8).reshape(H,W,3)
        yield last.copy()
    p.stdout.close(); p.wait()
def main(v,out,trecho=None):
    J=json.load(open(B+f'nar/{v}.json')); bs=J['beats']; D=J['dur']+1.6; look=LOOK[v]; shots=[]
    for bi,sh in enumerate(EDL[v]):
        a=0 if bi==0 else bs[bi]['t0']+OFF-.12; z=D if bi==len(bs)-1 else bs[bi+1]['t0']+OFF-.12; ws=sum(s.get('p',1) for s in sh); t=a
        for s in sh: d=(z-a)*s.get('p',1)/ws; shots.append((t,t+d,s)); t+=d
    lut=curve(look); vin=vinheta(); sombra=apoio(); part=Part(look.get('fx','poeira'),int(v)); rng=np.random.default_rng(1)
    grain=[cv2.resize(rng.normal(0,1,(H//2+40,W//2+40)).astype(np.float32),None,fx=2,fy=2)*look.get('gr',2.6) for _ in range(3)]
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',B+f'mix/{v}.wav','-vf',f"ass={B}sub/{v}.ass:fontsdir={B}fonts,format=yuv420p",'-c:v','libx264','-preset','medium','-crf','20','-maxrate','7M','-bufsize','14M','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest','-threads','2',out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE); i=0; prev=None; N=int(D*FPS); XF=7
    for k,(a,z,s) in enumerate(shots):
        n=round(z*FPS)-round(a*FPS); path=B+'com/m/'+s['f']; ex=XF if k<len(shots)-1 and shots[k+1][2].get('xf') else 0
        g=video_frames(path,(n+ex)/FPS,s.get('x',.5),s.get('t',0),s.get('v',1.)) if path.endswith(('.webm','.ogv','.mp4','.mov')) else photo_frames(path,(n+ex)/FPS,s.get('m','in'),s.get('x',.5),s.get('y',.5),s.get('a',1.),s.get('z',1.))
        tail=[]
        for j,f in enumerate(g):
            if s.get('e'): f=cv2.convertScaleAbs(f,alpha=s['e'])
            if j>=n: tail.append(f); continue
            if prev and j<len(prev): w=(j+1)/(len(prev)+1); f=cv2.addWeighted(f,w,prev[j],1-w,0)
            f=cv2.LUT(f,lut); f=cv2.multiply(f,vin,scale=1/255.); f=part.draw(f,i) if s.get('fx',look.get('pt',1)) else f
            if i<3*FPS: f=cv2.multiply(f,sombra,scale=1/255.)
            q=grain[i%3]; ox,oy=(i*37)%70,(i*53)%70; gg=q[oy:oy+H,ox:ox+W]; f=cv2.add(f,cv2.merge([gg]*3),dtype=cv2.CV_8U)
            if i<5: f=cv2.convertScaleAbs(f,alpha=.55+.45*i/5)
            if i>N-18: f=cv2.convertScaleAbs(f,alpha=max(0,(N-i)/18))
            p.stdin.write(f.tobytes()); i+=1
        prev=tail or None
    p.stdin.close(); p.wait(); print(v,'ok',len(shots),'planos',round(i/FPS,1),'s',flush=True)
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    for v in sys.argv[2:]: main(v,f"{sys.argv[1]}/{v}-{V[v]['slug']}.mp4")
