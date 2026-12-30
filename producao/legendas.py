import json,sys
from roteiros import V
from PIL import ImageFont
S='/tmp/claude-0/s/383307807710/scratchpad/'; OFF=.25
QUOTE={"01":[6],"02":[5],"03":[2,4],"04":[1],"05":[6],"06":[4],"07":[2,4],"08":[2,4],"09":[4],"10":[0,5]}
REFQ={"01":{6:"Marcos 5:34"},"02":{5:"Salmo 4:8"},"03":{2:"Gênesis 40:14",4:"Gênesis 41:1"},"04":{1:"Lucas 15:19"},"05":{6:"Salmo 143:8"},"06":{4:"João 21:15-17"},"07":{2:"Juízes 6:12",4:"Juízes 6:16"},"08":{2:"2 Coríntios 1:8",4:"2 Coríntios 1:9"},"09":{4:"João 11:35"},"10":{0:"1 Reis 19:4",5:"1 Reis 19:7"}}
TRECHO={('01',6):(2,99),('03',2):(10,99),('03',4):(12,99),('04',1):(0,9),('06',4):(8,99),('07',2):(6,99),('07',4):(8,99),('08',2):(9,99),('08',4):(6,99),('09',4):(0,2),('10',0):(14,99),('10',5):(4,99)}
def cabe(l,mx,alvo):
    z=alvo
    while ImageFont.truetype(S+'fonts/Cinzel-Bold.ttf',z).getlength(l)>mx: z-=2
    return z
def ts(t): t=max(0,t); return f"{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}"
def chunks(ws):
    out=[];c=[]
    for i,w in enumerate(ws):
        c.append(w); L=len(' '.join(x['w'] for x in c)); nx=len(ws[i+1]['w']) if i+1<len(ws) else 0
        end=w['w'][-1] in '.?!:;' or (w['w'][-1]==',' and len(c)>=2)
        if end or L+1+nx>24 or len(c)>=5: out.append(c); c=[]
    if c: out.append(c)
    k=1
    while k<len(out):   # evita palavra curta órfã
        if len(out[k])==1 and len(out[k][0]['w'])<=4 and out[k-1][-1]['w'][-1] not in '.?!:;,' and len(' '.join(x['w'] for x in out[k-1]+out[k]))<=30: out[k-1]+=out.pop(k)
        else: k+=1
    return out
HEAD="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: L,Montserrat ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H50101010,&H80000000,0,0,0,0,100,100,-1,0,1,3.5,3,5,120,150,0,1
Style: R,Montserrat SemiBold,42,&H00A8DCF7,&H00FFFFFF,&H60101010,&H80000000,0,0,0,0,100,100,2,0,1,2,2,5,120,150,0,1
Style: T,Cinzel,96,&H00FFFFFF,&H00FFFFFF,&H40101010,&H90000000,0,0,0,0,100,100,1,0,1,3,5,5,60,60,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
for v in sys.argv[1:] or V:
    J=json.load(open(S+f'nar/{v}.json')); o=HEAD
    for bi,b in enumerate(J['beats']):
        C=chunks(b['words'])
        for ci,c in enumerate(C):
            s=c[0]['t']+OFF-.05; e=(C[ci+1][0]['t'] if ci+1<len(C) else b['t1']+.28)+OFF-.05; tx=r'{\pos(540,1240)\fad(60,60)}'
            for w in c:
                d=int(max(0,(w['t']+OFF-.05-s))*1000); col=r'\1c&H4FC3FF&' if w['h'] else r'\1c&HFFFFFF&'
                tx+=r'{\alpha&HFF&\fscx92\fscy92'+col+rf'\t({d},{d+90},\alpha&H00&\fscx100\fscy100)'+'}'+w['w']+' '
            o+=f"Dialogue: 1,{ts(s)},{ts(e)},L,,0,0,0,,{tx.strip()}\n"
        W=b['words']; i0,i1=TRECHO.get((v,bi),(0,len(W))); t0=W[i0]['t']; t1=W[i1]['t']-.35 if i1<len(W) else b['t1']   # referência só enquanto a citação literal é dita
        if bi in REFQ[v]: print(v,REFQ[v][bi],'|',' '.join(w['w'] for w in W[i0:i1])); o+=f"Dialogue: 0,{ts(t0+OFF)},{ts(t1+OFF+.3)},R,,0,0,0,,{{\\pos(540,1400)\\fad(250,200)}}{REFQ[v][bi]} · ACF\n"
    ls=V[v]['capa'].split('|'); z=int(min(cabe(l,840,100) for l in ls)*1.35); y=470   # gancho escrito nos primeiros segundos
    for k,l in enumerate(ls): o+=f"Dialogue: 2,0:00:00.00,{ts(3.0)},T,,0,0,0,,{{\\fs{z}\\pos(540,{y+int(k*z*.92)})\\fad(0,350)}}{l}\n"
    b=J['beats'][-1]; o+=f"Dialogue: 0,{ts(b['t0']+OFF+.4)},{ts(J['dur']+1.3)},R,,0,0,0,,{{\\pos(540,1400)\\fad(400,300)}}{V[v]['ref']}\n"
    open(S+f'sub/{v}.ass','w').write(o)
