"""Monta as pastas de entrega: uma por vídeo, calendário e créditos."""
import json,os,shutil,sys,csv,re
from datetime import date
from roteiros import V
from publicacao import P,CAL
from edl import EDL
S='/tmp/claude-0/s/383307807710/scratchpad/'; R=os.path.abspath(sys.argv[1]); I=json.load(open(S+'com/INFO.json')); DS=['segunda','terça','quarta','quinta','sexta','sábado','domingo']
os.makedirs(R,exist_ok=True); limpa=lambda t:t.replace('*','')
mmss=lambda t:f"{int(t//60)}:{t%60:04.1f}".replace('.',',')
dt=lambda d:(lambda x:f"{x.strftime('%d/%m/%Y')} ({DS[x.weekday()]})")(date.fromisoformat(d))
cred=[]
for v,x in V.items():
    d=f"{R}/{v}-{x['slug']}"; os.makedirs(d,exist_ok=True); J=json.load(open(S+f'nar/{v}.json')); p=P[v]; c=CAL[v]
    mp=S+f"out/{v}-{x['slug']}.mp4"
    if os.path.exists(mp): shutil.copy(mp,d+f"/{v}-{x['slug']}.mp4")
    shutil.copy(S+f'capas/{v}.jpg',d+f'/{v}-capa.jpg'); shutil.copy(S+f'sub/{v}.ass',d+f'/{v}-legendas.ass')
    o=f"# {v} · {x['titulo']}\n\n**Referência bíblica:** {x['ref'].replace(' (ACF)','')} · tradução ACF (Almeida Corrigida Fiel)  \n**Duração:** {J['dur']+1.6:.0f} s\n\n## Roteiro completo\n\n| Tempo | Narração |\n|---|---|\n"
    for b,q in zip(J['beats'],x['b']): o+=f"| {mmss(b['t0']+.25)} | {limpa(q[0])} |\n"
    o+=f"\n## Publicação\n\n**Título (YouTube):** {p['yt']}\n\n**Legenda (TikTok):**\n\n{p['tt']}\n\n{' '.join(p['tags'])}\n\n**Descrição (YouTube):**\n\n{p['desc']}\n\n{' '.join(p['tags'][:3])}\n\n**Hashtags:** {' '.join(p['tags'])}\n\n**Frase da capa:** {x['capa'].replace('|',' ')}\n\n**Comentário para fixar:** {p['fix']}\n\n**Data sugerida:** {dt(c[0])} · TikTok {c[1]} · YouTube {c[2]} (horário de Brasília)  \n**Por que testar este horário:** {c[3]}.\n"
    open(d+f'/{v}-roteiro-e-textos.md','w').write(o)
    for b in EDL[v]:
        for s in b: k=I[int(s['f'][:3])]; cred.append((v,k['t'],strip(k['a']) if (strip:=lambda t:re.sub('<[^>]+>','',t or '').strip()) else '',k['l'],'https://commons.wikimedia.org/wiki/File:'+k['t'].replace(' ','_')))
C=sorted(CAL.items(),key=lambda k:k[1][0])
o="# Calendário editorial · lote 01\n\nHorário de Brasília (America/Sao_Paulo). **Nada foi publicado nem agendado.** Os horários são hipóteses de teste, não \"melhores horários\" comprovados.\n\n| Data | Vídeo | TikTok | YouTube | Por que testar |\n|---|---|---|---|---|\n"
for v,c in C: o+=f"| {dt(c[0])} | {v} · {V[v]['titulo']} | {c[1]} | {c[2]} | {c[3]} |\n"
open(R+'/CALENDARIO.md','w').write(o)
with open(R+'/calendario.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['data','video','titulo_youtube','hora_tiktok','hora_youtube','legenda_tiktok','descricao_youtube','hashtags','comentario_fixado'])
    for v,c in C: w.writerow([c[0],v,P[v]['yt'],c[1],c[2],P[v]['tt'],P[v]['desc'],' '.join(P[v]['tags']),P[v]['fix']])
assert all(l=='CC0' for *_,l,_ in cred)
o="# Licenças e créditos\n\n- **Fotos:** todas CC0 (domínio público, uso comercial liberado), do acervo Unsplash no Wikimedia Commons. O crédito não é obrigatório. CC0 trata do direito autoral da foto; por isso preferi pessoas de costas, em silhueta ou sem destaque.\n- **Música:** original, composta para estes vídeos; timbres do soundfont FluidR3 GM (licença MIT).\n- **Voz:** sintética, modelo Supertonic 3 (pesos sob licença OpenRAIL-M). A licença pede que o conteúdo seja identificado como gerado por máquina: mantenha o aviso nas legendas e ligue o rótulo de IA do TikTok e do YouTube. Não consegui abrir o texto oficial da licença nesta sessão; confira em https://huggingface.co/Supertone/supertonic-3/blob/main/LICENSE antes de monetizar.\n- **Fontes:** Montserrat e Cinzel (SIL Open Font License).\n- **Texto bíblico:** Almeida Corrigida Fiel (ACF), citações curtas com referência. Os direitos da tradução são da editora.\n\n| Vídeo | Foto | Autor | Licença |\n|---|---|---|---|\n"
for v,t,a,l,u in cred: o+=f"| {v} | [{t}]({u.replace('(','%28').replace(')','%29')}) | {a[:60]} | {l} |\n"
open(R+'/LICENCAS.md','w').write(o); print(len(cred),'fotos creditadas')
open(R+'/TODOS-OS-TEXTOS.md','w').write('# Textos dos 10 vídeos\n\n'+'\n---\n\n'.join(open(f"{R}/{v}-{x['slug']}/{v}-roteiro-e-textos.md").read() for v,x in V.items()))
