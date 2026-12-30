import sys,json,re,os
sys.path.insert(0,'/tmp/claude-0/s/383307807710/scratchpad')
from lib import *; from roteiros import V,VOZ
O=B+'nar/'; os.makedirs(O,exist_ok=True)
NUM={}
def trim(a,sr):
    e=np.convolve(np.abs(a),np.ones(441)/441,'same'); i=np.where(e>.006)[0]; s=max(0,i[0]-int(.04*sr)); z=min(len(a),i[-1]+int(.10*sr)); a=a[s:z].copy()
    f=int(.012*sr); a[:f]*=np.linspace(0,1,f); g=int(.06*sr); a[-g:]*=np.linspace(1,0,g); return a
def words_t(res):
    W=[]
    for tok,ts in zip(res.tokens,res.timestamps):
        if tok[:1] in(' ','▁') or not W: W.append([tok.strip(' ▁'),ts,ts])
        else: W[-1][0]+=tok; W[-1][2]=ts
    return W
def align(ws,res,dur):
    A=[''.join(norm(w)) for w in ws]; H=words_t(res); Hn=[''.join(norm(h[0])) for h in H]; t=[None]*len(ws)
    for a,b,n in difflib.SequenceMatcher(None,A,Hn,autojunk=False).get_matching_blocks():
        for i in range(n): t[a+i]=max(0,H[b+i][1]-.3-.04)
    t[0]=0. if t[0] is None or t[0]<.25 else t[0]
    L=[len(w)+1.5 for w in ws]; k=[i for i in range(len(ws)) if t[i] is not None]+[len(ws)]; tt=t+[dur-.1]
    for p,q in zip(k,k[1:]):
        tot=sum(L[p:q]); c=tt[p]
        for i in range(p,q): t[i]=c; c+=(tt[q]-tt[p])*L[i]/tot
    return t
if __name__=='__main__':
    t=tts(1); r=asr(1)
    for vid in sys.argv[1:]:
        v=V[vid]; out=[]; pos=0.; parts=[]; errs=[]
        for bi,(txt,pau) in enumerate(v['b']):
            plain=txt.replace('*',''); best=None
            for take in range(4):
                a,sr=say(t,plain,VOZ[v['voz']],v['vel'],14); a=trim(a,sr); res=hear(r,a,sr)
                w=1-difflib.SequenceMatcher(None,''.join(norm(plain)),''.join(norm(res.text))).ratio(); wps=len(plain.split())/(len(a)/sr)
                sc=w+(.05 if np.abs(a).max()>.99 else 0)-.004*pitch(a,sr)[1]
                if best is None or sc<best[0]: best=(sc,a,res,w,wps)
                if take>=1 and best[3]==0: break
            _,a,res,w,wps=best; ws=plain.split(); tm=align(ws,res,len(a)/sr); hl=[];on=False
            for x in txt.split():
                if x.startswith('*'): on=True
                hl.append(on)
                if x.endswith('*'): on=False
            out.append(dict(t0=pos,t1=pos+len(a)/sr,words=[dict(w=x,t=round(pos+y,3),h=h) for x,y,h in zip(ws,tm,hl)]))
            if w>0: errs.append((bi,round(w,3),plain,res.text))
            parts+=[a,np.zeros(int(pau*sr),np.float32)]; pos+=len(a)/sr+pau
        sf.write(O+vid+'.wav',np.concatenate(parts),sr); json.dump(dict(dur=pos,beats=out),open(O+vid+'.json','w'),ensure_ascii=False)
        print(vid,f'{pos:.1f}s',*[f'\n   {e}' for e in errs],flush=True)
