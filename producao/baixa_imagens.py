"""Baixa as fotos usadas na edl.py em tamanho grande (uma de cada vez, respeitando o servidor)."""
import json,os,re,time
from busca_commons import get,S
from edl import EDL
I=json.load(open(S+'INFO.json')); os.makedirs(S+'m',exist_ok=True)
U=[x['f'] for v in EDL.values() for b in v for x in b]; assert len(U)==len(set(U)),[u for u in U if U.count(u)>1]
print(len(U),'fotos',flush=True)
for f in U:
    p=S+'m/'+f
    if os.path.exists(p) and os.path.getsize(p)>9999: continue
    x=I[int(f[:3])]; w=next((q for q in(3840,1920,1280) if q<x['w']),None)
    try: d=get(re.sub(r'/\d+px-',f'/{w}px-',x['th'])); open(p,'wb').write(d)
    except Exception as e: print(f,x['w'],e,flush=True)
    time.sleep(1)
print('pronto',flush=True)
