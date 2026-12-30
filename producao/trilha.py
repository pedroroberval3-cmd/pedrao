"""Trilhas originais (composição própria) renderizadas com o soundfont FluidR3 (licença MIT)."""
import sys,json,subprocess,random,os
sys.path.insert(0,'/tmp/claude-0/s/383307807710/scratchpad')
import numpy as np,soundfile as sf,mido
from scipy.signal import fftconvolve,butter,sosfilt
B='/tmp/claude-0/s/383307807710/scratchpad/'; O=B+'mus/'; os.makedirs(O,exist_ok=True); SR=44100
m,M=[0,3,7],[0,4,7]
# tônica MIDI, bpm, progressão (grau em semitons, tipo), resolução, textura, líder, ambiente, momento da virada (batida)
P={
"01":(57,66,[(0,m),(-4,M),(3,M),(-2,M)],[(-4,M),(-2,M),(3,M),(3,M)],'arp','cello','vento',6),
"02":(50,56,[(0,m),(-4,M),(-7,m),(3,M)],[(3,M),(-2,M),(-4,M),(3,M)],'esparso','choir','noite',5),
"03":(52,72,[(0,m),(0,m),(-4,M),(-5,m)],[(-4,M),(3,M),(-2,M),(3,M)],'pulso','cello','gotas',6),
"04":(55,70,[(0,m),(-4,M),(3,M),(-2,M)],[(3,M),(-2,M),(-4,M),(-2,M)],'arp','strings','vento',3),
"05":(60,68,[(0,M),(-3,m),(5,M),(7,M)],[(5,M),(7,M),(0,M),(0,M)],'harpa','flute','passaros',6),
"06":(50,60,[(0,m),(3,M),(-4,M),(-2,M)],[(3,M),(-2,M),(5,M),(3,M)],'esparso','cello','fogo',4),
"07":(48,76,[(0,m),(-4,M),(3,M),(-2,M)],[(-4,M),(-2,M),(3,M),(3,M)],'pulso','horn','vento',4),
"08":(53,74,[(0,m),(5,m),(-4,M),(-2,M)],[(-4,M),(3,M),(-2,M),(3,M)],'pulso','strings','sala',4),
"09":(58,58,[(0,M),(-3,m),(5,M),(-5,M)],[(5,M),(-5,M),(-3,m),(5,M)],'esparso','violin','chuva',4),
"10":(55,62,[(0,m),(-4,M),(3,M),(-2,M)],[(3,M),(-5,m),(-4,M),(3,M)],'harpa','cello','vento',3)}
PR=dict(piano=0,harp=46,strings=48,pad=89,choir=52,cello=42,violin=40,flute=73,horn=60)
def midi(v,D,turn):
    ton,bpm,A,Z,tex,lead,_,_=P[v]; rnd=random.Random(int(v)*7); bar=240/bpm/(1 if bpm<65 else 1); ev=[]
    def n(ch,p,t,d,vel): ev.append((max(0,t),1,ch,p,int(vel))); ev.append((t+d,0,ch,p,0))
    t=0.;i=0; mel=None
    while t<D+1:
        after=t>=turn-.3; pr=Z if after else A; g,q=pr[i%4]; r=ton+g
        while r>ton+4: r-=12
        ch=[r+x for x in q]; e=.55+.45*min(1,t/max(turn,1)) if not after else 1.
        n(1,r-12,t,bar*1.05,52*e); [n(1,x,t,bar*1.05,46*e) for x in ch]
        if t>bar*.9: [n(2,x+(12 if after else 0),t,bar*1.08,(58 if after else 38)*e) for x in ch]; n(2,r-12,t,bar*1.08,50*e)
        s=bar/8
        if tex=='arp': seq=[0,2,3,4,3,2,4,2]
        elif tex=='harpa': seq=[0,1,2,3,4,3,2,1]
        elif tex=='pulso': seq=[0,None,2,None,3,None,2,None] if not after else [0,2,3,2,4,2,3,2]
        else: seq=[0,None,None,2,None,3,None,None] if not after else [0,None,2,None,4,None,3,None]
        scale=[r-12,r,r+q[2],r+12,r+12+q[1]]
        for k,x in enumerate(seq):
            if x is not None: n(0,scale[x]+(12 if tex in('harpa',) else 0),t+k*s+rnd.uniform(0,.018),s*3.2,(46+rnd.randint(-6,6)+(10 if k==0 else 0))*e)
        if after or i>=3:
            c=[x+12 for x in ch]+[ch[0]+24]; mel=min(c,key=lambda x:abs(x-(mel or c[1]))+rnd.random()*4)
            n(3,mel,t,bar*(.98 if not after else .5),(60 if after else 40)*e)
            if after: 
                m2=min([x for x in c if x!=mel],key=lambda x:abs(x-mel)); n(3,m2,t+bar*.5,bar*.52,58*e); mel=m2
        t+=bar;i+=1
    f=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); f.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=500000))
    for c,p,pan,vol in[(0,PR['harp'] if tex=='harpa' else 0,56,108),(1,PR['pad'],64,70),(2,PR['strings'],70,82),(3,PR[lead],50,84)]:
        tr.append(mido.Message('program_change',channel=c,program=p)); tr.append(mido.Message('control_change',channel=c,control=10,value=pan)); tr.append(mido.Message('control_change',channel=c,control=7,value=vol))
    last=0
    for tm,on,c,p,vel in sorted(ev):
        tk=round(tm*960); tr.append(mido.Message('note_on' if on else 'note_off',channel=c,note=p,velocity=max(1,min(110,vel)) if on else 0,time=tk-last)); last=tk
    f.save(O+v+'.mid')
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x,axis=0)
def lfo(n,rng,per):
    k=int(n/SR/per)+3; return np.interp(np.arange(n),np.linspace(0,n,k),rng.random(k))[:,None]
def amb(kind,n,rng):
    w=rng.standard_normal((n,2))
    if kind in('vento','noite','sala'):
        x=bp(w,120,700)*(.25+lfo(n,rng,3.5)**2)*(1. if kind=='vento' else .45)
    elif kind=='chuva': x=bp(w,900,7000)*.35+bp(w[::-1],200,900)*.2
    elif kind=='fogo':
        x=bp(w,80,420)*(.4+.6*lfo(n,rng,.6))*.7
        for _ in range(int(n/SR*13)):
            i=rng.integers(0,n-3000); L=rng.integers(150,1500); x[i:i+L]+=rng.standard_normal((L,1))*np.exp(-np.arange(L)/(L/6))[:,None]*rng.random()**2*1.2*np.array([[rng.random(),rng.random()]])
        x=bp(x,80,6500)
    elif kind=='gotas':
        x=bp(w,100,500)*.25
        t=1.
        while t<n/SR-1.5:
            i=int(t*SR);L=int(.25*SR);f=rng.uniform(900,1700);tt=np.arange(L)/SR; x[i:i+L]+=(np.sin(2*np.pi*(f*tt+900*tt**2))*np.exp(-tt*28))[:,None]*.9*np.array([[rng.random(),rng.random()]]); t+=rng.uniform(1.4,3.6)
    elif kind=='passaros':
        x=bp(w,300,1800)*.10*(.4+lfo(n,rng,3))
        t=.8
        while t<n/SR-1.5:
            f=rng.uniform(2600,4600);p=rng.random()
            for _ in range(rng.integers(2,6)):
                i=int(t*SR);L=int(rng.uniform(.05,.13)*SR);tt=np.arange(L)/SR
                if i+L<n: x[i:i+L]+=(np.sin(2*np.pi*(f*tt+rng.uniform(-5000,6000)*tt**2))*np.hanning(L))[:,None]*.35*np.array([[p,1-p]])
                t+=L/SR+rng.uniform(.03,.1)
            t+=rng.uniform(1.2,4)
    return x/(np.sqrt((x**2).mean())+1e-9)
for v in sys.argv[1:]:
    J=json.load(open(B+f'nar/{v}.json')); D=J['dur']+1.6; turn=J['beats'][P[v][7]]['t0']; midi(v,D,turn)
    subprocess.run(['fluidsynth','-ni','-g','0.5','-r',str(SR),'-R','0','-C','0','-F',O+v+'_d.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',O+v+'.mid'],capture_output=True)
    x,_=sf.read(O+v+'_d.wav'); n=int(D*SR); x=np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n]
    rng=np.random.default_rng(int(v)); L=int(3.4*SR); ir=rng.standard_normal((L,2))*np.exp(-np.arange(L)/SR*2.0)[:,None]; ir=bp(ir,220,5200); ir/=np.sqrt((ir**2).sum(0))
    wet=np.stack([fftconvolve(x[:,c],ir[:,c])[:n] for c in(0,1)],1); y=x*.72+wet*.62
    y=sosfilt(butter(2,45,'high',fs=SR,output='sos'),y,axis=0); y=sosfilt(butter(1,7500,'low',fs=SR,output='sos'),y,axis=0)
    y/=np.sqrt((y**2).mean()); a=amb(P[v][6],n,rng); y=y+a*.16
    f=int(.5*SR); y[:f]*=np.linspace(0.2,1,f)[:,None]; g=int(1.6*SR); y[-g:]*=np.linspace(1,0,g)[:,None]**1.5
    y*=.5/np.abs(y).max(); sf.write(O+v+'.wav',y.astype(np.float32),SR); os.remove(O+v+'_d.wav'); print(v,f'{D:.1f}s virada {turn:.1f}s',flush=True)
